"""
Database Migration Script
Adds missing columns to existing tables and creates tables if they don't exist
"""

from database import engine, create_tables
from sqlalchemy import text, inspect

def migrate_database():
    """Add missing columns to existing tables and create tables if needed"""
    
    # First, ensure all tables exist
    print("[MIGRATION] Checking if tables exist...")
    create_tables()
    
    # Get inspector to check existing columns
    inspector = inspect(engine)
    
    with engine.begin() as conn:
        try:
            # Check and add existing_emi column to crm_server if it doesn't exist
            if 'crm_server' in inspector.get_table_names():
                columns = [col['name'] for col in inspector.get_columns('crm_server')]
                if 'existing_emi' not in columns:
                    conn.execute(text("""
                        ALTER TABLE crm_server 
                        ADD COLUMN existing_emi INTEGER DEFAULT 0
                    """))
                    print("   [OK] Added existing_emi to crm_server")
            
            # Check and add updated_at column to crm_server if it doesn't exist
            if 'crm_server' in inspector.get_table_names():
                columns = [col['name'] for col in inspector.get_columns('crm_server')]
                if 'updated_at' not in columns:
                    conn.execute(text("""
                        ALTER TABLE crm_server 
                        ADD COLUMN updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    """))
                    print("   [OK] Added updated_at to crm_server")
            
            # Check and add delinquencies column to credit_bureau if it doesn't exist
            if 'credit_bureau' in inspector.get_table_names():
                columns = [col['name'] for col in inspector.get_columns('credit_bureau')]
                if 'delinquencies' not in columns:
                    conn.execute(text("""
                        ALTER TABLE credit_bureau 
                        ADD COLUMN delinquencies INTEGER DEFAULT 0
                    """))
                    print("   [OK] Added delinquencies to credit_bureau")
            
            # Check and add last_updated column to credit_bureau if it doesn't exist
            if 'credit_bureau' in inspector.get_table_names():
                columns = [col['name'] for col in inspector.get_columns('credit_bureau')]
                if 'last_updated' not in columns:
                    conn.execute(text("""
                        ALTER TABLE credit_bureau 
                        ADD COLUMN last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    """))
                    print("   [OK] Added last_updated to credit_bureau")
            
            # Check and add emi_amount column to offer_mart if it doesn't exist
            if 'offer_mart' in inspector.get_table_names():
                columns = [col['name'] for col in inspector.get_columns('offer_mart')]
                if 'emi_amount' not in columns:
                    conn.execute(text("""
                        ALTER TABLE offer_mart 
                        ADD COLUMN emi_amount INTEGER
                    """))
                    print("   [OK] Added emi_amount to offer_mart")
            
            # Check and add status column to offer_mart if it doesn't exist
            if 'offer_mart' in inspector.get_table_names():
                columns = [col['name'] for col in inspector.get_columns('offer_mart')]
                if 'status' not in columns:
                    conn.execute(text("""
                        ALTER TABLE offer_mart 
                        ADD COLUMN status VARCHAR(20) DEFAULT 'ACTIVE'
                    """))
                    print("   [OK] Added status to offer_mart")
            
            # Check and add interest_rate column to offer_mart if it doesn't exist
            if 'offer_mart' in inspector.get_table_names():
                columns = [col['name'] for col in inspector.get_columns('offer_mart')]
                if 'interest_rate' not in columns:
                    conn.execute(text("""
                        ALTER TABLE offer_mart 
                        ADD COLUMN interest_rate FLOAT
                    """))
                    print("   [OK] Added interest_rate to offer_mart")
            
            # Check and add tenure_months column to offer_mart if it doesn't exist
            if 'offer_mart' in inspector.get_table_names():
                columns = [col['name'] for col in inspector.get_columns('offer_mart')]
                if 'tenure_months' not in columns:
                    conn.execute(text("""
                        ALTER TABLE offer_mart 
                        ADD COLUMN tenure_months INTEGER
                    """))
                    print("   [OK] Added tenure_months to offer_mart")
            
            # Check and add offer_validity column to offer_mart if it doesn't exist
            if 'offer_mart' in inspector.get_table_names():
                columns = [col['name'] for col in inspector.get_columns('offer_mart')]
                if 'offer_validity' not in columns:
                    conn.execute(text("""
                        ALTER TABLE offer_mart 
                        ADD COLUMN offer_validity DATE
                    """))
                    print("   [OK] Added offer_validity to offer_mart")
            
            # Check and add created_at column to offer_mart if it doesn't exist
            if 'offer_mart' in inspector.get_table_names():
                columns = [col['name'] for col in inspector.get_columns('offer_mart')]
                if 'created_at' not in columns:
                    conn.execute(text("""
                        ALTER TABLE offer_mart 
                        ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    """))
                    print("   [OK] Added created_at to offer_mart")
            
            print("[OK] Database migration completed successfully!")
            
        except Exception as e:
            print(f"[ERROR] Migration failed: {e}")
            raise

if __name__ == "__main__":
    print("\nRunning Database Migration...")
    print("=" * 50)
    migrate_database()
