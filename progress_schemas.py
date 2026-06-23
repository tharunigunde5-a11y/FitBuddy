"""
progress_schemas.py
====================
ADDITIVE ONLY — Pydantic request/response schemas for the new progress,
goals, water, sleep, and achievement endpoints. Does not modify schemas.py.
"""

from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, date


# ==================== BODY MEASUREMENTS ====================
class BodyMeasurementCreate(BaseModel):
    weight: Optional[float] = None
    bmi: Optional[float] = None
    # Legacy bodybuilder-style fields — kept Optional for backward
    # compatibility with any old stored records, but no longer collected by
    # the UI (replaced by the Health Profile / fitness check-in fields below).
    chest: Optional[float] = None
    waist: Optional[float] = None
    hips: Optional[float] = None
    arms: Optional[float] = None
    body_fat_percent: Optional[float] = None
    height: Optional[float] = None  # used only to auto-compute BMI if bmi not given
    # Fitness & health coach-relevant check-in fields
    resting_heart_rate: Optional[float] = None
    energy_level: Optional[float] = None  # self-reported 1-10


class BodyMeasurementResponse(BaseModel):
    id: int
    weight: Optional[float]
    bmi: Optional[float]
    chest: Optional[float]
    waist: Optional[float]
    hips: Optional[float]
    arms: Optional[float]
    body_fat_percent: Optional[float]
    resting_heart_rate: Optional[float] = None
    energy_level: Optional[float] = None
    recorded_at: datetime

    class Config:
        from_attributes = True


# ==================== WORKOUT LOGS ====================
class WorkoutLogCreate(BaseModel):
    workout_name: Optional[str] = "Workout"
    calories_burned: Optional[float] = 0
    duration_minutes: Optional[int] = None
    completed_date: Optional[date] = None


class WorkoutLogResponse(BaseModel):
    id: int
    workout_name: Optional[str]
    calories_burned: float
    duration_minutes: Optional[int]
    completed_date: date

    class Config:
        from_attributes = True


# ==================== WATER ====================
class WaterLogCreate(BaseModel):
    glasses: Optional[int] = 0
    liters: Optional[float] = None  # if omitted, computed from glasses (250ml each)
    log_date: Optional[date] = None


class WaterLogResponse(BaseModel):
    id: int
    glasses: int
    liters: float
    log_date: date

    class Config:
        from_attributes = True


# ==================== SLEEP ====================
class SleepLogCreate(BaseModel):
    sleep_start: Optional[datetime] = None
    wake_time: Optional[datetime] = None
    total_hours: Optional[float] = None  # if start/wake omitted, use this directly
    log_date: Optional[date] = None


class SleepLogResponse(BaseModel):
    id: int
    sleep_start: Optional[datetime]
    wake_time: Optional[datetime]
    total_hours: Optional[float]
    log_date: date

    class Config:
        from_attributes = True


# ==================== GOALS ====================
class GoalCreate(BaseModel):
    goal_type: str  # weight_loss, weight_gain, workout_count, calorie_burn
    title: Optional[str] = None
    target_value: float
    start_value: Optional[float] = None
    unit: Optional[str] = None
    target_date: Optional[date] = None


class GoalResponse(BaseModel):
    id: int
    goal_type: str
    title: Optional[str]
    target_value: float
    start_value: Optional[float]
    current_value: float
    unit: Optional[str]
    target_date: Optional[date]
    is_completed: bool
    progress_percent: float
    remaining: float
    expected_completion_date: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


# ==================== ACHIEVEMENTS ====================
class AchievementResponse(BaseModel):
    id: int
    badge_key: str
    badge_name: str
    badge_icon: Optional[str]
    description: Optional[str]
    unlocked_at: datetime

    class Config:
        from_attributes = True


# ==================== AI INSIGHTS ====================
class InsightResponse(BaseModel):
    insights: List[str]
    generated_at: datetime
