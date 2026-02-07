"""
User model - Player profile and stats
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Enum as SQLEnum, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from backend.database import Base
import enum


class FitnessLevel(str, enum.Enum):
    BEGINNER = "Beginner"
    INTERMEDIATE = "Intermediate"
    ADVANCED = "Advanced"


class Goal(str, enum.Enum):
    FAT_LOSS = "Fat loss"
    MUSCLE_GAIN = "Muscle gain"
    STRENGTH = "Strength"
    ENDURANCE = "Endurance"


class Equipment(str, enum.Enum):
    NONE = "None"
    DUMBBELLS = "Dumbbells"
    BARBELL = "Barbell"
    FULL_GYM = "Full gym"


class WorkoutLocation(str, enum.Enum):
    HOME = "Home"
    GYM = "Gym"


class DietaryPreference(str, enum.Enum):
    VEG = "Veg"
    NON_VEG = "Non-veg"
    VEGAN = "Vegan"


class User(Base):
    """
    User/Player model storing profile and RPG stats
    """
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    
    # Basic Info
    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=True)  # Optional for OAuth users
    
    # Physical Profile
    age = Column(Integer, nullable=False)
    gender = Column(String(20), nullable=False)
    height_cm = Column(Float, nullable=False)
    weight_kg = Column(Float, nullable=False)
    body_fat_percent = Column(Float, nullable=True)
    
    # Fitness Profile
    fitness_level = Column(String(20), default="Beginner")
    goal = Column(String(20), default="Fat loss")
    equipment = Column(String(20), default="None")
    workout_location = Column(String(10), default="Home")
    daily_workout_minutes = Column(Integer, default=30)
    
    # Diet Profile
    dietary_preference = Column(String(20), default="Non-veg")
    allergies = Column(String(500), nullable=True)  # Comma-separated
    
    # RPG Stats (Solo Leveling Style)
    level = Column(Integer, default=1)
    current_xp = Column(Integer, default=0)
    total_xp = Column(Integer, default=0)
    
    # Core Stats
    strength = Column(Float, default=10.0)
    agility = Column(Float, default=10.0)
    endurance = Column(Float, default=10.0)
    stamina = Column(Float, default=10.0)
    
    # Body Composition Stats
    muscle_mass_kg = Column(Float, nullable=True)
    
    # Streak and Activity
    current_streak = Column(Integer, default=0)
    longest_streak = Column(Integer, default=0)
    total_workouts = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_workout_date = Column(DateTime, nullable=True)
    
    # Relationships
    workouts = relationship("Workout", back_populates="user")
    diet_plans = relationship("DietPlan", back_populates="user")
    progress_logs = relationship("ProgressLog", back_populates="user")

    def xp_for_next_level(self) -> int:
        """Calculate XP needed for next level"""
        from backend.config import XP_PER_LEVEL, LEVEL_SCALING_FACTOR
        return int(XP_PER_LEVEL * (LEVEL_SCALING_FACTOR ** (self.level - 1)))

    def xp_progress_percent(self) -> float:
        """Calculate progress toward next level as percentage"""
        return (self.current_xp / self.xp_for_next_level()) * 100

    def rank_title(self) -> str:
        """Get Solo Leveling style rank based on level"""
        if self.level < 5:
            return "E-Rank Hunter"
        elif self.level < 10:
            return "D-Rank Hunter"
        elif self.level < 20:
            return "C-Rank Hunter"
        elif self.level < 35:
            return "B-Rank Hunter"
        elif self.level < 50:
            return "A-Rank Hunter"
        elif self.level < 75:
            return "S-Rank Hunter"
        else:
            return "National Level Hunter"
