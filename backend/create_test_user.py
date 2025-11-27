#!/usr/bin/env python3
"""Create a test user for development"""

from app.models.database import SessionLocal
from app.models.user import User, SubscriptionTier
from app.services.auth_service import AuthService

def create_test_user():
    db = SessionLocal()
    try:
        # Check if user already exists
        existing = db.query(User).filter(User.email == "test@example.com").first()
        if existing:
            print("User test@example.com already exists!")
            print(f"Password: test123456")
            return
        
        # Create new user
        user = User(
            email="test@example.com",
            password_hash=AuthService.get_password_hash("test123456"),
            subscription_tier=SubscriptionTier.FREE
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        
        print("✅ Test user created successfully!")
        print(f"Email: test@example.com")
        print(f"Password: test123456")
        print(f"ID: {user.id}")
    except Exception as e:
        print(f"❌ Error creating user: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_test_user()

