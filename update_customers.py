"""
Update Existing Customer Data
Adds existing_emi values to customers who already exist
"""

from database import SessionLocal
from models import Customer

def update_customer_data():
    """Update existing customers with existing_emi values"""
    db = SessionLocal()
    
    try:
        # Update existing customers with their EMI values
        customers_to_update = [
            ("+919876543210", 0),      # John Doe - no existing EMI
            ("+919876543211", 8000),   # Jane Smith - 8000 EMI
            ("+919876543212", 0),      # Bob Wilson - no existing EMI
            ("+919876543213", 15000),  # Alice Johnson - 15000 EMI
            ("+919876543214", 4000),   # Charlie Brown - 4000 EMI
        ]
        
        updated_count = 0
        for phone, emi in customers_to_update:
            customer = db.query(Customer).filter(Customer.phone == phone).first()
            if customer:
                customer.existing_emi = emi
                updated_count += 1
        
        db.commit()
        print(f"✅ Updated {updated_count} customers with existing_emi values")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error updating customers: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    print("\n🔧 Updating Customer Data...")
    print("=" * 50)
    update_customer_data()
