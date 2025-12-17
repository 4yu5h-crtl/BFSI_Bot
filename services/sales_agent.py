"""
Sales Agent
Handles offer presentation, negotiation, and persuasion within allowed boundaries
"""

from sqlalchemy.orm import Session
from models import OfferMart, Customer
from utils.rules_engine import SalesNegotiationRules
from utils.emi_calculator import calculate_emi
from typing import Dict, Optional


class SalesAgent:
    """
    Responsible for:
    - Presenting loan offers persuasively
    - Handling customer negotiations
    - Adjusting tenure to reduce EMI
    - Requesting additional documents
    - Escalating to manual review when needed
    
    FORBIDDEN:
    - Approving loans
    - Overriding underwriting decisions
    - Changing interest rates arbitrarily
    - Ignoring credit score requirements
    """
    
    def __init__(self, db: Session):
        """
        Initialize Sales Agent
        
        Args:
            db: Database session
        """
        self.db = db
        self.rules = SalesNegotiationRules()
    
    def get_offer(self, offer_id: int) -> Optional[OfferMart]:
        """
        Fetch offer from database
        
        Args:
            offer_id: Offer ID
        
        Returns:
            OfferMart object or None
        """
        return self.db.query(OfferMart).filter(OfferMart.offer_id == offer_id).first()
    
    def present_offer(self, offer: OfferMart) -> Dict:
        """
        Present offer to customer in a persuasive manner
        
        Args:
            offer: OfferMart object
        
        Returns:
            Presentation dictionary
        """
        return {
            "status": "presenting_offer",
            "message": self._generate_offer_presentation(offer),
            "offer_details": {
                "offer_id": offer.offer_id,
                "amount": offer.offered_amount,
                "interest_rate": offer.interest_rate,
                "tenure_months": offer.tenure_months,
                "emi": offer.emi_amount,
                "offer_type": offer.offer_type,
                "validity": offer.offer_validity.isoformat() if offer.offer_validity else None
            },
            "actions_available": ["accept", "negotiate_amount", "negotiate_tenure", "reject"]
        }
    
    def _generate_offer_presentation(self, offer: OfferMart) -> str:
        """
        Generate persuasive offer presentation message
        
        Args:
            offer: OfferMart object
        
        Returns:
            Presentation message
        """
        if offer.offer_type == "INSTANT_APPROVAL":
            return (
                f"🎉 Congratulations! You're instantly approved for a personal loan!\n\n"
                f"💰 Loan Amount: ₹{offer.offered_amount:,}\n"
                f"📊 Interest Rate: {offer.interest_rate}% per annum (competitive rate!)\n"
                f"📅 Tenure: {offer.tenure_months} months\n"
                f"💳 Monthly EMI: ₹{offer.emi_amount:,}\n\n"
                f"This offer is valid until {offer.offer_validity.strftime('%B %d, %Y')}.\n"
                f"Would you like to accept this offer?"
            )
        
        elif offer.offer_type == "CONDITIONAL":
            return (
                f"✅ Good news! You're eligible for a personal loan!\n\n"
                f"💰 Loan Amount: ₹{offer.offered_amount:,}\n"
                f"📊 Interest Rate: {offer.interest_rate}% per annum\n"
                f"📅 Tenure: {offer.tenure_months} months\n"
                f"💳 Monthly EMI: ₹{offer.emi_amount:,}\n\n"
                f"📄 To proceed, I'll need your latest salary slip for verification.\n"
                f"Would you like to upload it now?"
            )
        
        return "I have an offer for you. Let me share the details."
    
    def negotiate_tenure(
        self,
        offer_id: int,
        requested_tenure: int
    ) -> Dict:
        """
        Negotiate loan tenure to adjust EMI
        
        Args:
            offer_id: Offer ID
            requested_tenure: Requested new tenure
        
        Returns:
            Negotiation result
        """
        offer = self.get_offer(offer_id)
        
        if not offer:
            return {"status": "error", "message": "Offer not found"}
        
        # Check if tenure adjustment is allowed
        allowed, reason = self.rules.can_adjust_tenure(offer.tenure_months, requested_tenure)
        
        if not allowed:
            return {
                "status": "rejected",
                "message": reason,
                "current_tenure": offer.tenure_months
            }
        
        # Calculate new EMI
        new_emi = calculate_emi(offer.offered_amount, offer.interest_rate, requested_tenure)
        
        # Update offer
        offer.tenure_months = requested_tenure
        offer.emi_amount = new_emi
        self.db.commit()
        self.db.refresh(offer)
        
        return {
            "status": "tenure_adjusted",
            "message": (
                f"Great! I've adjusted the tenure to {requested_tenure} months.\n"
                f"Your new EMI is ₹{new_emi:,}.\n"
                f"This makes it more affordable for you!"
            ),
            "offer_details": {
                "offer_id": offer.offer_id,
                "amount": offer.offered_amount,
                "interest_rate": offer.interest_rate,
                "tenure_months": offer.tenure_months,
                "emi": offer.emi_amount
            }
        }
    
    def handle_amount_negotiation(
        self,
        offer_id: int,
        requested_amount: int
    ) -> Dict:
        """
        Handle customer request for different loan amount
        
        Args:
            offer_id: Offer ID
            requested_amount: Requested loan amount
        
        Returns:
            Negotiation result
        """
        offer = self.get_offer(offer_id)
        
        if not offer:
            return {"status": "error", "message": "Offer not found"}
        
        # Check if requested amount is within pre-approved limit
        if requested_amount <= offer.preapproved_limit:
            # Can approve directly
            new_emi = calculate_emi(requested_amount, offer.interest_rate, offer.tenure_months)
            
            # Check affordability
            customer = self.db.query(Customer).filter(Customer.customer_id == offer.customer_id).first()
            total_emi = customer.existing_emi + new_emi
            max_allowed = customer.salary * 0.5
            
            if total_emi > max_allowed:
                # Suggest longer tenure
                return {
                    "status": "suggest_tenure_extension",
                    "message": (
                        f"₹{requested_amount:,} is within your limit, but the EMI of ₹{new_emi:,} "
                        f"would be too high. Would you like to extend the tenure to reduce the EMI?"
                    ),
                    "suggested_action": "extend_tenure"
                }
            
            # Update offer
            offer.offered_amount = requested_amount
            offer.emi_amount = new_emi
            self.db.commit()
            
            return {
                "status": "amount_adjusted",
                "message": (
                    f"Perfect! I've updated your loan amount to ₹{requested_amount:,}.\n"
                    f"Your EMI will be ₹{new_emi:,} for {offer.tenure_months} months."
                ),
                "offer_details": {
                    "offer_id": offer.offer_id,
                    "amount": offer.offered_amount,
                    "emi": offer.emi_amount
                }
            }
        
        elif requested_amount <= (offer.preapproved_limit * 2):
            # Conditional - need salary slip
            return {
                "status": "requires_documents",
                "message": (
                    f"₹{requested_amount:,} is slightly above your pre-approved limit of "
                    f"₹{offer.preapproved_limit:,}. I can process this if you provide your "
                    f"latest salary slip for verification."
                ),
                "document_required": "SALARY_SLIP",
                "action_required": "upload_document"
            }
        
        else:
            # Exceeds maximum
            return {
                "status": "rejected",
                "message": (
                    f"I'm sorry, but ₹{requested_amount:,} exceeds our maximum limit for your profile. "
                    f"The maximum I can offer is ₹{offer.preapproved_limit * 2:,}. "
                    f"Would you like to proceed with a lower amount?"
                ),
                "max_eligible": offer.preapproved_limit * 2
            }
    
    def handle_customer_objection(self, objection_type: str, offer_id: int) -> Dict:
        """
        Handle common customer objections
        
        Args:
            objection_type: Type of objection (high_emi, high_rate, etc.)
            offer_id: Offer ID
        
        Returns:
            Response to objection
        """
        offer = self.get_offer(offer_id)
        
        if not offer:
            return {"status": "error", "message": "Offer not found"}
        
        responses = {
            "high_emi": {
                "message": (
                    "I understand the EMI seems high. Would you like to extend the tenure? "
                    "This will reduce your monthly payment significantly."
                ),
                "suggested_action": "extend_tenure"
            },
            "high_rate": {
                "message": (
                    f"The interest rate of {offer.interest_rate}% is based on your credit score "
                    f"of {offer.credit_score}. This is our standard rate for your profile. "
                    f"You can improve your rate by maintaining a good repayment history!"
                ),
                "suggested_action": None
            },
            "need_more_amount": {
                "message": (
                    "I can help with that! How much additional amount do you need? "
                    "I'll check if we can accommodate it."
                ),
                "suggested_action": "negotiate_amount"
            },
            "need_time_to_think": {
                "message": (
                    f"Of course! Take your time. This offer is valid until "
                    f"{offer.offer_validity.strftime('%B %d, %Y')}. "
                    f"Feel free to reach out when you're ready!"
                ),
                "suggested_action": None
            }
        }
        
        return responses.get(objection_type, {
            "message": "I understand your concern. How can I help address it?",
            "suggested_action": None
        })
    
    def escalate_to_manual_review(self, offer_id: int, reason: str) -> Dict:
        """
        Escalate case to manual/offline review
        
        Args:
            offer_id: Offer ID
            reason: Reason for escalation
        
        Returns:
            Escalation response
        """
        return {
            "status": "escalated",
            "message": (
                "I've escalated your case to our loan specialists for manual review. "
                "They will contact you within 24-48 hours to discuss your application further."
            ),
            "offer_id": offer_id,
            "escalation_reason": reason
        }


# Static responses for Sales Agent
class SalesAgentResponses:
    """
    Static conversational responses for Sales Agent
    """
    
    PRESENTING_OFFER = "Let me present your personalized loan offer!"
    
    INSTANT_APPROVAL_INTRO = "🎉 Fantastic news! You've been instantly approved!"
    
    CONDITIONAL_APPROVAL_INTRO = "✅ Great news! You're eligible for a loan."
    
    ASKING_ACCEPTANCE = "Would you like to accept this offer?"
    
    ASKING_NEGOTIATION = "Is there anything you'd like to adjust in this offer?"
    
    TENURE_SUGGESTION = "If the EMI seems high, I can extend the tenure to make it more affordable."
    
    DOCUMENT_REQUEST = "To proceed, I'll need your latest salary slip. Can you upload it?"
    
    HANDLING_REJECTION = "I understand. Is there anything I can help you with regarding the offer?"
    
    CLOSING_DEAL = "Excellent! Let me prepare your sanction letter."
    
    THANK_YOU = "Thank you for choosing Tata Capital! We're here to help you achieve your goals."


if __name__ == "__main__":
    print("Sales Agent - Ready for testing")
    print("This agent handles offer presentation and negotiation within allowed boundaries")
