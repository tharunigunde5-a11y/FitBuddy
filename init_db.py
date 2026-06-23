from models import Base, User, UserProfile, Memory, WorkoutHistory
from database import engine

Base.metadata.create_all(bind=engine)
print("Tables created:", list(Base.metadata.tables.keys()))
