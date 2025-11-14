"""
Initialize database and create tables
"""
from app.models.database import init_db

if __name__ == "__main__":
    print("Creating database tables...")
    init_db()
    print("Database initialized successfully!")
