"""
progress_routes.py
====================
ADDITIVE ONLY — all new API endpoints live in this APIRouter. main.py
includes this router with a single line:

    from progress_routes import router as progress_router
    app.include_router(progress_router)

No existing route in main.py is modified. All endpoints here are
prefixed with /api so they sit alongside the existing API surface,
and every endpoint requires the same JWT auth (get_current_user) as
the rest of the app, so the existing auth flow is untouched and reused.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, date, timedelta

from database import get_db
from models import User, UserProfile
from auth import get_current_user
from agent import FitBuddyAgent

from progress_models import (
    BodyMeasurement, WorkoutLog, WaterLog, SleepLog, FitnessGoal, Achievement,
)
from progress_schemas import (
    BodyMeasurementCreate, BodyMeasurementResponse,
    WorkoutLogCreate, WorkoutLogResponse,
    WaterLogCreate, WaterLogResponse,
    SleepLogCreate, SleepLogResponse,
    GoalCreate, GoalResponse,
    AchievementResponse,
    InsightResponse,
)
from progress_logic import (
    calculate_bmi, bmi_category, compute_streaks,
    check_and_unlock_achievements, compute_goal_progress, estimate_completion_date,
)

router = APIRouter(prefix="/api", tags=["progress"])
_agent = FitBuddyAgent()  # reuses the SAME Groq-backed agent class as the chatbot

DAILY_WATER_GOAL_GLASSES = 8
WEEKLY_WORKOUT_TARGET = 5  # used for "weekly completion rate"


def _expected_completion_for_goal(goal: FitnessGoal) -> str:
    """
    Estimate a completion date for a goal using its average rate of
    progress since creation. Returns None if there isn't enough history
    yet (brand new goal, or zero progress so far) rather than guessing.
    """
    progress = compute_goal_progress(goal)
    if goal.is_completed or progress["remaining"] <= 0:
        return None

    days_elapsed = max((datetime.utcnow() - goal.created_at).days, 1)
    start = goal.start_value if goal.start_value is not None else 0
    progressed = abs((goal.current_value or 0) - start)
    if progressed <= 0:
        return None  # no movement yet, can't extrapolate a rate

    rate_per_day = progressed / days_elapsed
    return estimate_completion_date(goal, rate_per_day)


# ==================== BODY MEASUREMENTS ====================
@router.post("/measurements", response_model=BodyMeasurementResponse)
async def add_measurement(
    data: BodyMeasurementCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    bmi = data.bmi
    if bmi is None and data.weight and data.height:
        bmi = calculate_bmi(data.weight, data.height)

    record = BodyMeasurement(
        user_id=current_user.id,
        weight=data.weight,
        bmi=bmi,
        chest=data.chest,
        waist=data.waist,
        hips=data.hips,
        arms=data.arms,
        body_fat_percent=data.body_fat_percent,
        resting_heart_rate=data.resting_heart_rate,
        energy_level=data.energy_level,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.get("/measurements", response_model=list[BodyMeasurementResponse])
async def list_measurements(
    limit: int = 60,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    records = (
        db.query(BodyMeasurement)
        .filter(BodyMeasurement.user_id == current_user.id)
        .order_by(BodyMeasurement.recorded_at.asc())
        .limit(limit)
        .all()
    )
    return records


@router.get("/measurements/latest")
async def latest_measurement(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    record = (
        db.query(BodyMeasurement)
        .filter(BodyMeasurement.user_id == current_user.id)
        .order_by(BodyMeasurement.recorded_at.desc())
        .first()
    )
    if not record:
        return {"measurement": None}
    return {
        "measurement": {
            "weight": record.weight,
            "bmi": record.bmi,
            "bmi_category": bmi_category(record.bmi),
            "chest": record.chest,
            "waist": record.waist,
            "hips": record.hips,
            "arms": record.arms,
            "body_fat_percent": record.body_fat_percent,
            "resting_heart_rate": record.resting_heart_rate,
            "energy_level": record.energy_level,
            "recorded_at": record.recorded_at.isoformat(),
        }
    }


# ==================== WORKOUT LOGS / STREAKS ====================
@router.post("/workouts/log", response_model=WorkoutLogResponse)
async def log_workout(
    data: WorkoutLogCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    record = WorkoutLog(
        user_id=current_user.id,
        workout_name=data.workout_name,
        calories_burned=data.calories_burned or 0,
        duration_minutes=data.duration_minutes,
        completed_date=data.completed_date or datetime.utcnow().date(),
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    # Auto-progress any active calorie-burn / workout-count goals
    goals = db.query(FitnessGoal).filter(
        FitnessGoal.user_id == current_user.id,
        FitnessGoal.is_completed == False,
        FitnessGoal.goal_type.in_(["workout_count", "calorie_burn"]),
    ).all()
    for goal in goals:
        if goal.goal_type == "workout_count":
            goal.current_value = (goal.current_value or 0) + 1
        elif goal.goal_type == "calorie_burn":
            goal.current_value = (goal.current_value or 0) + (data.calories_burned or 0)
        if goal.current_value >= goal.target_value:
            goal.is_completed = True
            goal.completed_at = datetime.utcnow()
    db.commit()

    check_and_unlock_achievements(db, current_user.id)

    return record


@router.get("/workouts/streak")
async def workout_streak(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    logs = db.query(WorkoutLog).filter(WorkoutLog.user_id == current_user.id).all()
    dates = [l.completed_date for l in logs]
    streaks = compute_streaks(dates)
    total_workouts = len(logs)

    today = datetime.utcnow().date()
    week_start = today - timedelta(days=6)
    week_count = len([d for d in dates if d >= week_start])
    weekly_completion_rate = round(min(week_count / WEEKLY_WORKOUT_TARGET, 1.0) * 100, 1)

    return {
        **streaks,
        "total_workouts": total_workouts,
        "weekly_completion_rate": weekly_completion_rate,
        "weekly_target": WEEKLY_WORKOUT_TARGET,
        "this_week_count": week_count,
    }


@router.get("/workouts/history")
async def workout_history(
    days: int = 30,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    since = datetime.utcnow().date() - timedelta(days=days)
    logs = (
        db.query(WorkoutLog)
        .filter(WorkoutLog.user_id == current_user.id, WorkoutLog.completed_date >= since)
        .order_by(WorkoutLog.completed_date.asc())
        .all()
    )
    return {
        "history": [
            {
                "id": l.id,
                "workout_name": l.workout_name,
                "calories_burned": l.calories_burned,
                "duration_minutes": l.duration_minutes,
                "completed_date": l.completed_date.isoformat(),
            }
            for l in logs
        ]
    }


# ==================== WATER INTAKE ====================
@router.post("/water/log", response_model=WaterLogResponse)
async def log_water(
    data: WaterLogCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    log_date = data.log_date or datetime.utcnow().date()
    glasses = data.glasses or 0
    liters = data.liters if data.liters is not None else round(glasses * 0.25, 2)

    # Upsert: one row per user per day, glasses/liters accumulate
    existing = db.query(WaterLog).filter(
        WaterLog.user_id == current_user.id, WaterLog.log_date == log_date
    ).first()

    if existing:
        existing.glasses = (existing.glasses or 0) + glasses
        existing.liters = round((existing.liters or 0) + liters, 2)
        db.commit()
        db.refresh(existing)
        return existing

    record = WaterLog(user_id=current_user.id, glasses=glasses, liters=liters, log_date=log_date)
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.get("/water/today")
async def water_today(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    today = datetime.utcnow().date()
    record = db.query(WaterLog).filter(
        WaterLog.user_id == current_user.id, WaterLog.log_date == today
    ).first()
    glasses = record.glasses if record else 0
    liters = record.liters if record else 0.0
    return {
        "glasses": glasses,
        "liters": liters,
        "daily_goal_glasses": DAILY_WATER_GOAL_GLASSES,
        "progress_percent": round(min(glasses / DAILY_WATER_GOAL_GLASSES, 1.0) * 100, 1),
    }


@router.get("/water/weekly")
async def water_weekly(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    today = datetime.utcnow().date()
    week_start = today - timedelta(days=6)
    records = db.query(WaterLog).filter(
        WaterLog.user_id == current_user.id, WaterLog.log_date >= week_start
    ).order_by(WaterLog.log_date.asc()).all()
    by_date = {r.log_date.isoformat(): r.glasses for r in records}
    days = [(week_start + timedelta(days=i)).isoformat() for i in range(7)]
    return {"labels": days, "glasses": [by_date.get(d, 0) for d in days]}


# ==================== SLEEP ====================
@router.post("/sleep/log", response_model=SleepLogResponse)
async def log_sleep(
    data: SleepLogCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    total_hours = data.total_hours
    if total_hours is None and data.sleep_start and data.wake_time:
        delta = data.wake_time - data.sleep_start
        total_hours = round(delta.total_seconds() / 3600, 2)

    record = SleepLog(
        user_id=current_user.id,
        sleep_start=data.sleep_start,
        wake_time=data.wake_time,
        total_hours=total_hours,
        log_date=data.log_date or datetime.utcnow().date(),
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.get("/sleep/weekly")
async def sleep_weekly(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    today = datetime.utcnow().date()
    week_start = today - timedelta(days=6)
    records = db.query(SleepLog).filter(
        SleepLog.user_id == current_user.id, SleepLog.log_date >= week_start
    ).order_by(SleepLog.log_date.asc()).all()

    by_date = {r.log_date.isoformat(): r.total_hours for r in records}
    days = [(week_start + timedelta(days=i)).isoformat() for i in range(7)]
    hours = [by_date.get(d) for d in days]
    valid_hours = [h for h in hours if h is not None]
    average = round(sum(valid_hours) / len(valid_hours), 2) if valid_hours else 0

    return {"labels": days, "hours": [h if h is not None else 0 for h in hours], "average_hours": average}


# ==================== GOALS ====================
@router.post("/goals", response_model=GoalResponse)
async def create_goal(
    data: GoalCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    start_value = data.start_value
    if start_value is None and data.goal_type in ("weight_loss", "weight_gain"):
        latest = (
            db.query(BodyMeasurement)
            .filter(BodyMeasurement.user_id == current_user.id)
            .order_by(BodyMeasurement.recorded_at.desc())
            .first()
        )
        start_value = latest.weight if latest else 0

    goal = FitnessGoal(
        user_id=current_user.id,
        goal_type=data.goal_type,
        title=data.title or data.goal_type.replace("_", " ").title(),
        target_value=data.target_value,
        start_value=start_value or 0,
        current_value=start_value or 0,
        unit=data.unit,
        target_date=data.target_date,
    )
    db.add(goal)
    db.commit()
    db.refresh(goal)

    progress = compute_goal_progress(goal)
    expected_completion = _expected_completion_for_goal(goal)
    return GoalResponse(
        id=goal.id, goal_type=goal.goal_type, title=goal.title,
        target_value=goal.target_value, start_value=goal.start_value,
        current_value=goal.current_value, unit=goal.unit, target_date=goal.target_date,
        is_completed=goal.is_completed, created_at=goal.created_at,
        expected_completion_date=expected_completion, **progress,
    )


@router.get("/goals", response_model=list[GoalResponse])
async def list_goals(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    goals = db.query(FitnessGoal).filter(FitnessGoal.user_id == current_user.id).order_by(
        FitnessGoal.created_at.desc()
    ).all()

    results = []
    for g in goals:
        progress = compute_goal_progress(g)
        expected_completion = _expected_completion_for_goal(g)
        results.append(GoalResponse(
            id=g.id, goal_type=g.goal_type, title=g.title,
            target_value=g.target_value, start_value=g.start_value,
            current_value=g.current_value, unit=g.unit, target_date=g.target_date,
            is_completed=g.is_completed, created_at=g.created_at,
            expected_completion_date=expected_completion, **progress,
        ))
    return results


@router.put("/goals/{goal_id}/progress")
async def update_goal_progress(
    goal_id: int,
    current_value: float,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    goal = db.query(FitnessGoal).filter(
        FitnessGoal.id == goal_id, FitnessGoal.user_id == current_user.id
    ).first()
    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found")

    goal.current_value = current_value
    progress = compute_goal_progress(goal)
    if progress["progress_percent"] >= 100 and not goal.is_completed:
        goal.is_completed = True
        goal.completed_at = datetime.utcnow()

    db.commit()
    check_and_unlock_achievements(db, current_user.id)

    return {"message": "Goal progress updated", **progress, "is_completed": goal.is_completed}


@router.delete("/goals/{goal_id}")
async def delete_goal(
    goal_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    goal = db.query(FitnessGoal).filter(
        FitnessGoal.id == goal_id, FitnessGoal.user_id == current_user.id
    ).first()
    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found")
    db.delete(goal)
    db.commit()
    return {"message": "Goal deleted"}


# ==================== ACHIEVEMENTS ====================
@router.get("/achievements", response_model=list[AchievementResponse])
async def list_achievements(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    check_and_unlock_achievements(db, current_user.id)
    badges = db.query(Achievement).filter(Achievement.user_id == current_user.id).order_by(
        Achievement.unlocked_at.desc()
    ).all()
    return badges


@router.get("/achievements/available")
async def available_achievements(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    from progress_logic import BADGE_DEFINITIONS
    unlocked_keys = {
        a.badge_key for a in db.query(Achievement).filter(Achievement.user_id == current_user.id).all()
    }
    return {
        "badges": [
            {
                "badge_key": key,
                "badge_name": defn["name"],
                "badge_icon": defn["icon"],
                "description": defn["description"],
                "unlocked": key in unlocked_keys,
            }
            for key, defn in BADGE_DEFINITIONS.items()
        ]
    }


# ==================== DASHBOARD / ANALYTICS SUMMARY ====================
@router.get("/dashboard/summary")
async def dashboard_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Single aggregated payload powering the main progress dashboard charts."""
    measurements = (
        db.query(BodyMeasurement)
        .filter(BodyMeasurement.user_id == current_user.id)
        .order_by(BodyMeasurement.recorded_at.asc())
        .all()
    )
    weight_series = [
        {"date": m.recorded_at.date().isoformat(), "value": m.weight}
        for m in measurements if m.weight is not None
    ]
    bmi_series = [
        {"date": m.recorded_at.date().isoformat(), "value": m.bmi}
        for m in measurements if m.bmi is not None
    ]

    today = datetime.utcnow().date()
    month_start = today - timedelta(days=29)

    workouts = db.query(WorkoutLog).filter(
        WorkoutLog.user_id == current_user.id, WorkoutLog.completed_date >= month_start
    ).all()
    calories_burned_by_day = {}
    for w in workouts:
        key = w.completed_date.isoformat()
        calories_burned_by_day[key] = calories_burned_by_day.get(key, 0) + (w.calories_burned or 0)

    streaks = compute_streaks([w.completed_date for w in workouts])

    week_start = today - timedelta(days=6)
    week_count = len([w for w in workouts if w.completed_date >= week_start])
    weekly_completion_rate = round(min(week_count / WEEKLY_WORKOUT_TARGET, 1.0) * 100, 1)

    water_today_record = db.query(WaterLog).filter(
        WaterLog.user_id == current_user.id, WaterLog.log_date == today
    ).first()

    return {
        "weight_series": weight_series,
        "bmi_series": bmi_series,
        "calories_burned_last_30_days": calories_burned_by_day,
        "weekly_workout_completion_rate": weekly_completion_rate,
        "current_streak": streaks["current_streak"],
        "longest_streak": streaks["longest_streak"],
        "total_workouts_month": len(workouts),
        "water_glasses_today": water_today_record.glasses if water_today_record else 0,
        "water_goal_glasses": DAILY_WATER_GOAL_GLASSES,
    }


@router.get("/analytics/trends")
async def analytics_trends(
    days: int = 30,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Cross-metric trend data for the Analytics page: calories, workouts, weight, sleep, water."""
    since = datetime.utcnow().date() - timedelta(days=days - 1)

    measurements = db.query(BodyMeasurement).filter(
        BodyMeasurement.user_id == current_user.id,
        BodyMeasurement.recorded_at >= since,
    ).order_by(BodyMeasurement.recorded_at.asc()).all()

    workouts = db.query(WorkoutLog).filter(
        WorkoutLog.user_id == current_user.id, WorkoutLog.completed_date >= since
    ).order_by(WorkoutLog.completed_date.asc()).all()

    sleep_logs = db.query(SleepLog).filter(
        SleepLog.user_id == current_user.id, SleepLog.log_date >= since
    ).order_by(SleepLog.log_date.asc()).all()

    water_logs = db.query(WaterLog).filter(
        WaterLog.user_id == current_user.id, WaterLog.log_date >= since
    ).order_by(WaterLog.log_date.asc()).all()

    labels = [(since + timedelta(days=i)).isoformat() for i in range(days)]

    weight_by_day = {m.recorded_at.date().isoformat(): m.weight for m in measurements if m.weight}
    calories_by_day = {}
    workout_count_by_day = {}
    for w in workouts:
        key = w.completed_date.isoformat()
        calories_by_day[key] = calories_by_day.get(key, 0) + (w.calories_burned or 0)
        workout_count_by_day[key] = workout_count_by_day.get(key, 0) + 1
    sleep_by_day = {s.log_date.isoformat(): s.total_hours for s in sleep_logs if s.total_hours}
    water_by_day = {w.log_date.isoformat(): w.glasses for w in water_logs}

    return {
        "labels": labels,
        "weight": [weight_by_day.get(d) for d in labels],
        "calories_burned": [calories_by_day.get(d, 0) for d in labels],
        "workouts": [workout_count_by_day.get(d, 0) for d in labels],
        "sleep_hours": [sleep_by_day.get(d) for d in labels],
        "water_glasses": [water_by_day.get(d, 0) for d in labels],
    }


# ==================== AI FITNESS INSIGHTS ====================
@router.get("/insights", response_model=InsightResponse)
async def get_ai_insights(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Generates short, personalized insights using the SAME Groq-backed
    FitBuddyAgent / API key already configured for the chatbot. Falls back
    to rule-based insights if the API key is unavailable, mirroring the
    existing agent's own fallback behavior.
    """
    today = datetime.utcnow().date()
    month_start = today - timedelta(days=29)
    week_start = today - timedelta(days=6)

    measurements = db.query(BodyMeasurement).filter(
        BodyMeasurement.user_id == current_user.id
    ).order_by(BodyMeasurement.recorded_at.asc()).all()

    workouts = db.query(WorkoutLog).filter(
        WorkoutLog.user_id == current_user.id, WorkoutLog.completed_date >= month_start
    ).all()
    streaks = compute_streaks([w.completed_date for w in workouts])
    week_workouts = len([w for w in workouts if w.completed_date >= week_start])

    weight_trend = "no data yet"
    if len(measurements) >= 2:
        first_w, last_w = measurements[0].weight, measurements[-1].weight
        if first_w and last_w:
            delta = round(last_w - first_w, 1)
            direction = "lost" if delta < 0 else ("gained" if delta > 0 else "maintained")
            weight_trend = f"{direction} {abs(delta)}kg" if delta != 0 else "maintained weight"

    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    goal = profile.goal if profile else "general_fitness"

    summary_context = {
        "name": current_user.full_name,
        "weight_trend": weight_trend,
        "current_streak": streaks["current_streak"],
        "longest_streak": streaks["longest_streak"],
        "workouts_this_week": week_workouts,
        "total_workouts_month": len(workouts),
        "goal": goal,
    }

    insights = await _agent.generate_progress_insights(summary_context)

    return InsightResponse(insights=insights, generated_at=datetime.utcnow())
