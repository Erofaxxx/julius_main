"""
Script to create a test user for development
"""
import sys
sys.path.append('.')

from app.models.database import SessionLocal, User
from app.core.security import get_password_hash


def create_test_user():
    """Create a test user"""
    db = SessionLocal()

    # Check if user already exists
    existing_user = db.query(User).filter(User.email == "test@example.com").first()
    if existing_user:
        print("Test user already exists!")
        print(f"Email: test@example.com")
        print(f"Password: test123")
        return

    # Create test user
    test_user = User(
        email="test@example.com",
        username="testuser",
        hashed_password=get_password_hash("test123"),
        is_active=True
    )

    db.add(test_user)
    db.commit()
    db.refresh(test_user)

    print("Test user created successfully!")
    print(f"Email: test@example.com")
    print(f"Password: test123")
    print(f"User ID: {test_user.id}")


if __name__ == "__main__":
    create_test_user()
