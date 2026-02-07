"""
User Router - API endpoints for user management
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime
from backend.database import get_db
from backend.models.user import User
from backend.services.leveling_service import get_level_progress, get_stat_overview, calculate_power_level

router = APIRouter(prefix="/users", tags=["Users"])


class UserCreate(BaseModel):
    name: str
    email: EmailStr
    age: int
    gender: str
    height_cm: float
    weight_kg: float
    body_fat_percent: Optional[float] = None
    fitness_level: str = "Beginner"
    goal: str = "Fat loss"
    equipment: str = "None"
    workout_location: str = "Home"
    daily_workout_minutes: int = 30
    dietary_preference: str = "Non-veg"
    allergies: Optional[str] = None


class UserUpdate(BaseModel):
    name: Optional[str] = None
    age: Optional[int] = None
    height_cm: Optional[float] = None
    weight_kg: Optional[float] = None
    body_fat_percent: Optional[float] = None
    fitness_level: Optional[str] = None
    goal: Optional[str] = None
    equipment: Optional[str] = None
    workout_location: Optional[str] = None
    daily_workout_minutes: Optional[int] = None
    dietary_preference: Optional[str] = None
    allergies: Optional[str] = None


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    age: int
    gender: str
    height_cm: float
    weight_kg: float
    body_fat_percent: Optional[float]
    fitness_level: str
    goal: str
    equipment: str
    workout_location: str
    daily_workout_minutes: int
    dietary_preference: str
    allergies: Optional[str]
    level: int
    current_xp: int
    total_xp: int
    strength: float
    agility: float
    endurance: float
    stamina: float
    current_streak: int
    longest_streak: int
    total_workouts: int
    created_at: datetime

    class Config:
        from_attributes = True


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(user_data: UserCreate, db: Session = Depends(get_db)):
    """Create a new player/user"""
    existing = db.query(User).filter(User.email == user_data.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    user = User(**user_data.model_dump())
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.get("/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db: Session = Depends(get_db)):
    """Get user by ID"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.get("/email/{email}", response_model=UserResponse)
def get_user_by_email(email: str, db: Session = Depends(get_db)):
    """Get user by email"""
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.put("/{user_id}", response_model=UserResponse)
def update_user(user_id: int, user_data: UserUpdate, db: Session = Depends(get_db)):
    """Update user profile"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    update_data = user_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(user, field, value)
    
    user.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(user)
    return user


@router.get("/{user_id}/stats")
def get_user_stats(user_id: int, db: Session = Depends(get_db)):
    """Get detailed user stats (Solo Leveling style)"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    level_info = get_level_progress(user)
    stats = get_stat_overview(user)
    power_level = calculate_power_level(user)
    
    return {
        "player_name": user.name,
        "rank": level_info["rank_title"],
        "rank_color": level_info["rank_color"],
        "level": level_info,
        "power_level": power_level,
        "stats": stats,
        "streak": {
            "current": user.current_streak,
            "longest": user.longest_streak
        },
        "total_workouts": user.total_workouts
    }


@router.get("/{user_id}/dashboard")
def get_dashboard(user_id: int, db: Session = Depends(get_db)):
    """Get complete dashboard data for user"""
    from backend.services.workout_service import get_todays_workout
    from backend.services.diet_service import generate_daily_meal_plan, get_hydration_recommendation
    from backend.services.leveling_service import get_weekly_progress
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    level_info = get_level_progress(user)
    stats = get_stat_overview(user)
    power_level = calculate_power_level(user)
    todays_workout = get_todays_workout(db, user_id)
    diet_plan = generate_daily_meal_plan(user, is_workout_day=todays_workout is not None)
    hydration = get_hydration_recommendation(user)
    weekly_progress = get_weekly_progress(db, user_id)
    
    return {
        "player": {
            "name": user.name,
            "rank": level_info["rank_title"],
            "rank_color": level_info["rank_color"],
            "power_level": power_level
        },
        "level": level_info,
        "stats": stats,
        "streak": {"current": user.current_streak, "longest": user.longest_streak},
        "todays_quest": {
            "id": todays_workout.id if todays_workout else None,
            "name": todays_workout.quest_name if todays_workout else "No quest today",
            "type": todays_workout.workout_type if todays_workout else None,
            "difficulty": todays_workout.difficulty if todays_workout else None,
            "xp_reward": todays_workout.xp_reward if todays_workout else 0,
            "duration": todays_workout.duration_minutes if todays_workout else 0
        } if todays_workout else {"message": "Generate a workout plan first!"},
        "todays_diet": {
            "target_calories": diet_plan["target_calories"],
            "macros": diet_plan["macros"],
            "meals": diet_plan["meals"]
        },
        "hydration": hydration,
        "weekly_progress": weekly_progress
    }
