"""
Sanction Letter Agent
Handles generation and storage of loan sanction letters
"""

from sqlalchemy.orm import Session
from models import OfferMart, Customer, SanctionLetter
from utils.pdf_generator import SanctionLetterGenerator
from typing import Dict, Optional
from datetime import datetime


class SanctionLetterAgent:
    """
    Responsible for:
    - Generating PDF sanction letters
    - Storing sanction letter records
    - Providing download links
    - Updating offer status to APPROVED
    """
    
    def __init__(self, db: Session):
        """
        Initialize Sanction Letter Agent
        
        Args:
            db: Database session
        """
        self.db = db
        self.pdf_generator = SanctionLetterGenerator()
    
    def generate_sanction_letter(self, offer_id: int) -> Dict:
        """
        Generate sanction letter for an approved offer
        
        Args:
            offer_id: Offer ID
        
        Returns:
            Dictionary with letter details and download link
        """
        # Fetch offer
        offer = self.db.query(OfferMart).filter(OfferMart.offer_id == offer_id).first()
        
        if not offer:
            return {
                "status": "error",
                "message": "Offer not found"
            }
        
        # Fetch customer
        customer = self.db.query(Customer).filter(Customer.customer_id == offer.customer_id).first()
        
        if not customer:
            return {
                "status": "error",
                "message": "Customer not found"
            }
        
        # Prepare customer data
        customer_data = {
            "name": customer.name,
            "address": customer.address,
            "phone": customer.phone,
            "email": customer.email,
            "pan": customer.pan
        }
        
        # Prepare loan data
        loan_data = {
            "offered_amount": offer.offered_amount,
            "interest_rate": offer.interest_rate,
            "tenure_months": offer.tenure_months,
            "emi_amount": offer.emi_amount,
            "credit_score": offer.credit_score
        }
        
        # Generate PDF
        try:
            file_path = self.pdf_generator.generate_sanction_letter(
                customer_data=customer_data,
                loan_data=loan_data,
                offer_id=offer_id
            )
            
            file_name = file_path.split("\\")[-1] if "\\" in file_path else file_path.split("/")[-1]
            
            # Store in database
            sanction_letter = SanctionLetter(
                offer_id=offer_id,
                customer_id=customer.customer_id,
                file_name=file_name,
                file_path=file_path
            )
            
            self.db.add(sanction_letter)
            
            # Update offer status
            offer.status = "ACCEPTED"
            offer.offer_type = "APPROVED"
            
            self.db.commit()
            self.db.refresh(sanction_letter)
            
            return {
                "status": "success",
                "message": "Sanction letter generated successfully!",
                "letter_details": {
                    "letter_id": sanction_letter.letter_id,
                    "file_name": file_name,
                    "file_path": file_path,
                    "generated_at": sanction_letter.generated_at.isoformat()
                },
                "download_link": f"/api/sanction/download/{sanction_letter.letter_id}",
                "offer_summary": {
                    "amount": offer.offered_amount,
                    "rate": offer.interest_rate,
                    "tenure": offer.tenure_months,
                    "emi": offer.emi_amount
                }
            }
            
        except Exception as e:
            return {
                "status": "error",
                "message": f"Failed to generate sanction letter: {str(e)}"
            }
    
    def get_sanction_letter(self, letter_id: int) -> Optional[SanctionLetter]:
        """
        Fetch sanction letter by ID
        
        Args:
            letter_id: Letter ID
        
        Returns:
            SanctionLetter object or None
        """
        return self.db.query(SanctionLetter).filter(SanctionLetter.letter_id == letter_id).first()
    
    def get_sanction_letter_by_offer(self, offer_id: int) -> Optional[SanctionLetter]:
        """
        Fetch sanction letter by offer ID
        
        Args:
            offer_id: Offer ID
        
        Returns:
            SanctionLetter object or None
        """
        return self.db.query(SanctionLetter).filter(SanctionLetter.offer_id == offer_id).first()
    
    def get_customer_sanction_letters(self, customer_id: int) -> list:
        """
        Get all sanction letters for a customer
        
        Args:
            customer_id: Customer ID
        
        Returns:
            List of SanctionLetter objects
        """
        return self.db.query(SanctionLetter).filter(
            SanctionLetter.customer_id == customer_id
        ).all()
    
    def generate_completion_message(self, offer: OfferMart, letter_id: int) -> str:
        """
        Generate completion message for customer
        
        Args:
            offer: OfferMart object
            letter_id: Sanction letter ID
        
        Returns:
            Completion message
        """
        return (
            f"🎊 Congratulations! Your loan has been approved!\n\n"
            f"📄 Your sanction letter is ready for download.\n\n"
            f"📋 Loan Summary:\n"
            f"   • Amount: ₹{offer.offered_amount:,}\n"
            f"   • Interest Rate: {offer.interest_rate}% per annum\n"
            f"   • Tenure: {offer.tenure_months} months\n"
            f"   • Monthly EMI: ₹{offer.emi_amount:,}\n\n"
            f"📥 Download your sanction letter using the link provided.\n\n"
            f"Next Steps:\n"
            f"1. Download and review your sanction letter\n"
            f"2. Our team will contact you for documentation\n"
            f"3. Loan disbursement within 24-48 hours after documentation\n\n"
            f"Thank you for choosing Tata Capital! 🙏"
        )


# Static responses for Sanction Letter Agent
class SanctionLetterAgentResponses:
    """
    Static conversational responses for Sanction Letter Agent
    """
    
    GENERATING_LETTER = "Excellent! Let me generate your sanction letter. This will just take a moment..."
    
    LETTER_GENERATED = "🎊 Your sanction letter is ready!"
    
    DOWNLOAD_INSTRUCTIONS = "You can download your sanction letter using the link below."
    
    NEXT_STEPS = (
        "Next Steps:\n"
        "1. Download and review your sanction letter\n"
        "2. Our team will contact you for documentation\n"
        "3. Loan disbursement within 24-48 hours"
    )
    
    CONGRATULATIONS = "Congratulations on your loan approval! We're excited to help you achieve your goals."
    
    THANK_YOU = "Thank you for choosing Tata Capital. We look forward to serving you!"
    
    ERROR_GENERATING = "I apologize, but there was an error generating your sanction letter. Please contact support."


if __name__ == "__main__":
    print("Sanction Letter Agent - Ready for testing")
    print("This agent handles sanction letter generation and storage")
