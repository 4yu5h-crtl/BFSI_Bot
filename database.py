import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from datetime import datetime, date, timedelta
from models import Base, Customer, CreditBureau, OfferMart, Session as SessionModel, UploadedDocument, SanctionLetter

# Put your Neon/DB URL here or set as env var DATABASE_URL
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg2://neondb_owner:npg_E6QZCzkN0xMe@ep-dry-river-a10d3j29-pooler.ap-southeast-1.aws.neon.tech/neondb?sslmode=require"
)

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

# Test connection
try:
    engine.connect()
    print("[OK] Connected to Neon DB successfully!")
except Exception as e:
    print("[ERROR] FAILED connecting to DB:", e)


# ----------------------------------------
# DATABASE INITIALIZATION
# ----------------------------------------
def create_tables():
    """Create all tables in the database"""
    try:
        Base.metadata.create_all(bind=engine)
        print("[OK] All tables created successfully!")
        return True
    except Exception as e:
        print(f"[ERROR] Error creating tables: {e}")
        import traceback
        traceback.print_exc()
        return False


def drop_tables():
    """Drop all tables (use with caution!)"""
    try:
        Base.metadata.drop_all(bind=engine)
        print("[OK] All tables dropped successfully!")
    except Exception as e:
        print(f"[ERROR] Error dropping tables: {e}")


# ----------------------------------------
# SEED DATABASE WITH SAMPLE DATA
# ----------------------------------------
def seed_database():
    """Seed database with sample customers and credit bureau data for testing"""
    db = SessionLocal()
    
    try:
        # Check if data already exists
        existing_customers = db.query(Customer).count()
        if existing_customers > 0:
            print(f"[WARNING] Database already has {existing_customers} customers. Skipping seed.")
            return True
        
        # Sample Customers
        customers = [
            # Scenario 1: High credit score (780), instant approval
            Customer(
                customer_id=1,
                phone="+919876543210",
                email="john.doe@example.com",
                name="John Doe",
                pan="ABCDE1234F",
                salary=75000,
                address="123 Main Street, Andheri West, Mumbai, Maharashtra 400058",
                active_loan_balance=0,
                existing_emi=0,
                dob=date(1990, 5, 15)
            ),
            # Scenario 2: Medium credit score (720), conditional approval
            Customer(
                customer_id=2,
                phone="+919876543211",
                email="jane.smith@example.com",
                name="Jane Smith",
                pan="FGHIJ5678K",
                salary=50000,
                address="456 Park Avenue, Connaught Place, New Delhi 110001",
                active_loan_balance=100000,
                existing_emi=8000,
                dob=date(1985, 8, 20)
            ),
            # Scenario 3: Low credit score (650), rejection
            Customer(
                customer_id=3,
                phone="+919876543212",
                email="bob.wilson@example.com",
                name="Bob Wilson",
                pan="KLMNO9012P",
                salary=40000,
                address="789 Lake Road, Koramangala, Bangalore, Karnataka 560034",
                active_loan_balance=0,
                existing_emi=0,
                dob=date(1992, 12, 10)
            ),
            # Scenario 4: High credit score (810), high income
            Customer(
                customer_id=4,
                phone="+919876543213",
                email="alice.johnson@example.com",
                name="Alice Johnson",
                pan="PQRST3456U",
                salary=120000,
                address="321 Beach Road, Banjara Hills, Hyderabad, Telangana 500034",
                active_loan_balance=200000,
                existing_emi=15000,
                dob=date(1988, 3, 25)
            ),
            # Scenario 5: Borderline credit score (705)
            Customer(
                customer_id=5,
                phone="+919876543214",
                email="charlie.brown@example.com",
                name="Charlie Brown",
                pan="VWXYZ7890A",
                salary=60000,
                address="555 Garden Street, Salt Lake, Kolkata, West Bengal 700091",
                active_loan_balance=50000,
                existing_emi=4000,
                dob=date(1995, 7, 18)
            ),
        ]
        
        # Sample Credit Bureau Records
        credit_records = [
            CreditBureau(pan="ABCDE1234F", credit_score=780, delinquencies=0, dob=date(1990, 5, 15)),
            CreditBureau(pan="FGHIJ5678K", credit_score=720, delinquencies=0, dob=date(1985, 8, 20)),
            CreditBureau(pan="KLMNO9012P", credit_score=650, delinquencies=2, dob=date(1992, 12, 10)),
            CreditBureau(pan="PQRST3456U", credit_score=810, delinquencies=0, dob=date(1988, 3, 25)),
            CreditBureau(pan="VWXYZ7890A", credit_score=705, delinquencies=1, dob=date(1995, 7, 18)),
        ]
        
        # Add to database
        db.add_all(customers)
        db.add_all(credit_records)
        db.commit()
        
        print("[OK] Database seeded successfully!")
        print(f"   - Added {len(customers)} customers")
        print(f"   - Added {len(credit_records)} credit bureau records")
        print("\nSample Scenarios:")
        print("   1. John Doe (780 score) - Instant approval scenario")
        print("   2. Jane Smith (720 score) - Conditional approval")
        print("   3. Bob Wilson (650 score) - Rejection scenario")
        print("   4. Alice Johnson (810 score) - High-value customer")
        print("   5. Charlie Brown (705 score) - Borderline case")
        return True
        
    except Exception as e:
        db.rollback()
        print(f"[ERROR] Error seeding database: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        db.close()


# ----------------------------------------
# FASTAPI DEPENDENCY INJECTION
# ----------------------------------------
def get_db():
    """Dependency for FastAPI to get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ----------------------------------------
# UTILITY FUNCTIONS
# ----------------------------------------
def reset_database():
    """Drop all tables and recreate them (DANGEROUS - use only in development)"""
    print("⚠️  WARNING: This will delete all data!")
    drop_tables()
    create_tables()
    seed_database()


if __name__ == "__main__":
    print("\n🔧 Database Management Script")
    print("=" * 50)
    create_tables()
    seed_database()