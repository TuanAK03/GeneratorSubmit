"""
Script để khởi tạo database
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from models.database import init_db, engine, Base
from sqlalchemy import inspect

def check_tables():
    """Kiểm tra xem tables đã tồn tại chưa"""
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    return tables

def main():
    print("🔧 Initializing database...")
    
    # Check existing tables
    existing_tables = check_tables()
    if existing_tables:
        print(f"📋 Found existing tables: {', '.join(existing_tables)}")
        response = input("❓ Do you want to recreate tables? (y/N): ")
        if response.lower() == 'y':
            print("🗑️ Dropping existing tables...")
            Base.metadata.drop_all(bind=engine)
            print("✅ Tables dropped")
    
    # Create tables
    print("🏗️ Creating tables...")
    init_db()
    
    # Verify
    tables = check_tables()
    print(f"✅ Database initialized successfully!")
    print(f"📊 Created tables: {', '.join(tables)}")

if __name__ == "__main__":
    main()
