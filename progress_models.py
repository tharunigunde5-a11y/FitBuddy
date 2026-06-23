"""
progress_models.py
====================
ADDITIVE ONLY — new database tables for the FitBuddy progress/analytics
feature set. This file does NOT modify models.py or any existing table.

It imports the same `Base` declarative base used in models.py, so
SQLAlchemy will register these new tables alongside the existing ones
when Base.metadata.create_all(bind=engine) runs in main.py. No existing
table (users, user_profiles, memory, workout_history) is touched.

New tables:
    - body_measurements : weight/BMI/chest/waist/hips/arms/body-fat history
    - workout_logs      : individual workout completions (for streaks)
    - water_logs        : daily water intake
    - sleep_logs        : sleep start/wake/duration
    - fitness_goals      : user-defined goals + progress
    - achievements      : unlocked badges
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Date, Boolean
from datetime import datetime

from models import Base  # reuse the SAME Base as the existing app


class BodyMeasurement(Base):
    """Historical body measurement records for a user."""
    __tablename__ = "body_measurements"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)

    weight = Column(Float, nullable=True)        # kg
    bmi = Column(Float, nullable=True)            # computed or provided
    # Legacy bodybuilder-style fields — retained so any historical records
    # are not lost, but no longer written to by the current UI.
    chest = Column(Float, nullable=True)          # cm
    waist = Column(Float, nullable=True)          # cm
    hips = Column(Float, nullable=True)            # cm
    arms = Column(Float, nullable=True)           # cm
    body_fat_percent = Column(Float, nullable=True)
    # Fitness & health coach check-in fields
    resting_heart_rate = Column(Float, nullable=True)  # bpm
    energy_level = Column(Float, nullable=True)         # self-reported 1-10

    recorded_at = Column(DateTime, default=datetime.utcnow, index=True)


class WorkoutLog(Base):
    """A single completed workout entry, used for streaks & totals."""
    __tablename__ = "workout_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)

    workout_name = Column(String, nullable=True)
    calories_burned = Column(Float, default=0)
    duration_minutes = Column(Integer, nullable=True)
    completed_date = Column(Date, default=lambda: datetime.utcnow().date(), index=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class WaterLog(Base):
    """Daily water intake log entries."""
    __tablename__ = "water_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)

    glasses = Column(Integer, default=0)
    liters = Column(Float, default=0.0)
    log_date = Column(Date, default=lambda: datetime.utcnow().date(), index=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class SleepLog(Base):
    """Sleep tracking entries."""
    __tablename__ = "sleep_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)

    sleep_start = Column(DateTime, nullable=True)
    wake_time = Column(DateTime, nullable=True)
    total_hours = Column(Float, nullable=True)
    log_date = Column(Date, default=lambda: datetime.utcnow().date(), index=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class FitnessGoal(Base):
    """User-defined fitness goals with progress tracking."""
    __tablename__ = "fitness_goals"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)

    goal_type = Column(String, nullable=False)     # weight_loss, weight_gain, workout_count, calorie_burn
    title = Column(String, nullable=True)
    target_value = Column(Float, nullable=False)    # e.g. 5 (kg), 30 (days), 10000 (calories)
    start_value = Column(Float, nullable=True)       # baseline e.g. starting weight
    current_value = Column(Float, default=0)
    unit = Column(String, nullable=True)              # kg, days, calories
    target_date = Column(Date, nullable=True)
    is_completed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)


class Achievement(Base):
    """Unlocked achievement badges for a user."""
    __tablename__ = "achievements"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)

    badge_key = Column(String, nullable=False)    # e.g. "first_workout"
    badge_name = Column(String, nullable=False)   # e.g. "First Workout"
    badge_icon = Column(String, nullable=True)     # emoji
    description = Column(String, nullable=True)
    unlocked_at = Column(DateTime, default=datetime.utcnow)
