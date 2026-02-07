"""
Workout model - Quest system for exercises
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from backend.database import Base


class Workout(Base):
    """
    Workout/Quest model - stores generated workout plans
    """
    __tablename__ = "workouts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Quest Info
    quest_name = Column(String(200), nullable=False)
    quest_type = Column(String(50), nullable=False)  # Daily, Weekly, Boss
    difficulty = Column(String(20), default="Normal")  # Easy, Normal, Hard, Boss
    
    # Workout Details
    workout_type = Column(String(50), nullable=False)  # weight_training, cardio, hiit, yoga
    target_muscles = Column(String(200), nullable=True)  # Comma-separated
    
    # Timing
    scheduled_date = Column(DateTime, nullable=False)
    duration_minutes = Column(Integer, nullable=False)
    
    # Status
    is_completed = Column(Boolean, default=False)
    completed_at = Column(DateTime, nullable=True)
    
    # Performance
    user_feedback = Column(String(20), nullable=True)  # easy, perfect, hard
    actual_duration = Column(Integer, nullable=True)
    
    # Rewards
    xp_reward = Column(Integer, default=100)
    xp_earned = Column(Integer, nullable=True)
    
    # Exercises stored as JSON-like text
    exercises_json = Column(Text, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="workouts")


class Exercise(Base):
    """
    Exercise library - all available exercises
    """
    __tablename__ = "exercises"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True)
    description = Column(Text, nullable=True)
    
    # Categorization
    category = Column(String(50), nullable=False)  # compound, isolation, cardio, stretch
    workout_type = Column(String(50), nullable=False)  # weight_training, cardio, hiit, yoga
    target_muscles = Column(String(200), nullable=False)  # Comma-separated
    secondary_muscles = Column(String(200), nullable=True)
    
    # Equipment
    equipment_needed = Column(String(100), nullable=False)  # None, Dumbbells, Barbell, Machine
    
    # Difficulty
    difficulty_level = Column(String(20), default="Beginner")
    
    # Form guidance
    form_tips = Column(Text, nullable=True)
    common_mistakes = Column(Text, nullable=True)
    
    # Injury safety
    injury_risk = Column(String(20), default="Low")  # Low, Medium, High
    contraindications = Column(Text, nullable=True)
    
    # Stats affected
    strength_impact = Column(Float, default=1.0)
    agility_impact = Column(Float, default=0.5)
    endurance_impact = Column(Float, default=0.5)
    stamina_impact = Column(Float, default=0.5)


class WorkoutTemplate(Base):
    """
    Pre-defined workout templates for different goals
    """
    __tablename__ = "workout_templates"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    
    # Target
    goal = Column(String(50), nullable=False)
    fitness_level = Column(String(20), nullable=False)
    equipment_required = Column(String(50), nullable=False)
    location = Column(String(20), nullable=False)
    
    # Structure
    duration_minutes = Column(Integer, nullable=False)
    exercises_json = Column(Text, nullable=False)  # JSON array of exercise configs
    
    # Day type
    day_type = Column(String(50), nullable=False)  # push, pull, legs, upper, lower, full_body, cardio, rest
