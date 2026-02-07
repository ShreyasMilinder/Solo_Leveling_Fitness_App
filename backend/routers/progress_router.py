"""
Progress Router - API endpoints for progress tracking
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from backend.database import get_db
from backend.models.user import User
from backend.models.progress import ProgressLog
from backend.services.leveling_service import create_progress_log, get_weekly_progress, check_achievements

router = APIRouter(prefix="/progress", tags=["Progress"])


class ProgressUpdate(BaseModel):
    weight_kg: Optional[float] = None
    body_fat_percent: Optional[float] = None
    muscle_mass_kg: Optional[float] = None
    chest_cm: Optional[float] = None
    waist_cm: Optional[float] = None
    hips_cm: Optional[float] = None
    bicep_cm: Optional[float] = None
    thigh_cm: Optional[float] = None
    notes: Optional[str] = None
    energy_level: Optional[int] = None
    sleep_hours: Optional[float] = None


@router.post("/{user_id}/log")
def log_progress(user_id: int, progress: ProgressUpdate, db: Session = Depends(get_db)):
    """Log daily progress measurements"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Update user's weight if provided
    if progress.weight_kg:
        user.weight_kg = progress.weight_kg
    if progress.body_fat_percent:
        user.body_fat_percent = progress.body_fat_percent
    if progress.muscle_mass_kg:
        user.muscle_mass_kg = progress.muscle_mass_kg
    
    # Create progress log
    log = ProgressLog(
        user_id=user_id,
        log_date=datetime.utcnow(),
        weight_kg=progress.weight_kg or user.weight_kg,
        body_fat_percent=progress.body_fat_percent or user.body_fat_percent,
        muscle_mass_kg=progress.muscle_mass_kg or user.muscle_mass_kg,
        chest_cm=progress.chest_cm,
        waist_cm=progress.waist_cm,
        hips_cm=progress.hips_cm,
        bicep_cm=progress.bicep_cm,
        thigh_cm=progress.thigh_cm,
        level=user.level,
        strength=user.strength,
        agility=user.agility,
        endurance=user.endurance,
        stamina=user.stamina,
        workouts_completed=user.total_workouts,
        total_xp_earned=user.total_xp,
        streak=user.current_streak,
        notes=progress.notes,
        energy_level=progress.energy_level,
        sleep_hours=progress.sleep_hours
    )
    
    db.add(log)
    db.commit()
    db.refresh(log)
    
    return {
        "message": "Progress logged successfully!",
        "log_id": log.id,
        "date": log.log_date.strftime("%Y-%m-%d %H:%M")
    }


@router.get("/{user_id}/weekly")
def get_weekly(user_id: int, db: Session = Depends(get_db)):
    """Get weekly progress summary"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return get_weekly_progress(db, user_id)


@router.get("/{user_id}/history")
def get_progress_history(user_id: int, limit: int = 30, db: Session = Depends(get_db)):
    """Get progress history"""
    logs = db.query(ProgressLog).filter(
        ProgressLog.user_id == user_id
    ).order_by(ProgressLog.log_date.desc()).limit(limit).all()
    
    return {
        "total": len(logs),
        "history": [
            {
                "id": log.id,
                "date": log.log_date.strftime("%Y-%m-%d"),
                "weight": log.weight_kg,
                "body_fat": log.body_fat_percent,
                "level": log.level,
                "strength": log.strength,
                "agility": log.agility,
                "endurance": log.endurance,
                "stamina": log.stamina,
                "streak": log.streak,
                "xp": log.total_xp_earned,
                "notes": log.notes
            }
            for log in logs
        ]
    }


@router.get("/{user_id}/achievements")
def get_user_achievements(user_id: int, db: Session = Depends(get_db)):
    """Get user's achievements"""
    from backend.models.progress import Achievement, UserAchievement
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get all user achievements
    user_achievements = db.query(UserAchievement).filter(
        UserAchievement.user_id == user_id
    ).all()
    
    achievement_ids = [ua.achievement_id for ua in user_achievements]
    unlocked = db.query(Achievement).filter(Achievement.id.in_(achievement_ids)).all() if achievement_ids else []
    
    # Get all achievements
    all_achievements = db.query(Achievement).all()
    
    return {
        "unlocked": [
            {
                "name": a.name,
                "description": a.description,
                "xp_bonus": a.xp_bonus,
                "rarity": a.rarity
            }
            for a in unlocked
        ],
        "total_unlocked": len(unlocked),
        "total_available": len(all_achievements)
    }


@router.get("/{user_id}/stats-chart-data")
def get_stats_chart_data(user_id: int, days: int = 30, db: Session = Depends(get_db)):
    """Get data formatted for charts"""
    from datetime import timedelta
    
    start_date = datetime.utcnow() - timedelta(days=days)
    logs = db.query(ProgressLog).filter(
        ProgressLog.user_id == user_id,
        ProgressLog.log_date >= start_date
    ).order_by(ProgressLog.log_date.asc()).all()
    
    return {
        "labels": [log.log_date.strftime("%m/%d") for log in logs],
        "datasets": {
            "weight": [log.weight_kg for log in logs],
            "strength": [log.strength for log in logs],
            "agility": [log.agility for log in logs],
            "endurance": [log.endurance for log in logs],
            "stamina": [log.stamina for log in logs],
            "level": [log.level for log in logs],
            "xp": [log.total_xp_earned for log in logs]
        }
    }
