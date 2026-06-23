"""
progress_logic.py
====================
ADDITIVE ONLY — pure helper functions for streak calculation, achievement
checking, and goal progress math. Kept separate from progress_routes.py
so the route file stays readable.
"""

from datetime import date, timedelta, datetime
from typing import List, Dict, Any
from sqlalchemy.orm import Session

from progress_models import WorkoutLog, Achievement, FitnessGoal


# ==================== BMI ====================
def calculate_bmi(weight_kg: float, height_cm: float) -> float:
    if not weight_kg or not height_cm:
        return None
    height_m = height_cm / 100
    return round(weight_kg / (height_m ** 2), 1)


def bmi_category(bmi: float) -> str:
    if bmi is None:
        return "unknown"
    if bmi < 18.5:
        return "Underweight"
    if bmi < 25:
        return "Normal"
    if bmi < 30:
        return "Overweight"
    return "Obese"


# ==================== STREAKS ====================
def compute_streaks(workout_dates: List[date]) -> Dict[str, int]:
    """
    Given a list of distinct dates a user worked out (any order), compute:
      - current_streak: consecutive days ending today or yesterday
      - longest_streak: longest consecutive run in history
      - missed_days: days missed in the last 30 days (relative to today)
    """
    if not workout_dates:
        return {"current_streak": 0, "longest_streak": 0, "missed_days": 0}

    unique_dates = sorted(set(workout_dates))
    today = datetime.utcnow().date()

    # Longest streak: walk sorted dates, count consecutive runs
    longest = 1
    run = 1
    for i in range(1, len(unique_dates)):
        if (unique_dates[i] - unique_dates[i - 1]).days == 1:
            run += 1
        else:
            run = 1
        longest = max(longest, run)

    # Current streak: walk backwards from today/yesterday
    date_set = set(unique_dates)
    current = 0
    cursor = today
    if today not in date_set:
        cursor = today - timedelta(days=1)
        if cursor not in date_set:
            current = 0
            cursor = None
    if cursor is not None:
        while cursor in date_set:
            current += 1
            cursor -= timedelta(days=1)

    # Missed days in the last 30 days
    window_start = today - timedelta(days=29)
    missed = 0
    d = window_start
    while d <= today:
        if d not in date_set:
            missed += 1
        d += timedelta(days=1)

    return {"current_streak": current, "longest_streak": longest, "missed_days": missed}


# ==================== ACHIEVEMENTS ====================
BADGE_DEFINITIONS = {
    "first_workout": {"name": "First Workout", "icon": "🏅", "description": "Logged your first workout"},
    "streak_7": {"name": "7-Day Streak", "icon": "🔥", "description": "Worked out 7 days in a row"},
    "workouts_30": {"name": "30 Workouts", "icon": "💪", "description": "Completed 30 total workouts"},
    "calories_10000": {"name": "10,000 Calories Burned", "icon": "⚡", "description": "Burned 10,000 calories total"},
    "goal_achieved": {"name": "Goal Achieved", "icon": "🏆", "description": "Completed a fitness goal"},
}


def check_and_unlock_achievements(db: Session, user_id: int) -> List[Dict[str, Any]]:
    """
    Evaluates achievement conditions for a user and unlocks any newly-earned
    badges (inserting into the achievements table). Returns the list of
    NEWLY unlocked badges this call (empty if none).
    """
    existing_keys = {
        a.badge_key for a in db.query(Achievement).filter(Achievement.user_id == user_id).all()
    }
    newly_unlocked = []

    total_workouts = db.query(WorkoutLog).filter(WorkoutLog.user_id == user_id).count()
    total_calories = sum(
        w.calories_burned or 0
        for w in db.query(WorkoutLog).filter(WorkoutLog.user_id == user_id).all()
    )
    workout_dates = [
        w.completed_date for w in db.query(WorkoutLog).filter(WorkoutLog.user_id == user_id).all()
    ]
    streaks = compute_streaks(workout_dates)
    completed_goals = db.query(FitnessGoal).filter(
        FitnessGoal.user_id == user_id, FitnessGoal.is_completed == True
    ).count()

    candidates = []
    if total_workouts >= 1:
        candidates.append("first_workout")
    if streaks["longest_streak"] >= 7:
        candidates.append("streak_7")
    if total_workouts >= 30:
        candidates.append("workouts_30")
    if total_calories >= 10000:
        candidates.append("calories_10000")
    if completed_goals >= 1:
        candidates.append("goal_achieved")

    for key in candidates:
        if key not in existing_keys:
            definition = BADGE_DEFINITIONS[key]
            badge = Achievement(
                user_id=user_id,
                badge_key=key,
                badge_name=definition["name"],
                badge_icon=definition["icon"],
                description=definition["description"],
            )
            db.add(badge)
            newly_unlocked.append({
                "badge_key": key,
                "badge_name": definition["name"],
                "badge_icon": definition["icon"],
                "description": definition["description"],
            })

    if newly_unlocked:
        db.commit()

    return newly_unlocked


# ==================== GOAL PROGRESS ====================
def compute_goal_progress(goal: FitnessGoal) -> Dict[str, float]:
    """
    Returns progress_percent and remaining for a goal, handling both
    'increase toward target' (e.g. workout_count, calorie_burn, weight_gain)
    and 'decrease toward target' (e.g. weight_loss) semantics.
    """
    start = goal.start_value if goal.start_value is not None else 0
    current = goal.current_value or 0
    target = goal.target_value or 0

    if goal.goal_type == "weight_loss":
        total_needed = max(start - target, 0.0001)
        progressed = max(start - current, 0)
        remaining = max(current - target, 0)
    elif goal.goal_type == "weight_gain":
        total_needed = max(target - start, 0.0001)
        progressed = max(current - start, 0)
        remaining = max(target - current, 0)
    else:  # workout_count, calorie_burn, or other "accumulate up to target" goals
        total_needed = max(target - start, 0.0001)
        progressed = max(current - start, 0)
        remaining = max(target - current, 0)

    percent = min(max((progressed / total_needed) * 100, 0), 100)
    return {"progress_percent": round(percent, 1), "remaining": round(remaining, 2)}


def estimate_completion_date(goal: FitnessGoal, history_rate_per_day: float) -> str:
    """Rough linear projection of completion date based on recent rate of progress."""
    if not history_rate_per_day or history_rate_per_day <= 0:
        return None
    progress = compute_goal_progress(goal)
    remaining = progress["remaining"]
    days_needed = remaining / history_rate_per_day
    completion = datetime.utcnow().date() + timedelta(days=round(days_needed))
    return completion.isoformat()
