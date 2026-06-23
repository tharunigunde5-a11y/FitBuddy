from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class User(Base):
    """User model for authentication"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, index=True)
    email = Column(String, unique=True, index=True)
    password_hash = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    profile = relationship("UserProfile", back_populates="user", uselist=False)
    memories = relationship("Memory", back_populates="user")
    workout_history = relationship("WorkoutHistory", back_populates="user")


class UserProfile(Base):
    """User fitness profile"""
    __tablename__ = "user_profiles"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    age = Column(Integer, nullable=True)
    gender = Column(String, nullable=True)
    weight = Column(Float, nullable=True)  # in kg
    height = Column(Float, nullable=True)  # in cm
    fitness_level = Column(String, nullable=True)  # beginner, intermediate, advanced
    goal = Column(String, nullable=True)  # weight_loss, weight_gain, muscle_gain, general_fitness
    injuries = Column(String, nullable=True)  # comma-separated list
    dietary_preference = Column(String, nullable=True)  # vegetarian, vegan, non-veg, etc
    activity_level = Column(String, nullable=True)  # sedentary, lightly_active, active, very_active
    health_conditions = Column(Text, nullable=True)  # diabetes, bp, thyroid, etc (comma-separated)
    
    # Relationship
    user = relationship("User", back_populates="profile")


class Memory(Base):
    """User memory store for persistent context"""
    __tablename__ = "memory"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    key = Column(String, index=True)
    value = Column(Text)
    
    # Relationship
    user = relationship("User", back_populates="memories")


class WorkoutHistory(Base):
    """History of user interactions with the agent"""
    __tablename__ = "workout_history"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    query = Column(String)
    response = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationship
    user = relationship("User", back_populates="workout_history")
