"""
Models package initialization
"""
from backend.models.user import User, FitnessLevel, Goal, Equipment, WorkoutLocation, DietaryPreference
from backend.models.workout import Workout, Exercise, WorkoutTemplate
from backend.models.diet import DietPlan, FoodItem
from backend.models.progress import ProgressLog, Achievement, UserAchievement

__all__ = [
    "User",
    "FitnessLevel",
    "Goal", 
    "Equipment",
    "WorkoutLocation",
    "DietaryPreference",
    "Workout",
    "Exercise",
    "WorkoutTemplate",
    "DietPlan",
    "FoodItem",
    "ProgressLog",
    "Achievement",
    "UserAchievement"
]
