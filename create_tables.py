"""
Run this script once to create all tables in the database.
Usage: python create_tables.py
"""
from app.core.database import engine, Base

# Import all models so Base knows about them
from app.models import user, book, borrow_record  # noqa: F401

if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    print("✅ All tables created successfully.")
