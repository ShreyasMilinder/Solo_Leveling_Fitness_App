"""Services package initialization"""
from backend.services.workout_service import (
    generate_weekly_workout_plan, generate_single_workout, get_todays_workout, complete_workout, calculate_xp_reward
)
from backend.services.diet_service import (
    calculate_bmr, calculate_tdee, calculate_target_calories, calculate_macros,
    generate_daily_meal_plan, save_diet_plan, get_hydration_recommendation
)
from backend.services.leveling_service import (
    add_xp, calculate_xp_for_level, get_rank_title, get_rank_color, get_level_progress,
    get_stat_overview, calculate_power_level, create_progress_log, get_weekly_progress,
    adapt_difficulty, check_achievements, update_stats_from_workout
)

__all__ = [
    "generate_weekly_workout_plan", "generate_single_workout", "get_todays_workout", "complete_workout",
    "calculate_xp_reward", "calculate_bmr", "calculate_tdee", "calculate_target_calories", "calculate_macros",
    "generate_daily_meal_plan", "save_diet_plan", "get_hydration_recommendation", "add_xp",
    "calculate_xp_for_level", "get_rank_title", "get_rank_color", "get_level_progress", "get_stat_overview",
    "calculate_power_level", "create_progress_log", "get_weekly_progress", "adapt_difficulty",
    "check_achievements", "update_stats_from_workout"
]
