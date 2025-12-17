"""
Database Initialization Script
Creates all tables and seeds the database with sample data
"""

import sys
from database import create_tables, seed_database, engine
from migrate_db import migrate_database

def main():
    """Initialize the database"""
    print("\n" + "=" * 60)
    print("Database Initialization Script")
    print("=" * 60)
    
    try:
        # Test connection
        print("\n[1/4] Testing database connection...")
        from sqlalchemy import text
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        print("   [OK] Database connection successful!")
        
        # Create tables
        print("\n[2/4] Creating database tables...")
        if create_tables():
            print("   [OK] Tables created successfully!")
        else:
            print("   [WARNING] Table creation had issues")
        
        # Run migrations
        print("\n[3/4] Running database migrations...")
        try:
            migrate_database()
            print("   [OK] Migrations completed!")
        except Exception as e:
            print(f"   [WARNING] Migration warning: {e}")
        
        # Seed database
        print("\n[4/4] Seeding database with sample data...")
        if seed_database():
            print("   [OK] Database seeded successfully!")
        else:
            print("   [WARNING] Seeding had issues (data may already exist)")
        
        print("\n" + "=" * 60)
        print("[OK] Database initialization complete!")
        print("=" * 60)
        return 0
        
    except Exception as e:
        print(f"\n[ERROR] Database initialization failed: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())

