"""Routers package initialization"""
from backend.routers.user_router import router as user_router
from backend.routers.workout_router import router as workout_router
from backend.routers.diet_router import router as diet_router
from backend.routers.progress_router import router as progress_router

__all__ = ["user_router", "workout_router", "diet_router", "progress_router"]
