"""
Progress model - Track user progress over time
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from backend.database import Base


class ProgressLog(Base):
    """
    Daily progress log for tracking improvements
    """
    __tablename__ = "progress_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Date
    log_date = Column(DateTime, default=datetime.utcnow)
    
    # Body Measurements
    weight_kg = Column(Float, nullable=True)
    body_fat_percent = Column(Float, nullable=True)
    muscle_mass_kg = Column(Float, nullable=True)
    
    # Optional measurements
    chest_cm = Column(Float, nullable=True)
    waist_cm = Column(Float, nullable=True)
    hips_cm = Column(Float, nullable=True)
    bicep_cm = Column(Float, nullable=True)
    thigh_cm = Column(Float, nullable=True)
    
    # Stats snapshot
    level = Column(Integer, nullable=False)
    strength = Column(Float, nullable=False)
    agility = Column(Float, nullable=False)
    endurance = Column(Float, nullable=False)
    stamina = Column(Float, nullable=False)
    
    # Activity summary
    workouts_completed = Column(Integer, default=0)
    total_xp_earned = Column(Integer, default=0)
    streak = Column(Integer, default=0)
    
    # Notes
    notes = Column(Text, nullable=True)
    energy_level = Column(Integer, nullable=True)  # 1-10 scale
    sleep_hours = Column(Float, nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="progress_logs")


class Achievement(Base):
    """
    Achievement/Badge system for gamification
    """
    __tablename__ = "achievements"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True)
    description = Column(Text, nullable=False)
    icon = Column(String(50), nullable=True)  # Icon name/emoji
    
    # Unlock conditions
    requirement_type = Column(String(50), nullable=False)  # workouts, streak, level, stat
    requirement_value = Column(Integer, nullable=False)
    requirement_stat = Column(String(50), nullable=True)  # For stat-based achievements
    
    # Rewards
    xp_bonus = Column(Integer, default=0)
    title_unlock = Column(String(100), nullable=True)
    
    # Rarity
    rarity = Column(String(20), default="Common")  # Common, Rare, Epic, Legendary


class UserAchievement(Base):
    """
    Track which achievements users have unlocked
    """
    __tablename__ = "user_achievements"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    achievement_id = Column(Integer, ForeignKey("achievements.id"), nullable=False)
    unlocked_at = Column(DateTime, default=datetime.utcnow)
