"""
Configuration settings for Solo Leveling Fitness App
"""
import os
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Database settings
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR}/solo_leveling.db")

# For PostgreSQL, set DATABASE_URL environment variable:
# DATABASE_URL = "postgresql://user:password@localhost/solo_leveling"

# App settings
APP_NAME = "Solo Leveling Fitness"
APP_VERSION = "1.0.0"
DEBUG = os.getenv("DEBUG", "True").lower() == "true"

# XP and Leveling Constants
BASE_XP_PER_WORKOUT = 100
XP_MULTIPLIER_HARD = 1.5
XP_MULTIPLIER_EASY = 0.8
XP_PER_LEVEL = 500  # XP needed to level up (increases per level)
LEVEL_SCALING_FACTOR = 1.2  # XP requirement increases by this factor per level

# Stat increase rates per workout
STAT_GAINS = {
    "strength": {
        "weight_training": 2,
        "cardio": 0.5,
        "hiit": 1.5,
        "yoga": 0.5
    },
    "agility": {
        "weight_training": 0.5,
        "cardio": 1.5,
        "hiit": 2,
        "yoga": 1
    },
    "endurance": {
        "weight_training": 1,
        "cardio": 2,
        "hiit": 1.5,
        "yoga": 0.5
    },
    "stamina": {
        "weight_training": 1.5,
        "cardio": 2,
        "hiit": 2,
        "yoga": 1
    }
}

# Fitness level multipliers
FITNESS_LEVEL_MULTIPLIERS = {
    "Beginner": 0.7,
    "Intermediate": 1.0,
    "Advanced": 1.3
}

# Goal-based macro ratios (protein, carbs, fats as percentages)
MACRO_RATIOS = {
    "Fat loss": {"protein": 35, "carbs": 35, "fats": 30},
    "Muscle gain": {"protein": 30, "carbs": 45, "fats": 25},
    "Strength": {"protein": 35, "carbs": 40, "fats": 25},
    "Endurance": {"protein": 25, "carbs": 50, "fats": 25}
}

# Calorie adjustments based on goal
CALORIE_ADJUSTMENTS = {
    "Fat loss": -500,  # Deficit
    "Muscle gain": 300,  # Surplus
    "Strength": 200,
    "Endurance": 100
}
