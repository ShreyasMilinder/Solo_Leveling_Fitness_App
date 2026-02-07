"""
Diet Router - API endpoints for diet/meal plan management
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from backend.database import get_db
from backend.models.user import User
from backend.models.diet import DietPlan
from backend.services.diet_service import (
    generate_daily_meal_plan, save_diet_plan, calculate_bmr, 
    calculate_tdee, get_hydration_recommendation
)

router = APIRouter(prefix="/diet", tags=["Diet"])


class NutritionInfo(BaseModel):
    bmr: float
    tdee: float
    target_calories: int
    protein_grams: int
    carbs_grams: int
    fats_grams: int


@router.get("/{user_id}/today")
def get_today_diet(user_id: int, is_workout_day: bool = True, db: Session = Depends(get_db)):
    """Get today's diet plan"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    plan = generate_daily_meal_plan(user, is_workout_day=is_workout_day)
    
    return {
        "date": plan["plan_date"].strftime("%Y-%m-%d"),
        "is_workout_day": plan["is_workout_day"],
        "nutrition": {
            "bmr": plan["bmr"],
            "tdee": plan["tdee"],
            "target_calories": plan["target_calories"],
            "macros": plan["macros"]
        },
        "meals": plan["meals"],
        "totals": plan["totals"]
    }


@router.post("/{user_id}/generate")
def generate_and_save_diet(user_id: int, is_workout_day: bool = True, db: Session = Depends(get_db)):
    """Generate and save a diet plan"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    plan_data = generate_daily_meal_plan(user, is_workout_day=is_workout_day)
    saved_plan = save_diet_plan(db, user, plan_data)
    
    return {
        "message": "Diet plan generated and saved!",
        "plan_id": saved_plan.id,
        "target_calories": saved_plan.target_calories,
        "macros": {
            "protein": saved_plan.protein_grams,
            "carbs": saved_plan.carbs_grams,
            "fats": saved_plan.fats_grams
        }
    }


@router.get("/{user_id}/nutrition-info")
def get_nutrition_info(user_id: int, db: Session = Depends(get_db)):
    """Get calculated nutrition information for user"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    bmr = calculate_bmr(user)
    activity_map = {"Beginner": "moderate", "Intermediate": "active", "Advanced": "very_active"}
    activity = activity_map.get(user.fitness_level, "moderate")
    tdee = calculate_tdee(bmr, activity)
    
    from backend.services.diet_service import calculate_target_calories, calculate_macros
    target_cals = calculate_target_calories(tdee, user.goal)
    macros = calculate_macros(target_cals, user.goal)
    
    return {
        "bmr": bmr,
        "tdee": tdee,
        "target_calories": target_cals,
        "goal": user.goal,
        "macros": macros,
        "explanation": {
            "bmr": "Basal Metabolic Rate - calories burned at rest",
            "tdee": "Total Daily Energy Expenditure - total calories burned daily",
            "target": f"Adjusted for your goal: {user.goal}"
        }
    }


@router.get("/{user_id}/hydration")
def get_hydration(user_id: int, db: Session = Depends(get_db)):
    """Get hydration recommendations"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return get_hydration_recommendation(user)


@router.get("/{user_id}/history")
def get_diet_history(user_id: int, limit: int = 7, db: Session = Depends(get_db)):
    """Get diet plan history"""
    plans = db.query(DietPlan).filter(
        DietPlan.user_id == user_id
    ).order_by(DietPlan.plan_date.desc()).limit(limit).all()
    
    return {
        "total": len(plans),
        "history": [
            {
                "id": p.id,
                "date": p.plan_date.strftime("%Y-%m-%d"),
                "plan_type": p.plan_type,
                "target_calories": p.target_calories,
                "protein": p.protein_grams,
                "carbs": p.carbs_grams,
                "fats": p.fats_grams,
                "followed": p.is_followed
            }
            for p in plans
        ]
    }


@router.put("/{plan_id}/mark-followed")
def mark_diet_followed(plan_id: int, actual_calories: Optional[int] = None, db: Session = Depends(get_db)):
    """Mark a diet plan as followed"""
    plan = db.query(DietPlan).filter(DietPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Diet plan not found")
    
    plan.is_followed = True
    if actual_calories:
        plan.actual_calories = actual_calories
    
    db.commit()
    
    return {"message": "Diet plan marked as followed!", "plan_id": plan_id}
