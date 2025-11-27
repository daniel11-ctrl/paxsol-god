#!/usr/bin/env python3
"""
Initialize the database with tables
Run this script to create all tables without using Alembic migrations
"""

from app.models.database import Base, engine
from app.models import user, signal, position

def init_db():
    """Create all database tables"""
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")

if __name__ == "__main__":
    init_db()

