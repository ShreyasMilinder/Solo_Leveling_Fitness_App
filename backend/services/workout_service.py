"""
Workout Generation Service - Creates personalized workout plans
"""
import json
import random
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from backend.models.user import User
from backend.models.workout import Workout
from backend.config import FITNESS_LEVEL_MULTIPLIERS, BASE_XP_PER_WORKOUT


# Exercise Database
EXERCISE_DATABASE = {
    "push": {
        "None": [
            {"name": "Push-ups", "sets": 3, "reps": "10-15", "rest": 60, "difficulty": "Beginner", "muscles": "Chest, Shoulders, Triceps"},
            {"name": "Diamond Push-ups", "sets": 3, "reps": "8-12", "rest": 60, "difficulty": "Intermediate", "muscles": "Triceps, Chest"},
            {"name": "Pike Push-ups", "sets": 3, "reps": "8-12", "rest": 60, "difficulty": "Intermediate", "muscles": "Shoulders"},
            {"name": "Wide Push-ups", "sets": 3, "reps": "12-15", "rest": 60, "difficulty": "Beginner", "muscles": "Chest"},
            {"name": "Tricep Dips (Chair)", "sets": 3, "reps": "10-15", "rest": 60, "difficulty": "Beginner", "muscles": "Triceps"},
        ],
        "Dumbbells": [
            {"name": "Dumbbell Bench Press", "sets": 4, "reps": "8-12", "rest": 90, "difficulty": "Beginner", "muscles": "Chest"},
            {"name": "Dumbbell Shoulder Press", "sets": 4, "reps": "8-12", "rest": 90, "difficulty": "Beginner", "muscles": "Shoulders"},
            {"name": "Dumbbell Flyes", "sets": 3, "reps": "10-12", "rest": 60, "difficulty": "Beginner", "muscles": "Chest"},
            {"name": "Dumbbell Lateral Raises", "sets": 3, "reps": "12-15", "rest": 60, "difficulty": "Beginner", "muscles": "Shoulders"},
            {"name": "Dumbbell Tricep Extension", "sets": 3, "reps": "10-12", "rest": 60, "difficulty": "Beginner", "muscles": "Triceps"},
        ],
        "Full gym": [
            {"name": "Barbell Bench Press", "sets": 4, "reps": "6-10", "rest": 120, "difficulty": "Intermediate", "muscles": "Chest"},
            {"name": "Incline Dumbbell Press", "sets": 4, "reps": "8-12", "rest": 90, "difficulty": "Intermediate", "muscles": "Upper Chest"},
            {"name": "Cable Flyes", "sets": 3, "reps": "12-15", "rest": 60, "difficulty": "Beginner", "muscles": "Chest"},
            {"name": "Machine Shoulder Press", "sets": 4, "reps": "10-12", "rest": 90, "difficulty": "Beginner", "muscles": "Shoulders"},
            {"name": "Tricep Pushdown", "sets": 3, "reps": "12-15", "rest": 60, "difficulty": "Beginner", "muscles": "Triceps"},
        ]
    },
    "pull": {
        "None": [
            {"name": "Inverted Rows (Table)", "sets": 3, "reps": "8-12", "rest": 60, "difficulty": "Beginner", "muscles": "Back, Biceps"},
            {"name": "Superman Hold", "sets": 3, "reps": "30 sec", "rest": 45, "difficulty": "Beginner", "muscles": "Lower Back"},
            {"name": "Doorway Rows", "sets": 3, "reps": "10-15", "rest": 60, "difficulty": "Beginner", "muscles": "Back"},
            {"name": "Reverse Snow Angels", "sets": 3, "reps": "12-15", "rest": 45, "difficulty": "Beginner", "muscles": "Back"},
        ],
        "Dumbbells": [
            {"name": "Dumbbell Rows", "sets": 4, "reps": "8-12", "rest": 90, "difficulty": "Beginner", "muscles": "Back"},
            {"name": "Dumbbell Bicep Curls", "sets": 3, "reps": "10-12", "rest": 60, "difficulty": "Beginner", "muscles": "Biceps"},
            {"name": "Dumbbell Reverse Flyes", "sets": 3, "reps": "12-15", "rest": 60, "difficulty": "Beginner", "muscles": "Rear Delts"},
            {"name": "Hammer Curls", "sets": 3, "reps": "10-12", "rest": 60, "difficulty": "Beginner", "muscles": "Biceps"},
        ],
        "Full gym": [
            {"name": "Lat Pulldown", "sets": 4, "reps": "10-12", "rest": 90, "difficulty": "Beginner", "muscles": "Lats"},
            {"name": "Seated Cable Rows", "sets": 4, "reps": "10-12", "rest": 90, "difficulty": "Beginner", "muscles": "Back"},
            {"name": "Pull-ups", "sets": 3, "reps": "6-10", "rest": 90, "difficulty": "Intermediate", "muscles": "Back, Biceps"},
            {"name": "Face Pulls", "sets": 3, "reps": "15-20", "rest": 60, "difficulty": "Beginner", "muscles": "Rear Delts"},
            {"name": "Cable Bicep Curls", "sets": 3, "reps": "12-15", "rest": 60, "difficulty": "Beginner", "muscles": "Biceps"},
        ]
    },
    "legs": {
        "None": [
            {"name": "Bodyweight Squats", "sets": 3, "reps": "15-20", "rest": 60, "difficulty": "Beginner", "muscles": "Quads, Glutes"},
            {"name": "Lunges", "sets": 3, "reps": "12 each", "rest": 60, "difficulty": "Beginner", "muscles": "Quads, Glutes"},
            {"name": "Glute Bridges", "sets": 3, "reps": "15-20", "rest": 60, "difficulty": "Beginner", "muscles": "Glutes"},
            {"name": "Calf Raises", "sets": 3, "reps": "20-25", "rest": 45, "difficulty": "Beginner", "muscles": "Calves"},
            {"name": "Wall Sit", "sets": 3, "reps": "30-60 sec", "rest": 60, "difficulty": "Beginner", "muscles": "Quads"},
            {"name": "Jump Squats", "sets": 3, "reps": "10-15", "rest": 60, "difficulty": "Intermediate", "muscles": "Quads, Glutes"},
        ],
        "Dumbbells": [
            {"name": "Goblet Squats", "sets": 4, "reps": "10-15", "rest": 90, "difficulty": "Beginner", "muscles": "Quads, Glutes"},
            {"name": "Dumbbell Lunges", "sets": 3, "reps": "10 each", "rest": 90, "difficulty": "Beginner", "muscles": "Quads, Glutes"},
            {"name": "Dumbbell Romanian Deadlifts", "sets": 4, "reps": "10-12", "rest": 90, "difficulty": "Intermediate", "muscles": "Hamstrings, Glutes"},
            {"name": "Dumbbell Calf Raises", "sets": 3, "reps": "15-20", "rest": 45, "difficulty": "Beginner", "muscles": "Calves"},
        ],
        "Full gym": [
            {"name": "Leg Press", "sets": 4, "reps": "10-15", "rest": 120, "difficulty": "Beginner", "muscles": "Quads, Glutes"},
            {"name": "Leg Extensions", "sets": 3, "reps": "12-15", "rest": 60, "difficulty": "Beginner", "muscles": "Quads"},
            {"name": "Leg Curls", "sets": 3, "reps": "12-15", "rest": 60, "difficulty": "Beginner", "muscles": "Hamstrings"},
            {"name": "Hack Squats", "sets": 4, "reps": "10-12", "rest": 120, "difficulty": "Intermediate", "muscles": "Quads"},
            {"name": "Seated Calf Raises", "sets": 4, "reps": "15-20", "rest": 45, "difficulty": "Beginner", "muscles": "Calves"},
        ]
    },
    "core": {
        "None": [
            {"name": "Plank", "sets": 3, "reps": "30-60 sec", "rest": 45, "difficulty": "Beginner", "muscles": "Core"},
            {"name": "Crunches", "sets": 3, "reps": "15-20", "rest": 45, "difficulty": "Beginner", "muscles": "Abs"},
            {"name": "Mountain Climbers", "sets": 3, "reps": "20 each", "rest": 45, "difficulty": "Beginner", "muscles": "Core"},
            {"name": "Bicycle Crunches", "sets": 3, "reps": "20 each", "rest": 45, "difficulty": "Beginner", "muscles": "Obliques"},
            {"name": "Leg Raises", "sets": 3, "reps": "12-15", "rest": 45, "difficulty": "Intermediate", "muscles": "Lower Abs"},
            {"name": "Russian Twists", "sets": 3, "reps": "20 each", "rest": 45, "difficulty": "Beginner", "muscles": "Obliques"},
        ],
        "Dumbbells": [
            {"name": "Weighted Crunches", "sets": 3, "reps": "12-15", "rest": 60, "difficulty": "Intermediate", "muscles": "Abs"},
            {"name": "Dumbbell Side Bends", "sets": 3, "reps": "12 each", "rest": 45, "difficulty": "Beginner", "muscles": "Obliques"},
            {"name": "Weighted Russian Twists", "sets": 3, "reps": "15 each", "rest": 60, "difficulty": "Intermediate", "muscles": "Obliques"},
        ],
        "Full gym": [
            {"name": "Cable Crunches", "sets": 3, "reps": "15-20", "rest": 60, "difficulty": "Beginner", "muscles": "Abs"},
            {"name": "Hanging Leg Raises", "sets": 3, "reps": "10-15", "rest": 60, "difficulty": "Intermediate", "muscles": "Lower Abs"},
        ]
    },
    "cardio": {
        "None": [
            {"name": "Jumping Jacks", "sets": 3, "reps": "30 sec", "rest": 30, "difficulty": "Beginner", "muscles": "Full Body"},
            {"name": "High Knees", "sets": 3, "reps": "30 sec", "rest": 30, "difficulty": "Beginner", "muscles": "Legs, Core"},
            {"name": "Burpees", "sets": 3, "reps": "10-15", "rest": 60, "difficulty": "Intermediate", "muscles": "Full Body"},
            {"name": "Mountain Climbers", "sets": 3, "reps": "30 sec", "rest": 30, "difficulty": "Beginner", "muscles": "Core"},
            {"name": "Skater Jumps", "sets": 3, "reps": "20", "rest": 45, "difficulty": "Intermediate", "muscles": "Legs"},
        ],
        "Dumbbells": [
            {"name": "Dumbbell Thrusters", "sets": 3, "reps": "12-15", "rest": 60, "difficulty": "Intermediate", "muscles": "Full Body"},
            {"name": "Dumbbell Swings", "sets": 3, "reps": "15-20", "rest": 60, "difficulty": "Intermediate", "muscles": "Full Body"},
        ],
        "Full gym": [
            {"name": "Rowing Machine", "sets": 1, "reps": "10-15 min", "rest": 0, "difficulty": "Beginner", "muscles": "Full Body"},
            {"name": "Stair Climber", "sets": 1, "reps": "10-15 min", "rest": 0, "difficulty": "Beginner", "muscles": "Legs"},
            {"name": "Battle Ropes", "sets": 4, "reps": "30 sec", "rest": 30, "difficulty": "Intermediate", "muscles": "Full Body"},
        ]
    }
}

QUEST_NAMES = {
    "push": ["Strength of the Monarch", "Iron Will Training", "Power Surge Protocol"],
    "pull": ["Shadow Extraction Drills", "Hunter's Back Development", "Pull of Destiny"],
    "legs": ["Speed of the Shadow", "Lower Body Dominance", "Foundation of Power"],
    "core": ["Core of the Hunter", "Stability Protocol", "Inner Strength Quest"],
    "cardio": ["Endurance Gate Challenge", "Stamina Building Quest", "Heart of a Hunter"],
    "full_body": ["Full Hunter Assessment", "Total Body Quest", "Complete Warrior Training"],
    "rest": ["Recovery Protocol", "Shadow Rest", "Regeneration Day"]
}


def get_workout_split(fitness_level: str, goal: str) -> List[str]:
    if fitness_level == "Beginner":
        return ["full_body", "rest", "full_body", "rest", "full_body", "rest", "rest"]
    elif fitness_level == "Intermediate":
        if goal in ["Muscle gain", "Strength"]:
            return ["push", "pull", "legs", "rest", "push", "pull", "rest"]
        else:
            return ["push", "legs", "cardio", "pull", "legs", "cardio", "rest"]
    else:
        return ["push", "pull", "legs", "push", "pull", "legs", "rest"]


def generate_single_workout(user: User, workout_type: str, scheduled_date: datetime, difficulty: str = "Normal") -> Dict:
    equipment = user.equipment if user.equipment else "None"
    fitness_level = user.fitness_level if user.fitness_level else "Beginner"
    exercises = []
    
    if workout_type == "full_body":
        for category in ["push", "pull", "legs", "core"]:
            available = EXERCISE_DATABASE.get(category, {}).get(equipment, EXERCISE_DATABASE.get(category, {}).get("None", []))
            if available:
                suitable = [e for e in available if _difficulty_appropriate(e["difficulty"], fitness_level)]
                if suitable:
                    exercises.extend(random.sample(suitable, min(2, len(suitable))))
    elif workout_type == "rest":
        exercises = [
            {"name": "Light Stretching", "sets": 1, "reps": "10 min", "rest": 0, "difficulty": "Beginner", "muscles": "Full Body"},
            {"name": "Deep Breathing", "sets": 3, "reps": "2 min", "rest": 60, "difficulty": "Beginner", "muscles": "Recovery"}
        ]
    else:
        available = EXERCISE_DATABASE.get(workout_type, {}).get(equipment, EXERCISE_DATABASE.get(workout_type, {}).get("None", []))
        if available:
            suitable = [e for e in available if _difficulty_appropriate(e["difficulty"], fitness_level)]
            if suitable:
                num_exercises = 4 if fitness_level == "Beginner" else 5 if fitness_level == "Intermediate" else 6
                exercises = random.sample(suitable, min(num_exercises, len(suitable)))
        
        core_exercises = EXERCISE_DATABASE.get("core", {}).get(equipment, EXERCISE_DATABASE.get("core", {}).get("None", []))
        if core_exercises and workout_type != "core":
            suitable_core = [e for e in core_exercises if _difficulty_appropriate(e["difficulty"], fitness_level)]
            if suitable_core:
                exercises.extend(random.sample(suitable_core, min(2, len(suitable_core))))
    
    exercises = _apply_progressive_overload(exercises, user.level)
    duration = max(30, sum((e.get("sets", 3) * 2) for e in exercises))
    quest_names = QUEST_NAMES.get(workout_type, ["Daily Quest"])
    quest_name = random.choice(quest_names)
    xp_reward = calculate_xp_reward(workout_type, difficulty, fitness_level)
    
    return {
        "quest_name": quest_name,
        "quest_type": "Daily",
        "difficulty": difficulty,
        "workout_type": workout_type,
        "target_muscles": _get_target_muscles(exercises),
        "scheduled_date": scheduled_date,
        "duration_minutes": duration,
        "exercises_json": json.dumps(exercises),
        "xp_reward": xp_reward
    }


def _difficulty_appropriate(exercise_difficulty: str, user_fitness_level: str) -> bool:
    difficulty_order = ["Beginner", "Intermediate", "Advanced"]
    exercise_idx = difficulty_order.index(exercise_difficulty) if exercise_difficulty in difficulty_order else 0
    user_idx = difficulty_order.index(user_fitness_level) if user_fitness_level in difficulty_order else 0
    return exercise_idx <= user_idx


def _apply_progressive_overload(exercises: List[Dict], user_level: int) -> List[Dict]:
    for exercise in exercises:
        level_bonus = user_level // 5
        if isinstance(exercise.get("sets"), int):
            exercise["sets"] = min(exercise["sets"] + level_bonus, 6)
    return exercises


def _get_target_muscles(exercises: List[Dict]) -> str:
    muscles = set()
    for e in exercises:
        if "muscles" in e:
            for m in e["muscles"].split(", "):
                muscles.add(m)
    return ", ".join(list(muscles)[:5])


def calculate_xp_reward(workout_type: str, difficulty: str, fitness_level: str) -> int:
    base_xp = BASE_XP_PER_WORKOUT
    type_multipliers = {"push": 1.0, "pull": 1.0, "legs": 1.2, "full_body": 1.3, "cardio": 0.8, "core": 0.7, "rest": 0.3}
    base_xp *= type_multipliers.get(workout_type, 1.0)
    difficulty_multipliers = {"Easy": 0.8, "Normal": 1.0, "Hard": 1.5, "Boss": 2.0}
    base_xp *= difficulty_multipliers.get(difficulty, 1.0)
    base_xp *= FITNESS_LEVEL_MULTIPLIERS.get(fitness_level, 1.0)
    return int(base_xp)


def generate_weekly_workout_plan(db: Session, user: User) -> List[Workout]:
    split = get_workout_split(user.fitness_level, user.goal)
    workouts = []
    start_date = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    
    for day_offset, workout_type in enumerate(split):
        scheduled_date = start_date + timedelta(days=day_offset)
        if day_offset in [2, 4]:
            difficulty = "Hard"
        elif day_offset == 5:
            difficulty = "Boss" if user.level >= 10 else "Hard"
        else:
            difficulty = "Normal"
        
        workout_data = generate_single_workout(user, workout_type, scheduled_date, difficulty)
        workout = Workout(user_id=user.id, **workout_data)
        db.add(workout)
        workouts.append(workout)
    
    db.commit()
    for w in workouts:
        db.refresh(w)
    return workouts


def get_todays_workout(db: Session, user_id: int) -> Optional[Workout]:
    today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    today_end = today_start + timedelta(days=1)
    return db.query(Workout).filter(
        Workout.user_id == user_id,
        Workout.scheduled_date >= today_start,
        Workout.scheduled_date < today_end,
        Workout.is_completed == False
    ).first()


def complete_workout(db: Session, workout: Workout, user: User, feedback: str = "perfect", actual_duration: int = None) -> Dict:
    from backend.services.leveling_service import add_xp, update_stats_from_workout
    
    feedback_multipliers = {"easy": 0.8, "perfect": 1.0, "hard": 1.2}
    multiplier = feedback_multipliers.get(feedback, 1.0)
    xp_earned = int(workout.xp_reward * multiplier)
    
    workout.is_completed = True
    workout.completed_at = datetime.utcnow()
    workout.user_feedback = feedback
    workout.actual_duration = actual_duration or workout.duration_minutes
    workout.xp_earned = xp_earned
    
    level_up = add_xp(db, user, xp_earned)
    stat_changes = update_stats_from_workout(db, user, workout.workout_type, feedback)
    _update_streak(db, user)
    db.commit()
    
    return {"xp_earned": xp_earned, "level_up": level_up, "new_level": user.level, "stat_changes": stat_changes, "streak": user.current_streak}


def _update_streak(db: Session, user: User):
    today = datetime.now().date()
    if user.last_workout_date:
        last_date = user.last_workout_date.date()
        days_diff = (today - last_date).days
        if days_diff == 1:
            user.current_streak += 1
        elif days_diff > 1:
            user.current_streak = 1
    else:
        user.current_streak = 1
    
    if user.current_streak > user.longest_streak:
        user.longest_streak = user.current_streak
    user.last_workout_date = datetime.now()
    user.total_workouts += 1
