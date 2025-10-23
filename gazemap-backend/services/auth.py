from sqlalchemy.orm import Session
from database.models import User
from database.connection import get_db
import secrets
import os
from typing import Optional, Dict
from fastapi import HTTPException, Depends, Header
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

security = HTTPBearer()

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """Get current user from API key."""
    api_key = credentials.credentials

    # Check mock database first for development
    if os.environ.get("ENVIRONMENT") == "dev":
        # Import mock database
        from api.main import db as mock_db
        mock_user = mock_db.get_user_by_api_key(api_key)
        if mock_user:
            # Create a mock User object
            user = User(
                id=mock_user["id"],
                email=mock_user["email"],
                api_key=api_key,
                plan=mock_user["plan"],
                daily_limit=mock_user["daily_limit"],
                monthly_limit=mock_user["monthly_limit"],
                is_active=mock_user["is_active"]
            )
            return user

    # Fallback to database
    user = db.query(User).filter(User.api_key == api_key).first()
    if not user:
        raise HTTPException(status_code=401, detail="Invalid API key")

    if not user.is_active:
        raise HTTPException(status_code=401, detail="User account is disabled")

    return user

def create_user(db: Session, user_data: dict) -> User:
    """Create a new user with generated API key."""
    email = user_data.get("email")
    plan = user_data.get("plan", "free")

    # Check if user already exists
    existing_user = db.query(User).filter(User.email == email).first()
    if existing_user:
        raise ValueError("Email already exists")

    # Generate unique API key
    api_key = User.generate_api_key()

    # Ensure API key is unique
    while db.query(User).filter(User.api_key == api_key).first():
        api_key = User.generate_api_key()

    # Set plan-specific limits
    if plan == "free":
        daily_limit = 10
        monthly_limit = 300
    elif plan == "pro":
        daily_limit = 100
        monthly_limit = 3000
    elif plan == "enterprise":
        daily_limit = 1000
        monthly_limit = 30000
    else:
        daily_limit = 10
        monthly_limit = 300

    user = User(
        id=secrets.token_hex(16),
        email=email,
        api_key=api_key,
        plan=plan,
        daily_limit=daily_limit,
        monthly_limit=monthly_limit
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user

def get_user_by_api_key(api_key: str, db: Session) -> Optional[User]:
    """Get user by API key."""
    return db.query(User).filter(User.api_key == api_key).first()

def authenticate_user(email: str, api_key: str, db: Session) -> Optional[User]:
    """Authenticate user with email and API key."""
    return db.query(User).filter(
        User.email == email,
        User.api_key == api_key
    ).first()

def update_user_plan(user_id: str, plan: str, db: Session) -> User:
    """Update user plan."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.plan = plan
    db.commit()
    db.refresh(user)
    return user