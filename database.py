from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import os

# Database URL
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./fitbuddy.db")

# Create engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

from models import Base

def get_db():
    """Dependency to get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def run_lightweight_migrations():
    """
    Base.metadata.create_all() only creates tables that don't exist yet — it
    will NOT add new columns to a table that's already on disk (e.g. an
    existing fitbuddy.db from before this update). For SQLite specifically,
    check each table for any model columns missing on disk and ALTER TABLE
    ADD COLUMN them in. This is additive/non-destructive: existing rows and
    data are never touched, only new nullable columns are appended.
    """
    if "sqlite" not in DATABASE_URL:
        return  # Other DBs should use a real migration tool (Alembic, etc.)

    from sqlalchemy import inspect, text

    inspector = inspect(engine)
    existing_tables = set(inspector.get_table_names())

    with engine.connect() as conn:
        for table_name, table in Base.metadata.tables.items():
            if table_name not in existing_tables:
                continue  # brand-new table — create_all() already handles it
            existing_columns = {col["name"] for col in inspector.get_columns(table_name)}
            for column in table.columns:
                if column.name in existing_columns:
                    continue
                col_type = column.type.compile(engine.dialect)
                try:
                    conn.execute(text(
                        f'ALTER TABLE "{table_name}" ADD COLUMN "{column.name}" {col_type}'
                    ))
                    conn.commit()
                    print(f"[migration] Added column {table_name}.{column.name}")
                except Exception as e:
                    print(f"[migration] Skipped {table_name}.{column.name}: {e}")
