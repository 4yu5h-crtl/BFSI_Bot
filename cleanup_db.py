"""
Database Cleanup and Reseed Script
Clears existing data and reseeds with fresh test customers
"""

from database import SessionLocal, seed_database
from models import Customer, CreditBureau, OfferMart, Session as SessionModel, UploadedDocument, SanctionLetter

def cleanup_and_reseed():
    """Clean up database and reseed with fresh data"""
    db = SessionLocal()
    
    try:
        print("\n🧹 Cleaning up database...")
        print("=" * 50)
        
        # Delete all records (in correct order due to foreign keys)
        deleted_sessions = db.query(SessionModel).delete()
        print(f"✅ Deleted {deleted_sessions} sessions")
        
        deleted_documents = db.query(UploadedDocument).delete()
        print(f"✅ Deleted {deleted_documents} uploaded documents")
        
        deleted_letters = db.query(SanctionLetter).delete()
        print(f"✅ Deleted {deleted_letters} sanction letters")
        
        deleted_offers = db.query(OfferMart).delete()
        print(f"✅ Deleted {deleted_offers} offers")
        
        deleted_customers = db.query(Customer).delete()
        print(f"✅ Deleted {deleted_customers} customers")
        
        deleted_credit = db.query(CreditBureau).delete()
        print(f"✅ Deleted {deleted_credit} credit bureau records")
        
        db.commit()
        
        print("\n🌱 Reseeding database with fresh test data...")
        print("=" * 50)
        
        # Reseed database
        seed_database()
        
        print("\n✅ Database cleanup and reseed completed!")
        print("\n📋 Test Customers Available:")
        print("=" * 50)
        
        customers = db.query(Customer).all()
        for customer in customers:
            credit = db.query(CreditBureau).filter(CreditBureau.pan == customer.pan).first()
            print(f"\n👤 {customer.name}")
            print(f"   Phone: {customer.phone}")
            print(f"   PAN: {customer.pan}")
            print(f"   Credit Score: {credit.credit_score if credit else 'N/A'}")
            print(f"   Salary: ₹{customer.salary:,}/month")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error: {e}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    print("\n⚠️  WARNING: This will delete ALL data and reseed the database!")
    print("=" * 50)
    response = input("Do you want to continue? (yes/no): ")
    
    if response.lower() == 'yes':
        cleanup_and_reseed()
    else:
        print("❌ Operation cancelled")
