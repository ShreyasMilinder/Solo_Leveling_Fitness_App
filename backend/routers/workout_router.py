"""
Workout Router - API endpoints for workout/quest management
"""
import json
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from backend.database import get_db
from backend.models.user import User
from backend.models.workout import Workout
from backend.services.workout_service import (
    generate_weekly_workout_plan, get_todays_workout, complete_workout, generate_single_workout
)
from backend.services.leveling_service import adapt_difficulty, check_achievements

router = APIRouter(prefix="/workouts", tags=["Workouts"])


class WorkoutComplete(BaseModel):
    feedback: str = "perfect"  # easy, perfect, hard
    actual_duration: Optional[int] = None


class ExerciseResponse(BaseModel):
    name: str
    sets: int
    reps: str
    rest: int
    difficulty: str
    muscles: str


class WorkoutResponse(BaseModel):
    id: int
    quest_name: str
    quest_type: str
    difficulty: str
    workout_type: str
    target_muscles: Optional[str]
    scheduled_date: datetime
    duration_minutes: int
    is_completed: bool
    xp_reward: int
    exercises: List[dict]

    class Config:
        from_attributes = True


@router.post("/{user_id}/generate-week")
def generate_weekly_plan(user_id: int, db: Session = Depends(get_db)):
    """Generate a full week of workout quests"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Check for existing incomplete workouts
    existing = db.query(Workout).filter(
        Workout.user_id == user_id,
        Workout.is_completed == False,
        Workout.scheduled_date >= datetime.now().replace(hour=0, minute=0, second=0)
    ).count()
    
    if existing > 0:
        raise HTTPException(status_code=400, detail="You already have pending workouts. Complete them first!")
    
    workouts = generate_weekly_workout_plan(db, user)
    
    return {
        "message": "Weekly quest plan generated!",
        "total_quests": len(workouts),
        "quests": [
            {
                "id": w.id,
                "day": w.scheduled_date.strftime("%A"),
                "date": w.scheduled_date.strftime("%Y-%m-%d"),
                "quest_name": w.quest_name,
                "workout_type": w.workout_type,
                "difficulty": w.difficulty,
                "xp_reward": w.xp_reward,
                "duration": w.duration_minutes
            }
            for w in workouts
        ]
    }


@router.get("/{user_id}/today")
def get_today_workout(user_id: int, db: Session = Depends(get_db)):
    """Get today's workout quest"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    workout = get_todays_workout(db, user_id)
    
    if not workout:
        return {
            "message": "No quest for today! Generate a weekly plan or enjoy your rest day.",
            "has_workout": False
        }
    
    exercises = json.loads(workout.exercises_json) if workout.exercises_json else []
    
    return {
        "has_workout": True,
        "quest": {
            "id": workout.id,
            "quest_name": workout.quest_name,
            "quest_type": workout.quest_type,
            "difficulty": workout.difficulty,
            "workout_type": workout.workout_type,
            "target_muscles": workout.target_muscles,
            "duration_minutes": workout.duration_minutes,
            "xp_reward": workout.xp_reward,
            "exercises": exercises
        }
    }


@router.post("/{workout_id}/complete")
def complete_workout_quest(workout_id: int, completion: WorkoutComplete, db: Session = Depends(get_db)):
    """Mark a workout quest as complete and earn rewards"""
    workout = db.query(Workout).filter(Workout.id == workout_id).first()
    if not workout:
        raise HTTPException(status_code=404, detail="Workout not found")
    
    if workout.is_completed:
        raise HTTPException(status_code=400, detail="Quest already completed!")
    
    user = db.query(User).filter(User.id == workout.user_id).first()
    
    result = complete_workout(
        db, workout, user,
        feedback=completion.feedback,
        actual_duration=completion.actual_duration
    )
    
    # Check for new achievements
    new_achievements = check_achievements(db, user)
    
    return {
        "message": "Quest Complete! 🎉",
        "rewards": {
            "xp_earned": result["xp_earned"],
            "level_up": result["level_up"],
            "new_level": result["new_level"],
            "stat_gains": result["stat_changes"],
            "current_streak": result["streak"]
        },
        "new_achievements": new_achievements
    }


@router.get("/{user_id}/history")
def get_workout_history(user_id: int, limit: int = 10, db: Session = Depends(get_db)):
    """Get workout history for a user"""
    workouts = db.query(Workout).filter(
        Workout.user_id == user_id,
        Workout.is_completed == True
    ).order_by(Workout.completed_at.desc()).limit(limit).all()
    
    return {
        "total": len(workouts),
        "history": [
            {
                "id": w.id,
                "quest_name": w.quest_name,
                "workout_type": w.workout_type,
                "difficulty": w.difficulty,
                "completed_at": w.completed_at.strftime("%Y-%m-%d %H:%M") if w.completed_at else None,
                "xp_earned": w.xp_earned,
                "feedback": w.user_feedback,
                "duration": w.actual_duration or w.duration_minutes
            }
            for w in workouts
        ]
    }


@router.get("/{user_id}/upcoming")
def get_upcoming_workouts(user_id: int, db: Session = Depends(get_db)):
    """Get upcoming scheduled workouts"""
    workouts = db.query(Workout).filter(
        Workout.user_id == user_id,
        Workout.is_completed == False,
        Workout.scheduled_date >= datetime.now().replace(hour=0, minute=0, second=0)
    ).order_by(Workout.scheduled_date.asc()).all()
    
    return {
        "total": len(workouts),
        "upcoming": [
            {
                "id": w.id,
                "quest_name": w.quest_name,
                "workout_type": w.workout_type,
                "difficulty": w.difficulty,
                "scheduled_date": w.scheduled_date.strftime("%Y-%m-%d"),
                "day": w.scheduled_date.strftime("%A"),
                "xp_reward": w.xp_reward,
                "duration": w.duration_minutes
            }
            for w in workouts
        ]
    }


@router.get("/{workout_id}/details")
def get_workout_details(workout_id: int, db: Session = Depends(get_db)):
    """Get full details of a specific workout"""
    workout = db.query(Workout).filter(Workout.id == workout_id).first()
    if not workout:
        raise HTTPException(status_code=404, detail="Workout not found")
    
    exercises = json.loads(workout.exercises_json) if workout.exercises_json else []
    
    return {
        "id": workout.id,
        "quest_name": workout.quest_name,
        "quest_type": workout.quest_type,
        "difficulty": workout.difficulty,
        "workout_type": workout.workout_type,
        "target_muscles": workout.target_muscles,
        "scheduled_date": workout.scheduled_date.strftime("%Y-%m-%d"),
        "duration_minutes": workout.duration_minutes,
        "is_completed": workout.is_completed,
        "completed_at": workout.completed_at.strftime("%Y-%m-%d %H:%M") if workout.completed_at else None,
        "xp_reward": workout.xp_reward,
        "xp_earned": workout.xp_earned,
        "user_feedback": workout.user_feedback,
        "exercises": exercises
    }
