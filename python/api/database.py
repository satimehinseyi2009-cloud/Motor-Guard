
from pathlib import Path
from datetime import datetime

from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    Float,
    String,
    DateTime
)
from sqlalchemy.orm import declarative_base, sessionmaker

# ==========================================
# MOTORGUARD - DATABASE CONFIGURATION
# ==========================================

# Locate the project root
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Create database directory
DATABASE_DIR = PROJECT_ROOT / "results"
DATABASE_DIR.mkdir(parents=True, exist_ok=True)

# SQLite database location
DATABASE_URL = f"sqlite:///{DATABASE_DIR / 'motorguard.db'}"

# Create database engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# Create database session
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Create base class
Base = declarative_base()


# ==========================================
# PREDICTION HISTORY TABLE
# ==========================================

class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)

    air_temperature = Column(Float, nullable=False)
    process_temperature = Column(Float, nullable=False)
    rotational_speed = Column(Float, nullable=False)
    torque = Column(Float, nullable=False)
    tool_wear = Column(Float, nullable=False)

    machine_type = Column(String(1), nullable=False)

    failure_probability = Column(Float, nullable=False)
    prediction = Column(Integer, nullable=False)
    status = Column(String(50), nullable=False)

    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )


# ==========================================
# CREATE DATABASE TABLES
# ==========================================

Base.metadata.create_all(bind=engine)


# ==========================================
# DATABASE SESSION DEPENDENCY
# ==========================================

def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
