"""
Diet model - Nutrition plans
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from backend.database import Base


class DietPlan(Base):
    """
    Daily diet plan for users
    """
    __tablename__ = "diet_plans"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Plan Details
    plan_date = Column(DateTime, nullable=False)
    plan_type = Column(String(50), nullable=False)  # workout_day, rest_day
    
    # Calorie Targets
    bmr = Column(Float, nullable=False)  # Basal Metabolic Rate
    tdee = Column(Float, nullable=False)  # Total Daily Energy Expenditure
    target_calories = Column(Integer, nullable=False)
    
    # Macros
    protein_grams = Column(Integer, nullable=False)
    carbs_grams = Column(Integer, nullable=False)
    fats_grams = Column(Integer, nullable=False)
    fiber_grams = Column(Integer, default=25)
    
    # Meals stored as JSON text
    meals_json = Column(Text, nullable=False)
    
    # Dietary info
    dietary_preference = Column(String(20), nullable=False)
    is_indian_style = Column(Boolean, default=True)
    
    # Tracking
    is_followed = Column(Boolean, default=False)
    actual_calories = Column(Integer, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="diet_plans")


class FoodItem(Base):
    """
    Food database for meal planning
    """
    __tablename__ = "food_items"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    name_hindi = Column(String(100), nullable=True)  # Hindi name for Indian foods
    
    # Categorization
    category = Column(String(50), nullable=False)  # protein, carb, fat, vegetable, fruit, dairy
    cuisine = Column(String(50), default="Indian")
    meal_type = Column(String(100), nullable=False)  # breakfast, lunch, dinner, snack (comma-sep)
    
    # Dietary flags
    is_vegetarian = Column(Boolean, default=False)
    is_vegan = Column(Boolean, default=False)
    is_gluten_free = Column(Boolean, default=False)
    
    # Nutrition per serving
    serving_size = Column(String(50), nullable=False)  # e.g., "100g", "1 cup", "1 piece"
    serving_grams = Column(Float, nullable=False)
    
    calories = Column(Float, nullable=False)
    protein = Column(Float, nullable=False)
    carbs = Column(Float, nullable=False)
    fats = Column(Float, nullable=False)
    fiber = Column(Float, default=0)
    
    # Common allergens
    contains_dairy = Column(Boolean, default=False)
    contains_nuts = Column(Boolean, default=False)
    contains_gluten = Column(Boolean, default=False)
    contains_soy = Column(Boolean, default=False)
    
    # Additional info
    preparation_notes = Column(Text, nullable=True)
    health_benefits = Column(Text, nullable=True)
