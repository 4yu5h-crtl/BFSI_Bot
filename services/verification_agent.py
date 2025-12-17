"""
Verification Agent
Handles customer identification, KYC verification, and data collection
"""

from sqlalchemy.orm import Session
from models import Customer
from typing import Dict, Optional, Tuple
from datetime import date


class VerificationAgent:
    """
    Responsible for:
    - Customer lookup in CRM
    - New customer creation
    - KYC data collection and validation
    - Data completeness checks
    """
    
    def __init__(self, db: Session):
        """
        Initialize Verification Agent
        
        Args:
            db: Database session
        """
        self.db = db
    
    def lookup_customer_by_phone(self, phone: str) -> Optional[Customer]:
        """
        Look up customer by phone number
        
        Args:
            phone: Phone number
        
        Returns:
            Customer object if found, None otherwise
        """
        return self.db.query(Customer).filter(Customer.phone == phone).first()
    
    def lookup_customer_by_email(self, email: str) -> Optional[Customer]:
        """
        Look up customer by email
        
        Args:
            email: Email address
        
        Returns:
            Customer object if found, None otherwise
        """
        return self.db.query(Customer).filter(Customer.email == email).first()
    
    def lookup_customer_by_pan(self, pan: str) -> Optional[Customer]:
        """
        Look up customer by PAN
        
        Args:
            pan: PAN number
        
        Returns:
            Customer object if found, None otherwise
        """
        return self.db.query(Customer).filter(Customer.pan == pan).first()
    
    def create_new_customer(
        self,
        phone: str,
        email: Optional[str] = None,
        name: Optional[str] = None
    ) -> Customer:
        """
        Create a new customer record
        
        Args:
            phone: Phone number (required)
            email: Email address (optional)
            name: Customer name (optional)
        
        Returns:
            Newly created Customer object
        """
        new_customer = Customer(
            phone=phone,
            email=email,
            name=name
        )
        
        self.db.add(new_customer)
        self.db.commit()
        self.db.refresh(new_customer)
        
        return new_customer
    
    def update_customer_kyc(
        self,
        customer_id: int,
        **kwargs
    ) -> Customer:
        """
        Update customer KYC information
        
        Args:
            customer_id: Customer ID
            **kwargs: Fields to update (name, pan, address, salary, dob, etc.)
        
        Returns:
            Updated Customer object
        """
        customer = self.db.query(Customer).filter(Customer.customer_id == customer_id).first()
        
        if not customer:
            raise ValueError(f"Customer with ID {customer_id} not found")
        
        # Update allowed fields
        allowed_fields = ['name', 'email', 'pan', 'address', 'salary', 'dob', 
                         'active_loan_balance', 'existing_emi']
        
        for field, value in kwargs.items():
            if field in allowed_fields and value is not None:
                setattr(customer, field, value)
        
        self.db.commit()
        self.db.refresh(customer)
        
        return customer
    
    def check_kyc_completeness(self, customer: Customer) -> Tuple[bool, list]:
        """
        Check if customer KYC is complete
        
        Args:
            customer: Customer object
        
        Returns:
            Tuple of (is_complete, missing_fields)
        """
        required_fields = {
            'name': customer.name,
            'phone': customer.phone,
            'pan': customer.pan,
            'address': customer.address,
            'salary': customer.salary,
            'dob': customer.dob
        }
        
        missing_fields = [field for field, value in required_fields.items() if not value]
        
        is_complete = len(missing_fields) == 0
        
        return is_complete, missing_fields
    
    def get_customer_summary(self, customer: Customer) -> Dict:
        """
        Get customer summary for display
        
        Args:
            customer: Customer object
        
        Returns:
            Dictionary with customer summary
        """
        is_complete, missing_fields = self.check_kyc_completeness(customer)
        
        return {
            "customer_id": customer.customer_id,
            "name": customer.name,
            "phone": customer.phone,
            "email": customer.email,
            "pan": customer.pan,
            "address": customer.address,
            "salary": customer.salary,
            "dob": customer.dob.isoformat() if customer.dob else None,
            "active_loan_balance": customer.active_loan_balance,
            "existing_emi": customer.existing_emi,
            "kyc_complete": is_complete,
            "missing_fields": missing_fields
        }
    
    def generate_verification_response(
        self,
        customer: Optional[Customer],
        is_new: bool = False
    ) -> Dict:
        """
        Generate response for Master Agent
        
        Args:
            customer: Customer object
            is_new: Whether this is a new customer
        
        Returns:
            Response dictionary
        """
        if not customer:
            return {
                "status": "not_found",
                "message": "Customer not found. Let's create a new profile.",
                "action_required": "create_customer"
            }
        
        is_complete, missing_fields = self.check_kyc_completeness(customer)
        
        if is_new:
            return {
                "status": "created",
                "message": f"Welcome! I've created your profile. Let's complete your details.",
                "customer": self.get_customer_summary(customer),
                "action_required": "collect_kyc" if not is_complete else "proceed_to_underwriting"
            }
        
        if is_complete:
            return {
                "status": "verified",
                "message": f"Welcome back, {customer.name}! Your profile is complete.",
                "customer": self.get_customer_summary(customer),
                "action_required": "proceed_to_underwriting"
            }
        
        return {
            "status": "incomplete",
            "message": f"Welcome back, {customer.name}! I need a few more details.",
            "customer": self.get_customer_summary(customer),
            "missing_fields": missing_fields,
            "action_required": "collect_kyc"
        }
    
    def generate_kyc_collection_prompt(self, missing_fields: list) -> str:
        """
        Generate prompt to collect missing KYC fields
        
        Args:
            missing_fields: List of missing field names
        
        Returns:
            Prompt string
        """
        field_prompts = {
            'name': "What is your full name?",
            'pan': "What is your PAN number?",
            'address': "What is your current residential address?",
            'salary': "What is your monthly salary (in rupees)?",
            'dob': "What is your date of birth (YYYY-MM-DD)?"
        }
        
        prompts = [field_prompts.get(field, f"Please provide your {field}") 
                  for field in missing_fields]
        
        if len(prompts) == 1:
            return prompts[0]
        
        return "I need the following information:\n" + "\n".join(f"- {p}" for p in prompts)


# Static responses for testing (no LLM)
class VerificationAgentResponses:
    """
    Static conversational responses for Verification Agent
    """
    
    GREETING_NEW = "Hello! Welcome to Tata Capital. I'm your loan assistant. To get started, I'll need your phone number or email address."
    
    GREETING_EXISTING = "Welcome back to Tata Capital! Please provide your phone number or email to access your profile."
    
    CUSTOMER_FOUND = "Great! I found your profile, {name}. Let me verify your details."
    
    CUSTOMER_NOT_FOUND = "I don't have a profile for this contact. No worries! Let's create one. What is your full name?"
    
    KYC_INCOMPLETE = "I need a few more details to process your loan application. {prompt}"
    
    KYC_COMPLETE = "Perfect! Your profile is complete. Let me check your loan eligibility."
    
    COLLECTING_NAME = "What is your full name?"
    
    COLLECTING_PAN = "What is your PAN number? (Format: ABCDE1234F)"
    
    COLLECTING_ADDRESS = "What is your current residential address?"
    
    COLLECTING_SALARY = "What is your monthly salary in rupees?"
    
    COLLECTING_DOB = "What is your date of birth? (Format: DD/MM/YYYY)"
    
    INVALID_PAN = "The PAN format seems incorrect. Please provide a valid PAN (e.g., ABCDE1234F)."
    
    INVALID_PHONE = "The phone number format seems incorrect. Please provide a valid 10-digit mobile number."
    
    INVALID_EMAIL = "The email format seems incorrect. Please provide a valid email address."


if __name__ == "__main__":
    # Test the Verification Agent (requires database connection)
    print("Verification Agent - Ready for testing")
    print("This agent handles customer identification and KYC verification")
