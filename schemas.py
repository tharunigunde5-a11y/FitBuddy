from pydantic import BaseModel, EmailStr
from typing import Optional, Dict, Any
from datetime import datetime

# ==================== AUTH SCHEMAS ====================
class UserRegister(BaseModel):
    """User registration schema"""
    full_name: str
    email: EmailStr
    password: str
    confirm_password: str

class UserLogin(BaseModel):
    """User login schema"""
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    """User response schema"""
    id: int
    full_name: str
    email: str
    created_at: datetime

    class Config:
        from_attributes = True

# ==================== PROFILE SCHEMAS ====================
class ProfileCreate(BaseModel):
    """Profile creation/update schema"""
    age: Optional[int] = None
    gender: Optional[str] = None
    weight: Optional[float] = None
    height: Optional[float] = None
    fitness_level: Optional[str] = None
    goal: Optional[str] = None
    injuries: Optional[str] = None
    dietary_preference: Optional[str] = None
    activity_level: Optional[str] = None
    health_conditions: Optional[str] = None

class ProfileResponse(BaseModel):
    """Profile response schema"""
    age: Optional[int]
    gender: Optional[str]
    weight: Optional[float]
    height: Optional[float]
    fitness_level: Optional[str]
    goal: Optional[str]
    injuries: Optional[str]
    dietary_preference: Optional[str]
    activity_level: Optional[str]
    health_conditions: Optional[str]

    class Config:
        from_attributes = True

# ==================== MEMORY SCHEMAS ====================
class MemoryItem(BaseModel):
    """Memory item schema"""
    key: str
    value: str

class MemoryResponse(BaseModel):
    """Memory response schema"""
    memory: Dict[str, str]

# ==================== CHAT SCHEMAS ====================
class ChatRequest(BaseModel):
    """Chat request schema"""
    message: str

class ChatResponse(BaseModel):
    """Chat response schema"""
    response: str
    planning_steps: list[str]
    status: str
    image_url: Optional[str] = None
    nutrition_data: Optional[Dict[str, Any]] = None
    memories_updated: Optional[list[str]] = None

class WorkoutHistoryResponse(BaseModel):
    """Workout history response schema"""
    id: int
    query: str
    response: str
    created_at: datetime

    class Config:
        from_attributes = True

# ==================== NUTRITION SCHEMAS ====================
class NutritionRequest(BaseModel):
    """Nutrition request schema"""
    foods: list[str]

class NutritionResponse(BaseModel):
    """Nutrition response schema"""
    foods: list[str]
    nutrition: list[Dict[str, Any]]
    summary: Dict[str, float]

# ==================== IMAGE GENERATION SCHEMAS ====================
class ImageRequest(BaseModel):
    """Image generation request schema"""
    prompt: str

class ImageResponse(BaseModel):
    """Image generation response schema"""
    prompt: str
    image_url: str
