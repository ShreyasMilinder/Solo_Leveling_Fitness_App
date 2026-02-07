"""
Diet Generation Service - Creates personalized meal plans with Indian options
"""
import json
from datetime import datetime
from typing import Dict, List
from sqlalchemy.orm import Session
from backend.models.user import User
from backend.models.diet import DietPlan
from backend.config import MACRO_RATIOS, CALORIE_ADJUSTMENTS


INDIAN_FOODS = {
    "breakfast": {
        "veg": [
            {"name": "Poha", "name_hindi": "पोहा", "calories": 250, "protein": 6, "carbs": 45, "fats": 5, "serving": "1 plate"},
            {"name": "Upma", "name_hindi": "उपमा", "calories": 230, "protein": 7, "carbs": 40, "fats": 6, "serving": "1 bowl"},
            {"name": "Idli with Sambar", "name_hindi": "इडली सांभर", "calories": 200, "protein": 8, "carbs": 35, "fats": 4, "serving": "3 idlis"},
            {"name": "Dosa with Chutney", "name_hindi": "दोसा चटनी", "calories": 220, "protein": 6, "carbs": 40, "fats": 5, "serving": "1 dosa"},
            {"name": "Paratha with Curd", "name_hindi": "पराठा दही", "calories": 350, "protein": 10, "carbs": 45, "fats": 14, "serving": "1 paratha + curd"},
            {"name": "Oats with Milk", "name_hindi": "ओट्स दूध", "calories": 280, "protein": 12, "carbs": 45, "fats": 6, "serving": "1 bowl"},
            {"name": "Besan Chilla", "name_hindi": "बेसन चीला", "calories": 180, "protein": 10, "carbs": 20, "fats": 7, "serving": "2 chillas"},
        ],
        "non_veg": [
            {"name": "Egg Bhurji with Roti", "name_hindi": "अंडा भुर्जी रोटी", "calories": 350, "protein": 18, "carbs": 30, "fats": 16, "serving": "2 eggs + 1 roti"},
            {"name": "Boiled Eggs", "name_hindi": "उबले अंडे", "calories": 140, "protein": 12, "carbs": 1, "fats": 10, "serving": "2 eggs"},
            {"name": "Omelette with Toast", "name_hindi": "ऑमलेट टोस्ट", "calories": 320, "protein": 16, "carbs": 25, "fats": 18, "serving": "2 eggs + toast"},
        ],
        "vegan": [
            {"name": "Poha with Peanuts", "name_hindi": "मूंगफली पोहा", "calories": 280, "protein": 8, "carbs": 45, "fats": 8, "serving": "1 plate"},
            {"name": "Ragi Dosa", "name_hindi": "रागी दोसा", "calories": 200, "protein": 6, "carbs": 40, "fats": 3, "serving": "1 dosa"},
            {"name": "Fruit Bowl with Nuts", "name_hindi": "फ्रूट बाउल", "calories": 250, "protein": 6, "carbs": 40, "fats": 10, "serving": "1 bowl"},
        ]
    },
    "lunch": {
        "veg": [
            {"name": "Dal Rice with Sabzi", "name_hindi": "दाल चावल सब्जी", "calories": 450, "protein": 15, "carbs": 70, "fats": 12, "serving": "1 plate"},
            {"name": "Rajma Chawal", "name_hindi": "राजमा चावल", "calories": 500, "protein": 18, "carbs": 75, "fats": 14, "serving": "1 plate"},
            {"name": "Chole with Rice", "name_hindi": "छोले चावल", "calories": 480, "protein": 16, "carbs": 70, "fats": 15, "serving": "1 plate"},
            {"name": "Paneer Bhurji with Roti", "name_hindi": "पनीर भुर्जी रोटी", "calories": 500, "protein": 25, "carbs": 45, "fats": 22, "serving": "100g paneer + 2 rotis"},
            {"name": "Kadhi Chawal", "name_hindi": "कढ़ी चावल", "calories": 400, "protein": 12, "carbs": 60, "fats": 12, "serving": "1 plate"},
            {"name": "Palak Paneer with Roti", "name_hindi": "पालक पनीर रोटी", "calories": 480, "protein": 22, "carbs": 40, "fats": 24, "serving": "sabzi + 2 rotis"},
        ],
        "non_veg": [
            {"name": "Chicken Curry with Rice", "name_hindi": "चिकन करी चावल", "calories": 550, "protein": 35, "carbs": 55, "fats": 18, "serving": "150g chicken + rice"},
            {"name": "Fish Curry with Rice", "name_hindi": "मछली करी चावल", "calories": 500, "protein": 32, "carbs": 55, "fats": 15, "serving": "150g fish + rice"},
            {"name": "Egg Curry with Roti", "name_hindi": "अंडा करी रोटी", "calories": 450, "protein": 22, "carbs": 45, "fats": 20, "serving": "2 eggs + 2 rotis"},
            {"name": "Chicken Biryani", "name_hindi": "चिकन बिरयानी", "calories": 600, "protein": 30, "carbs": 70, "fats": 20, "serving": "1 plate"},
        ],
        "vegan": [
            {"name": "Rajma Chawal (No Ghee)", "name_hindi": "राजमा चावल", "calories": 450, "protein": 16, "carbs": 75, "fats": 8, "serving": "1 plate"},
            {"name": "Chana Masala with Rice", "name_hindi": "चना मसाला चावल", "calories": 470, "protein": 17, "carbs": 70, "fats": 12, "serving": "1 plate"},
            {"name": "Dal Tadka with Rice", "name_hindi": "दाल तड़का चावल", "calories": 430, "protein": 15, "carbs": 68, "fats": 10, "serving": "1 plate"},
        ]
    },
    "dinner": {
        "veg": [
            {"name": "Khichdi with Papad", "name_hindi": "खिचड़ी पापड़", "calories": 350, "protein": 12, "carbs": 55, "fats": 8, "serving": "1 bowl"},
            {"name": "Roti with Dal", "name_hindi": "रोटी दाल", "calories": 380, "protein": 14, "carbs": 55, "fats": 10, "serving": "2 rotis + dal"},
            {"name": "Vegetable Soup with Bread", "name_hindi": "वेज सूप ब्रेड", "calories": 250, "protein": 8, "carbs": 40, "fats": 6, "serving": "1 bowl + bread"},
            {"name": "Paneer Tikka with Salad", "name_hindi": "पनीर टिक्का सलाद", "calories": 350, "protein": 22, "carbs": 15, "fats": 24, "serving": "100g paneer"},
            {"name": "Mixed Dal with Jeera Rice", "name_hindi": "मिक्स दाल जीरा राइस", "calories": 400, "protein": 15, "carbs": 60, "fats": 10, "serving": "1 plate"},
        ],
        "non_veg": [
            {"name": "Grilled Chicken with Salad", "name_hindi": "ग्रिल्ड चिकन सलाद", "calories": 380, "protein": 40, "carbs": 10, "fats": 20, "serving": "150g chicken"},
            {"name": "Fish Tikka with Veggies", "name_hindi": "फिश टिक्का", "calories": 320, "protein": 35, "carbs": 8, "fats": 16, "serving": "150g fish"},
            {"name": "Chicken Soup", "name_hindi": "चिकन सूप", "calories": 180, "protein": 20, "carbs": 10, "fats": 6, "serving": "1 large bowl"},
            {"name": "Tandoori Chicken with Roti", "name_hindi": "तंदूरी चिकन रोटी", "calories": 450, "protein": 38, "carbs": 30, "fats": 18, "serving": "2 pieces + 1 roti"},
        ],
        "vegan": [
            {"name": "Moong Dal Khichdi", "name_hindi": "मूंग दाल खिचड़ी", "calories": 320, "protein": 14, "carbs": 52, "fats": 6, "serving": "1 bowl"},
            {"name": "Vegetable Stir Fry with Quinoa", "name_hindi": "वेज स्टिर फ्राई क्विनोआ", "calories": 350, "protein": 12, "carbs": 50, "fats": 10, "serving": "1 plate"},
            {"name": "Tofu Curry with Brown Rice", "name_hindi": "टोफू करी ब्राउन राइस", "calories": 400, "protein": 20, "carbs": 48, "fats": 14, "serving": "1 plate"},
        ]
    },
    "snacks": {
        "veg": [
            {"name": "Greek Yogurt with Fruits", "name_hindi": "दही फल", "calories": 150, "protein": 12, "carbs": 18, "fats": 4, "serving": "150g"},
            {"name": "Roasted Chana", "name_hindi": "भुने चने", "calories": 120, "protein": 8, "carbs": 18, "fats": 2, "serving": "30g"},
            {"name": "Paneer Cubes", "name_hindi": "पनीर", "calories": 150, "protein": 10, "carbs": 2, "fats": 12, "serving": "50g"},
            {"name": "Mixed Nuts", "name_hindi": "मिक्स नट्स", "calories": 180, "protein": 6, "carbs": 6, "fats": 16, "serving": "30g"},
            {"name": "Banana with Peanut Butter", "name_hindi": "केला पीनट बटर", "calories": 250, "protein": 8, "carbs": 30, "fats": 14, "serving": "1 banana + 1 tbsp"},
            {"name": "Sprouts Chaat", "name_hindi": "स्प्राउट्स चाट", "calories": 150, "protein": 10, "carbs": 22, "fats": 3, "serving": "1 bowl"},
            {"name": "Makhana (Fox Nuts)", "name_hindi": "मखाना", "calories": 100, "protein": 4, "carbs": 18, "fats": 1, "serving": "30g"},
        ],
        "non_veg": [
            {"name": "Boiled Egg Whites", "name_hindi": "उबले अंडे का सफेद", "calories": 50, "protein": 11, "carbs": 0, "fats": 0, "serving": "3 whites"},
            {"name": "Chicken Tikka (2 pcs)", "name_hindi": "चिकन टिक्का", "calories": 150, "protein": 20, "carbs": 2, "fats": 7, "serving": "2 pieces"},
        ],
        "vegan": [
            {"name": "Roasted Chickpeas", "name_hindi": "भुने छोले", "calories": 130, "protein": 7, "carbs": 20, "fats": 3, "serving": "30g"},
            {"name": "Hummus with Veggies", "name_hindi": "हम्मस सब्जी", "calories": 150, "protein": 6, "carbs": 15, "fats": 8, "serving": "50g hummus"},
            {"name": "Trail Mix", "name_hindi": "ट्रेल मिक्स", "calories": 200, "protein": 6, "carbs": 20, "fats": 12, "serving": "40g"},
        ]
    },
    "protein_supplements": {
        "veg": [{"name": "Whey Protein Shake", "calories": 120, "protein": 24, "carbs": 3, "fats": 1, "serving": "1 scoop"}],
        "non_veg": [{"name": "Whey Protein Shake", "calories": 120, "protein": 24, "carbs": 3, "fats": 1, "serving": "1 scoop"}],
        "vegan": [{"name": "Pea Protein Shake", "calories": 110, "protein": 22, "carbs": 2, "fats": 2, "serving": "1 scoop"}]
    }
}


def calculate_bmr(user: User) -> float:
    weight, height, age = user.weight_kg, user.height_cm, user.age
    if user.gender.lower() in ["male", "m"]:
        bmr = (10 * weight) + (6.25 * height) - (5 * age) + 5
    else:
        bmr = (10 * weight) + (6.25 * height) - (5 * age) - 161
    return round(bmr, 2)


def calculate_tdee(bmr: float, activity_level: str = "moderate") -> float:
    activity_multipliers = {"sedentary": 1.2, "light": 1.375, "moderate": 1.55, "active": 1.725, "very_active": 1.9}
    return round(bmr * activity_multipliers.get(activity_level, 1.55), 2)


def calculate_target_calories(tdee: float, goal: str) -> int:
    adjustment = CALORIE_ADJUSTMENTS.get(goal, 0)
    return int(tdee + adjustment)


def calculate_macros(target_calories: int, goal: str) -> Dict[str, int]:
    ratios = MACRO_RATIOS.get(goal, {"protein": 30, "carbs": 40, "fats": 30})
    return {
        "protein_grams": int((target_calories * ratios["protein"] / 100) / 4),
        "carbs_grams": int((target_calories * ratios["carbs"] / 100) / 4),
        "fats_grams": int((target_calories * ratios["fats"] / 100) / 9),
        "fiber_grams": 25 if target_calories < 2000 else 30
    }


def select_meal(meal_type: str, dietary_preference: str, target_calories: int, allergies: List[str] = None) -> Dict:
    import random
    preference_key = dietary_preference.lower().replace("-", "_")
    if preference_key == "non_veg":
        preference_key = "non_veg"
    
    available_meals = INDIAN_FOODS.get(meal_type, {}).get(preference_key, [])
    if not available_meals:
        available_meals = INDIAN_FOODS.get(meal_type, {}).get("veg", [])
    
    if allergies:
        allergies_lower = [a.lower() for a in allergies]
        available_meals = [meal for meal in available_meals if not any(allergy in meal.get("name", "").lower() for allergy in allergies_lower)]
    
    if available_meals:
        return random.choice(available_meals)
    return {"name": "Custom Meal", "calories": target_calories // 4, "protein": 20, "carbs": 30, "fats": 10, "serving": "As needed"}


def generate_daily_meal_plan(user: User, plan_date: datetime = None, is_workout_day: bool = True) -> Dict:
    if plan_date is None:
        plan_date = datetime.now()
    
    bmr = calculate_bmr(user)
    activity_map = {"Beginner": "moderate", "Intermediate": "active", "Advanced": "very_active"}
    activity = activity_map.get(user.fitness_level, "moderate")
    tdee = calculate_tdee(bmr, activity)
    
    if is_workout_day:
        tdee += 200
    
    target_calories = calculate_target_calories(tdee, user.goal)
    macros = calculate_macros(target_calories, user.goal)
    allergies = user.allergies.split(",") if user.allergies else []
    
    breakfast_cals = int(target_calories * 0.25)
    lunch_cals = int(target_calories * 0.35)
    dinner_cals = int(target_calories * 0.25)
    snack_cals = int(target_calories * 0.15)
    
    meals = {
        "breakfast": {"time": "7:00 - 8:00 AM", "meal": select_meal("breakfast", user.dietary_preference, breakfast_cals, allergies), "target_calories": breakfast_cals},
        "mid_morning_snack": {"time": "10:00 - 10:30 AM", "meal": select_meal("snacks", user.dietary_preference, snack_cals // 2, allergies), "target_calories": snack_cals // 2},
        "lunch": {"time": "12:30 - 1:30 PM", "meal": select_meal("lunch", user.dietary_preference, lunch_cals, allergies), "target_calories": lunch_cals},
        "evening_snack": {"time": "4:00 - 5:00 PM", "meal": select_meal("snacks", user.dietary_preference, snack_cals // 2, allergies), "target_calories": snack_cals // 2},
        "dinner": {"time": "7:30 - 8:30 PM", "meal": select_meal("dinner", user.dietary_preference, dinner_cals, allergies), "target_calories": dinner_cals}
    }
    
    if user.goal == "Muscle gain":
        meals["post_workout"] = {"time": "Post Workout", "meal": select_meal("protein_supplements", user.dietary_preference, 120, allergies), "target_calories": 120}
    
    total_calories = sum(m["meal"]["calories"] for m in meals.values())
    total_protein = sum(m["meal"]["protein"] for m in meals.values())
    total_carbs = sum(m["meal"]["carbs"] for m in meals.values())
    total_fats = sum(m["meal"]["fats"] for m in meals.values())
    
    return {
        "plan_date": plan_date, "is_workout_day": is_workout_day, "bmr": bmr, "tdee": tdee,
        "target_calories": target_calories, "macros": macros, "meals": meals,
        "totals": {"calories": total_calories, "protein": total_protein, "carbs": total_carbs, "fats": total_fats}
    }


def save_diet_plan(db: Session, user: User, plan_data: Dict) -> DietPlan:
    diet_plan = DietPlan(
        user_id=user.id, plan_date=plan_data["plan_date"],
        plan_type="workout_day" if plan_data["is_workout_day"] else "rest_day",
        bmr=plan_data["bmr"], tdee=plan_data["tdee"], target_calories=plan_data["target_calories"],
        protein_grams=plan_data["macros"]["protein_grams"], carbs_grams=plan_data["macros"]["carbs_grams"],
        fats_grams=plan_data["macros"]["fats_grams"], fiber_grams=plan_data["macros"]["fiber_grams"],
        meals_json=json.dumps(plan_data["meals"], default=str),
        dietary_preference=user.dietary_preference, is_indian_style=True
    )
    db.add(diet_plan)
    db.commit()
    db.refresh(diet_plan)
    return diet_plan


def get_hydration_recommendation(user: User) -> Dict:
    base_water_ml = user.weight_kg * 33
    activity_bonus = {"Beginner": 0, "Intermediate": 500, "Advanced": 1000}
    water_ml = base_water_ml + activity_bonus.get(user.fitness_level, 0)
    return {
        "daily_water_liters": round(water_ml / 1000, 1),
        "glasses": int(water_ml / 250),
        "tip": "Drink water throughout the day. Have a glass 30 mins before meals."
    }
