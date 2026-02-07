"""
Leveling Service - RPG-style progression system
"""
from datetime import datetime, timedelta
from typing import Dict, List
from sqlalchemy.orm import Session
from backend.models.user import User
from backend.models.progress import ProgressLog
from backend.config import XP_PER_LEVEL, LEVEL_SCALING_FACTOR, STAT_GAINS, FITNESS_LEVEL_MULTIPLIERS


def calculate_xp_for_level(level: int) -> int:
    return int(XP_PER_LEVEL * (LEVEL_SCALING_FACTOR ** (level - 1)))


def add_xp(db: Session, user: User, xp_amount: int) -> bool:
    user.total_xp += xp_amount
    user.current_xp += xp_amount
    leveled_up = False
    
    while user.current_xp >= calculate_xp_for_level(user.level):
        overflow_xp = user.current_xp - calculate_xp_for_level(user.level)
        user.level += 1
        user.current_xp = overflow_xp
        leveled_up = True
        _apply_level_up_bonuses(user)
    
    db.commit()
    return leveled_up


def _apply_level_up_bonuses(user: User):
    user.strength += 0.5
    user.agility += 0.5
    user.endurance += 0.5
    user.stamina += 0.5
    
    if user.level % 5 == 0:
        user.strength += 1
        user.agility += 1
        user.endurance += 1
        user.stamina += 1
    
    if user.level % 10 == 0:
        user.strength += 2
        user.agility += 2
        user.endurance += 2
        user.stamina += 2


def update_stats_from_workout(db: Session, user: User, workout_type: str, feedback: str = "perfect") -> Dict[str, float]:
    stat_changes = {}
    feedback_mult = {"easy": 0.7, "perfect": 1.0, "hard": 1.3}
    mult = feedback_mult.get(feedback, 1.0)
    level_mult = FITNESS_LEVEL_MULTIPLIERS.get(user.fitness_level, 1.0)
    
    for stat, type_gains in STAT_GAINS.items():
        base_gain = type_gains.get(workout_type, 0.5)
        actual_gain = base_gain * mult * level_mult
        current_value = getattr(user, stat, 10)
        new_value = current_value + actual_gain
        setattr(user, stat, round(new_value, 2))
        stat_changes[stat] = round(actual_gain, 2)
    
    db.commit()
    return stat_changes


def get_rank_title(level: int) -> str:
    if level < 5:
        return "E-Rank Hunter"
    elif level < 10:
        return "D-Rank Hunter"
    elif level < 20:
        return "C-Rank Hunter"
    elif level < 35:
        return "B-Rank Hunter"
    elif level < 50:
        return "A-Rank Hunter"
    elif level < 75:
        return "S-Rank Hunter"
    else:
        return "National Level Hunter"


def get_rank_color(level: int) -> str:
    if level < 5:
        return "#808080"
    elif level < 10:
        return "#00FF00"
    elif level < 20:
        return "#0000FF"
    elif level < 35:
        return "#800080"
    elif level < 50:
        return "#FFD700"
    elif level < 75:
        return "#FF4500"
    else:
        return "#FF0000"


def get_level_progress(user: User) -> Dict:
    xp_needed = calculate_xp_for_level(user.level)
    progress_percent = (user.current_xp / xp_needed) * 100 if xp_needed > 0 else 0
    return {
        "current_level": user.level, "current_xp": user.current_xp,
        "xp_for_next_level": xp_needed, "progress_percent": round(progress_percent, 1),
        "total_xp": user.total_xp, "rank_title": get_rank_title(user.level), "rank_color": get_rank_color(user.level)
    }


def get_stat_overview(user: User) -> Dict:
    return {
        "strength": {"value": round(user.strength, 1), "description": "Physical power and lifting capacity", "icon": "💪"},
        "agility": {"value": round(user.agility, 1), "description": "Speed and movement efficiency", "icon": "⚡"},
        "endurance": {"value": round(user.endurance, 1), "description": "Ability to sustain prolonged effort", "icon": "🏃"},
        "stamina": {"value": round(user.stamina, 1), "description": "Overall energy and recovery", "icon": "❤️"}
    }


def calculate_power_level(user: User) -> int:
    base_power = (user.strength * 2.5 + user.agility * 2 + user.endurance * 2 + user.stamina * 1.5)
    level_bonus = user.level * 50
    streak_bonus = user.current_streak * 10
    return int(base_power + level_bonus + streak_bonus)


def create_progress_log(db: Session, user: User, notes: str = None) -> ProgressLog:
    log = ProgressLog(
        user_id=user.id, log_date=datetime.utcnow(), weight_kg=user.weight_kg,
        body_fat_percent=user.body_fat_percent, muscle_mass_kg=user.muscle_mass_kg,
        level=user.level, strength=user.strength, agility=user.agility,
        endurance=user.endurance, stamina=user.stamina, workouts_completed=user.total_workouts,
        total_xp_earned=user.total_xp, streak=user.current_streak, notes=notes
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return log


def get_weekly_progress(db: Session, user_id: int) -> Dict:
    week_ago = datetime.utcnow() - timedelta(days=7)
    logs = db.query(ProgressLog).filter(
        ProgressLog.user_id == user_id, ProgressLog.log_date >= week_ago
    ).order_by(ProgressLog.log_date.asc()).all()
    
    if not logs:
        return {"message": "No progress data available", "data": []}
    
    progress_data = [
        {"date": log.log_date.strftime("%Y-%m-%d"), "weight": log.weight_kg,
         "strength": log.strength, "agility": log.agility, "endurance": log.endurance,
         "stamina": log.stamina, "level": log.level, "xp": log.total_xp_earned}
        for log in logs
    ]
    
    changes = {}
    if len(logs) >= 2:
        first_log, last_log = logs[0], logs[-1]
        changes = {
            "weight_change": round((last_log.weight_kg or 0) - (first_log.weight_kg or 0), 2),
            "strength_change": round(last_log.strength - first_log.strength, 2),
            "levels_gained": last_log.level - first_log.level,
            "xp_gained": last_log.total_xp_earned - first_log.total_xp_earned
        }
    
    return {"data": progress_data, "changes": changes, "total_logs": len(logs)}


def adapt_difficulty(db: Session, user: User) -> str:
    from backend.models.workout import Workout
    recent_workouts = db.query(Workout).filter(
        Workout.user_id == user.id, Workout.is_completed == True
    ).order_by(Workout.completed_at.desc()).limit(5).all()
    
    if not recent_workouts:
        return "Normal"
    
    easy_count = sum(1 for w in recent_workouts if w.user_feedback == "easy")
    hard_count = sum(1 for w in recent_workouts if w.user_feedback == "hard")
    
    if easy_count >= 3:
        return "Hard"
    elif hard_count >= 3:
        return "Easy"
    elif user.current_streak >= 7:
        return "Hard"
    else:
        return "Normal"


def check_achievements(db: Session, user: User) -> List[Dict]:
    from backend.models.progress import Achievement, UserAchievement
    
    achievements_to_check = [
        {"name": "First Blood", "type": "workouts", "value": 1, "desc": "Complete your first workout"},
        {"name": "Awakened", "type": "level", "value": 5, "desc": "Reach level 5"},
        {"name": "D-Rank Hunter", "type": "level", "value": 10, "desc": "Reach level 10"},
        {"name": "C-Rank Hunter", "type": "level", "value": 20, "desc": "Reach level 20"},
        {"name": "Consistent", "type": "streak", "value": 7, "desc": "7-day workout streak"},
        {"name": "Dedicated", "type": "streak", "value": 30, "desc": "30-day workout streak"},
        {"name": "Iron Will", "type": "workouts", "value": 50, "desc": "Complete 50 workouts"},
        {"name": "Century", "type": "workouts", "value": 100, "desc": "Complete 100 workouts"},
    ]
    
    new_achievements = []
    for ach in achievements_to_check:
        existing = db.query(Achievement).filter(Achievement.name == ach["name"]).first()
        if not existing:
            new_ach = Achievement(name=ach["name"], description=ach["desc"], requirement_type=ach["type"], requirement_value=ach["value"], xp_bonus=ach["value"] * 10)
            db.add(new_ach)
            db.commit()
            existing = new_ach
        
        user_has = db.query(UserAchievement).filter(UserAchievement.user_id == user.id, UserAchievement.achievement_id == existing.id).first()
        if user_has:
            continue
        
        qualified = False
        if ach["type"] == "workouts" and user.total_workouts >= ach["value"]:
            qualified = True
        elif ach["type"] == "level" and user.level >= ach["value"]:
            qualified = True
        elif ach["type"] == "streak" and user.current_streak >= ach["value"]:
            qualified = True
        
        if qualified:
            user_ach = UserAchievement(user_id=user.id, achievement_id=existing.id)
            db.add(user_ach)
            add_xp(db, user, existing.xp_bonus)
            new_achievements.append({"name": ach["name"], "description": ach["desc"], "xp_bonus": existing.xp_bonus})
    
    db.commit()
    return new_achievements
