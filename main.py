from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from datetime import datetime
import os
from dotenv import load_dotenv

from database import engine, get_db, Base, run_lightweight_migrations
import models
from models import User, UserProfile, Memory, WorkoutHistory
from schemas import UserRegister, UserLogin, ProfileCreate, ChatRequest, MemoryItem
from auth import create_access_token, verify_password, hash_password, get_current_user
from agent import FitBuddyAgent
from tools import ToolManager

# ==================== ADDITIVE: Progress/Goals/Water/Sleep/Achievements ====================
# Importing progress_models registers the new tables on the SAME Base used
# above, so Base.metadata.create_all(bind=engine) below also creates them.
# No existing table or model is modified by this import.
import progress_models  # noqa: F401  (import side-effect: registers new tables)
from progress_routes import router as progress_router

load_dotenv()

# Create all tables on startup
Base.metadata.create_all(bind=engine)
# Add any new columns to tables that already existed on disk (additive,
# non-destructive — see run_lightweight_migrations() for details).
run_lightweight_migrations()
print("TABLES:", Base.metadata.tables.keys())


app = FastAPI(title="FitBuddy AI Agent", version="1.0.0")

# ==================== CORS ====================
ALLOWED_ORIGINS = os.getenv(
    "ALLOWED_ORIGINS",
    "http://localhost:8000,http://127.0.0.1:8000,http://localhost:5500,http://127.0.0.1:5500,http://localhost:3000"
).split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

agent = FitBuddyAgent()
tools = ToolManager()

# ==================== ADDITIVE: register new progress/goals/water/sleep/achievements routes ====================
# All endpoints in progress_router are prefixed with /api and require the
# same get_current_user JWT dependency as the rest of the app. This does
# not alter or override any existing route defined below.
app.include_router(progress_router)

# ==================== HEALTH CHECK ====================
@app.get("/api/health")
async def health_check():
    return {
        "status": "ok",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "FitBuddy AI Agent",
        "database": "connected"
    }

# ==================== AUTHENTICATION ====================
@app.post("/api/register")
async def register(user: UserRegister, db: Session = Depends(get_db)):
    """Register a new user"""
    # Check duplicate email
    existing_user = db.query(User).filter(User.email == user.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered. Please use a different email or login."
        )

    if user.password != user.confirm_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Passwords do not match."
        )

    if len(user.password) < 8:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must be at least 8 characters long."
        )

    hashed_password = hash_password(user.password)
    db_user = User(
        full_name=user.full_name,
        email=user.email,
        password_hash=hashed_password,
        created_at=datetime.utcnow()
    )

    try:
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error during registration: {str(e)}"
        )

    return {
        "message": "User registered successfully",
        "user_id": db_user.id,
        "email": db_user.email
    }

@app.post("/api/login")
async def login(user: UserLogin, db: Session = Depends(get_db)):
    """Login user and return JWT token"""
    db_user = db.query(User).filter(User.email == user.email).first()
    if not db_user or not verify_password(user.password, db_user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password. Please check your credentials."
        )

    access_token = create_access_token(data={"sub": str(db_user.id)})

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": db_user.id,
        "email": db_user.email,
        "full_name": db_user.full_name
    }

@app.post("/api/logout")
async def logout(current_user: User = Depends(get_current_user)):
    return {"message": "Logged out successfully"}

# ==================== PROFILE ====================
@app.get("/api/profile")
async def get_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    return {
        "user_id": current_user.id,
        "full_name": current_user.full_name,
        "email": current_user.email,
        "profile": {
            "age": profile.age if profile else None,
            "gender": profile.gender if profile else None,
            "weight": profile.weight if profile else None,
            "height": profile.height if profile else None,
            "fitness_level": profile.fitness_level if profile else None,
            "goal": profile.goal if profile else None,
            "injuries": profile.injuries if profile else None,
            "dietary_preference": profile.dietary_preference if profile else None,
            "activity_level": profile.activity_level if profile else None,
            "health_conditions": profile.health_conditions if profile else None,
        } if profile else {}
    }

@app.put("/api/profile")
async def update_profile(
    profile_data: ProfileCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()

    if not profile:
        profile = UserProfile(user_id=current_user.id)
        db.add(profile)

    profile.age = profile_data.age
    profile.gender = profile_data.gender
    profile.weight = profile_data.weight
    profile.height = profile_data.height
    profile.fitness_level = profile_data.fitness_level
    profile.goal = profile_data.goal
    profile.injuries = profile_data.injuries
    profile.dietary_preference = profile_data.dietary_preference
    profile.activity_level = profile_data.activity_level
    profile.health_conditions = profile_data.health_conditions

    try:
        db.commit()
        db.refresh(profile)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to update profile: {str(e)}")

    return {"message": "Profile updated successfully"}

# ==================== MEMORY ====================
@app.get("/api/memory")
async def get_memory(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    memories = db.query(Memory).filter(Memory.user_id == current_user.id).all()
    return {"memory": {mem.key: mem.value for mem in memories}}

@app.post("/api/memory")
async def save_memory(
    memory_item: MemoryItem,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    existing = db.query(Memory).filter(
        Memory.user_id == current_user.id,
        Memory.key == memory_item.key
    ).first()

    if existing:
        existing.value = memory_item.value
    else:
        db.add(Memory(user_id=current_user.id, key=memory_item.key, value=memory_item.value))

    db.commit()
    return {"message": f"Memory saved: {memory_item.key}", "key": memory_item.key, "value": memory_item.value}

@app.delete("/api/memory")
async def clear_all_memory(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete ALL memory records for the logged-in user."""
    deleted = db.query(Memory).filter(Memory.user_id == current_user.id).delete()
    db.commit()
    return {"message": "Memory cleared successfully.", "deleted_count": deleted}

# ==================== CHAT ====================
@app.post("/api/chat")
async def chat(
    request: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Build user context from DB
    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    memories = db.query(Memory).filter(Memory.user_id == current_user.id).all()

    user_context = {
        "user_id": current_user.id,
        "name": current_user.full_name,
        "profile": {
            "age": profile.age if profile else None,
            "gender": profile.gender if profile else None,
            "weight": profile.weight if profile else None,
            "height": profile.height if profile else None,
            "fitness_level": profile.fitness_level if profile else None,
            "goal": profile.goal if profile else None,
            "injuries": profile.injuries if profile else None,
            "dietary_preference": profile.dietary_preference if profile else None,
            "activity_level": profile.activity_level if profile else None,
            "health_conditions": profile.health_conditions if profile else None,
        } if profile else {},
        "memory": {mem.key: mem.value for mem in memories}
    }

    user_message = request.message.lower()

    # ==================== GREETING HANDLING ====================
    greeting_words = [
        "hi", "hello", "hey", "good morning", "good evening",
        "good afternoon", "howdy", "greetings", "what's up", "sup"
    ]

    if any(word in user_message for word in greeting_words):
        user_name = current_user.full_name.split()[0]
        return {
            "response": (
                f"Hello {user_name}! 👋 I'm FitBuddy, your personal AI fitness coach. "
                f"How can I help you today? You can ask me about workouts, nutrition, "
                f"exercise plans, calorie tracking, or anything fitness related! 💪"
            )
        }

    # ==================== DOMAIN RESTRICTION ====================
    # Memory commands are always allowed
    if not (user_message.startswith("remember") or "remember that" in user_message):
        fitness_words = [
            # Exercise
            "fitness", "workout", "exercise", "gym", "weight",
            "muscle", "protein", "calorie", "calories", "nutrition",
            "diet", "cardio", "strength", "bodybuilding", "fat",
            "bmi", "health", "training", "running", "walking",
            "yoga", "pushup", "push-up", "squat", "deadlift",
            "bench press", "weight loss", "weight gain",
            "meal plan", "hydration", "lose weight", "gain weight",
            "abs", "chest", "back workout", "leg workout",
            "shoulder workout", "arm workout",
            # Nutrition (critical fix — these were causing rejections)
            "food", "eat", "ate", "eating", "meal", "drink",
            "rice", "chapati", "roti", "bread", "chicken", "egg",
            "banana", "fruit", "vegetable", "salad", "dal", "milk",
            "yogurt", "paneer", "oats", "nuts", "seeds", "sugar",
            "supplement", "whey", "creatine", "vitamin", "mineral",
            "water intake", "glasses of water", "protein intake",
            "carb", "carbs", "macro", "caloric", "caloric intake",
            # General health
            "sleep", "rest", "recovery", "gain", "lose", "build",
            "energy", "healthy", "recommend", "suggest",
            "body", "plan", "my body", "for me", "what should",
            "how much", "how many", "per day", "daily", "weekly",
            "is it good", "is it bad", "should i", "can i",
            "knee", "pain", "injury", "diabetes", "thyroid", "bp",
            "blood pressure", "heart", "pregnancy", "allergy",
        ]

        if not any(word in user_message for word in fitness_words):
            return {
                "response": (
                    "Sorry, I am FitBuddy, a fitness-focused AI assistant. "
                    "I can only answer questions related to fitness, workouts, "
                    "nutrition, calories, diet, weight loss, weight gain, "
                    "muscle building, and healthy lifestyle topics."
                )
            }

    # ==================== AI RESPONSE ====================
    response = await agent.process_request(
        user_query=request.message,
        user_context=user_context,
        tools=tools
    )

    # ── Auto-save memory if the agent detected a memory command ──────────────
    memory_saved = response.get("memory_saved")
    if memory_saved:
        key = memory_saved.get("key", "note")
        value = memory_saved.get("value", "")
        health_condition = memory_saved.get("health_condition")

        # Save to memory table
        existing = db.query(models.Memory).filter(
            models.Memory.user_id == current_user.id,
            models.Memory.key == key
        ).first()
        if existing:
            existing.value = value
        else:
            db.add(models.Memory(user_id=current_user.id, key=key, value=value))

        # If it's a health condition, also append to injuries/health_conditions in profile
        if health_condition:
            profile = db.query(models.UserProfile).filter(
                models.UserProfile.user_id == current_user.id
            ).first()
            if profile:
                existing_injuries = profile.injuries or ""
                # Avoid duplicates
                if health_condition not in existing_injuries:
                    profile.injuries = (existing_injuries + ", " + health_condition).strip(", ")
            else:
                new_profile = models.UserProfile(
                    user_id=current_user.id, injuries=health_condition
                )
                db.add(new_profile)

        db.commit()

    history = WorkoutHistory(
        user_id=current_user.id,
        query=request.message,
        response=response.get("response", ""),
        created_at=datetime.utcnow()
    )

    db.add(history)
    db.commit()

    return response

# ==================== NUTRITION ====================
@app.post("/api/nutrition")
async def get_nutrition(
    foods: list[str],
    current_user: User = Depends(get_current_user)
):
    nutrition_data = await tools.get_nutrition_info(foods)
    return {
        "foods": foods,
        "nutrition": nutrition_data,
        "summary": {
            "total_calories": sum([item.get("calories", 0) for item in nutrition_data]),
            "total_protein": sum([item.get("protein", 0) for item in nutrition_data]),
            "total_carbs": sum([item.get("carbs", 0) for item in nutrition_data]),
            "total_fat": sum([item.get("fat", 0) for item in nutrition_data]),
        }
    }

# ==================== IMAGE GENERATION ====================
@app.post("/api/generate-image")
async def generate_image(
    request: ChatRequest,
    current_user: User = Depends(get_current_user)
):
    image_url = await tools.generate_fitness_image(request.message)
    return {"prompt": request.message, "image_url": image_url}

# ==================== HISTORY ====================
@app.get("/api/history")
async def get_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    limit: int = 10
):
    history = db.query(WorkoutHistory).filter(
        WorkoutHistory.user_id == current_user.id
    ).order_by(WorkoutHistory.created_at.desc()).limit(limit).all()

    return {
        "history": [
            {
                "id": h.id,
                "query": h.query,
                "response": h.response,
                "created_at": h.created_at.isoformat()
            }
            for h in history
        ]
    }

# ==================== SERVE STATIC FILES (LAST) ====================
app.mount("/", StaticFiles(directory=".", html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    debug = os.getenv("DEBUG", "False").lower() == "true"
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=debug)
