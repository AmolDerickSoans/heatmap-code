from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool
import os

# Database configuration
# Explicitly set the correct values for Docker environment
ENVIRONMENT = os.environ.get("ENVIRONMENT", "dev")

if ENVIRONMENT == "docker":
    # In Docker environment, use PostgreSQL
    DATABASE_URL = "postgresql://postgres:postgres@db:5432/gaze-map"
elif ENVIRONMENT == "dev":
    # In dev environment, use SQLite for local development
    DATABASE_URL = "sqlite:///./dev.db"
else:
    # Load environment variables only if not in Docker environment
    from dotenv import load_dotenv
    load_dotenv()

    # For development, use DATABASE_URL if provided, otherwise build from components
    DATABASE_URL = os.getenv("DATABASE_URL")
    if not DATABASE_URL:
        # Fallback for development
        DATABASE_URL = f"postgresql://{os.getenv('POSTGRES_USER', 'postgres')}:{os.getenv('POSTGRES_PASSWORD', 'postgres')}@{os.getenv('POSTGRES_HOST', 'localhost')}:{os.getenv('POSTGRES_PORT', '5434')}/{os.getenv('POSTGRES_DB', 'gaze-map')}"

# Create engine
engine = create_engine(
    DATABASE_URL,
    poolclass=StaticPool if DATABASE_URL.startswith("sqlite") else None,
    echo=False,  # Set to True for SQL query logging in development
)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db() -> Session:
    """Get database session."""
    db = SessionLocal()
    try:
        return db
    finally:
        db.close()

def create_tables():
    """Create all tables."""
    from .models import Base
    Base.metadata.create_all(bind=engine)

def drop_tables():
    """Drop all tables."""
    from .models import Base
    Base.metadata.drop_all(bind=engine)