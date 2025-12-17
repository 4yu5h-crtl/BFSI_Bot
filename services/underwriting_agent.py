"""
Underwriting Agent
Handles credit checks, risk assessment, and loan eligibility determination
"""

from sqlalchemy.orm import Session
from models import Customer, CreditBureau, OfferMart
from utils.rules_engine import UnderwritingRules
from utils.emi_calculator import calculate_emi, get_interest_rate_by_credit_score
from typing import Dict, Optional
from datetime import date, timedelta


class UnderwritingAgent:
    """
    Responsible for:
    - Fetching credit score from Credit Bureau
    - Calculating pre-approved loan limit
    - Risk assessment
    - Making approve/conditional/reject decisions
    - Creating offers in Offer Mart
    
    IMPORTANT: All decisions are rule-based and deterministic
    NO AI decision-making allowed
    """
    
    def __init__(self, db: Session):
        """
        Initialize Underwriting Agent
        
        Args:
            db: Database session
        """
        self.db = db
        self.rules = UnderwritingRules()
    
    def fetch_credit_score(self, pan: str) -> Optional[int]:
        """
        Fetch credit score from Credit Bureau
        
        Args:
            pan: PAN number
        
        Returns:
            Credit score (0-900) or None if not found
        """
        credit_record = self.db.query(CreditBureau).filter(CreditBureau.pan == pan).first()
        return credit_record.credit_score if credit_record else None
    
    def get_credit_bureau_details(self, pan: str) -> Optional[Dict]:
        """
        Get full credit bureau details
        
        Args:
            pan: PAN number
        
        Returns:
            Dictionary with credit details or None
        """
        credit_record = self.db.query(CreditBureau).filter(CreditBureau.pan == pan).first()
        
        if not credit_record:
            return None
        
        return {
            "pan": credit_record.pan,
            "credit_score": credit_record.credit_score,
            "delinquencies": credit_record.delinquencies,
            "last_updated": credit_record.last_updated.isoformat() if credit_record.last_updated else None
        }
    
    def calculate_preapproved_limit(
        self,
        customer: Customer,
        credit_score: int
    ) -> Dict:
        """
        Calculate pre-approved loan limit based on rules
        
        Args:
            customer: Customer object
            credit_score: Credit score
        
        Returns:
            Dictionary with limit and decision
        """
        limit, decision_type = self.rules.calculate_preapproved_limit(
            credit_score=credit_score,
            monthly_salary=customer.salary,
            active_loan_balance=customer.active_loan_balance
        )
        
        return {
            "preapproved_limit": limit,
            "decision_type": decision_type,
            "credit_score": credit_score,
            "monthly_salary": customer.salary,
            "active_loan_balance": customer.active_loan_balance,
            "existing_emi": customer.existing_emi
        }
    
    def evaluate_loan_request(
        self,
        customer: Customer,
        requested_amount: int,
        requested_tenure: int = 24
    ) -> Dict:
        """
        Evaluate a loan request and create offer
        
        Args:
            customer: Customer object
            requested_amount: Requested loan amount
            requested_tenure: Requested tenure in months (default 24)
        
        Returns:
            Evaluation result with offer details
        """
        # Fetch credit score
        credit_score = self.fetch_credit_score(customer.pan)
        
        # If credit score not found, create a default entry for new customers
        if credit_score is None:
            # Create default credit bureau entry with baseline score
            from datetime import datetime
            default_credit_record = CreditBureau(
                pan=customer.pan,
                credit_score=750,  # Default baseline score for new customers
                delinquencies=0,
                dob=customer.dob,
                last_updated=datetime.utcnow()
            )
            self.db.add(default_credit_record)
            self.db.commit()
            credit_score = 750
            print(f"✅ Created default credit bureau entry for PAN: {customer.pan} with score: 750")
        
        # Calculate pre-approved limit
        limit_info = self.calculate_preapproved_limit(customer, credit_score)
        preapproved_limit = limit_info["preapproved_limit"]
        
        # Check if credit score is too low
        if credit_score < 700:
            return {
                "status": "rejected",
                "message": f"Unfortunately, your credit score ({credit_score}) is below our minimum requirement of 700.",
                "decision": "REJECTED",
                "credit_score": credit_score,
                "reason": "Credit score below minimum threshold"
            }
        
        # Evaluate request against pre-approved limit
        evaluation = self.rules.evaluate_loan_request(
            requested_amount=requested_amount,
            preapproved_limit=preapproved_limit,
            credit_score=credit_score
        )
        
        # If rejected, return early
        if evaluation["decision"] == "REJECTED":
            return {
                "status": "rejected",
                "message": evaluation["reason"],
                "decision": "REJECTED",
                "credit_score": credit_score,
                "preapproved_limit": preapproved_limit,
                "max_eligible": evaluation.get("max_eligible", preapproved_limit)
            }
        
        # Calculate interest rate
        interest_rate = self.rules.get_interest_rate(credit_score)
        
        # Calculate EMI
        emi = calculate_emi(requested_amount, interest_rate, requested_tenure)
        
        # Check affordability
        affordable, affordability_reason = self.rules.check_affordability(
            monthly_salary=customer.salary,
            existing_emi=customer.existing_emi,
            new_emi=emi
        )
        
        if not affordable:
            return {
                "status": "rejected",
                "message": f"The EMI (₹{emi:,}) is not affordable. {affordability_reason}",
                "decision": "REJECTED",
                "credit_score": credit_score,
                "reason": affordability_reason,
                "calculated_emi": emi
            }
        
        # Create offer
        try:
            offer = self.create_offer(
                customer=customer,
                credit_score=credit_score,
                preapproved_limit=preapproved_limit,
                offered_amount=requested_amount,
                interest_rate=interest_rate,
                tenure_months=requested_tenure,
                emi_amount=emi,
                offer_type=evaluation["offer_type"]
            )
            
            if not offer or not offer.offer_id:
                return {
                    "status": "error",
                    "message": "Failed to create loan offer. Please try again.",
                    "decision": "ERROR"
                }
            
            offer_details = self.get_offer_details(offer)
            
            return {
                "status": "approved" if evaluation["decision"] == "APPROVED" else "conditional",
                "message": evaluation["reason"],
                "decision": evaluation["decision"],
                "offer_type": evaluation["offer_type"],
                "requires_documents": evaluation.get("requires_documents", False),
                "document_required": evaluation.get("document_required"),
                "offer": offer_details,
                "affordability": affordability_reason
            }
        except Exception as e:
            import traceback
            error_trace = traceback.format_exc()
            print(f"[ERROR] Exception in evaluate_loan_request while creating offer: {str(e)}")
            print(f"[ERROR] Traceback: {error_trace}")
            return {
                "status": "error",
                "message": f"Failed to create loan offer: {str(e)}",
                "decision": "ERROR"
            }
    
    def create_offer(
        self,
        customer: Customer,
        credit_score: int,
        preapproved_limit: int,
        offered_amount: int,
        interest_rate: float,
        tenure_months: int,
        emi_amount: int,
        offer_type: str
    ) -> OfferMart:
        """
        Create an offer in the Offer Mart
        
        Args:
            customer: Customer object
            credit_score: Credit score
            preapproved_limit: Pre-approved limit
            offered_amount: Offered loan amount
            interest_rate: Interest rate
            tenure_months: Tenure in months
            emi_amount: Calculated EMI
            offer_type: Type of offer (INSTANT_APPROVAL, CONDITIONAL, etc.)
        
        Returns:
            Created OfferMart object
        """
        try:
            offer = OfferMart(
                customer_id=customer.customer_id,
                pan=customer.pan,
                credit_score=credit_score,
                preapproved_limit=preapproved_limit,
                offered_amount=offered_amount,
                interest_rate=interest_rate,
                tenure_months=tenure_months,
                emi_amount=emi_amount,
                offer_validity=date.today() + timedelta(days=30),
                offer_type=offer_type,
                status='ACTIVE'
            )
            
            self.db.add(offer)
            self.db.commit()
            self.db.refresh(offer)
            
            if not offer.offer_id:
                raise Exception("Offer created but offer_id is None")
            
            return offer
        except Exception as e:
            self.db.rollback()
            import traceback
            error_trace = traceback.format_exc()
            print(f"[ERROR] Exception in create_offer: {str(e)}")
            print(f"[ERROR] Traceback: {error_trace}")
            raise
    
    def get_offer_details(self, offer: OfferMart) -> Dict:
        """
        Get offer details as dictionary
        
        Args:
            offer: OfferMart object
        
        Returns:
            Dictionary with offer details
        """
        return {
            "offer_id": offer.offer_id,
            "customer_id": offer.customer_id,
            "credit_score": offer.credit_score,
            "preapproved_limit": offer.preapproved_limit,
            "offered_amount": offer.offered_amount,
            "interest_rate": offer.interest_rate,
            "tenure_months": offer.tenure_months,
            "emi_amount": offer.emi_amount,
            "offer_validity": offer.offer_validity.isoformat() if offer.offer_validity else None,
            "offer_type": offer.offer_type,
            "status": offer.status
        }
    
    def recalculate_with_updated_salary(
        self,
        offer_id: int,
        new_salary: int
    ) -> Dict:
        """
        Recalculate offer with updated salary (after salary slip upload)
        
        Args:
            offer_id: Existing offer ID
            new_salary: Updated salary amount
        
        Returns:
            Recalculation result
        """
        offer = self.db.query(OfferMart).filter(OfferMart.offer_id == offer_id).first()
        
        if not offer:
            return {"status": "error", "message": "Offer not found"}
        
        customer = self.db.query(Customer).filter(Customer.customer_id == offer.customer_id).first()
        
        # Update customer salary
        customer.salary = new_salary
        self.db.commit()
        
        # Recalculate EMI affordability
        affordable, reason = self.rules.check_affordability(
            monthly_salary=new_salary,
            existing_emi=customer.existing_emi,
            new_emi=offer.emi_amount
        )
        
        if affordable:
            # Update offer to approved
            offer.offer_type = "INSTANT_APPROVAL"
            offer.status = "ACTIVE"
            self.db.commit()
            
            return {
                "status": "approved",
                "message": "Great! With your updated salary, the loan is approved.",
                "offer": self.get_offer_details(offer),
                "affordability": reason
            }
        
        return {
            "status": "rejected",
            "message": f"Unfortunately, even with the updated salary, the EMI is not affordable. {reason}",
            "offer": self.get_offer_details(offer),
            "affordability": reason
        }


# Static responses for Underwriting Agent
class UnderwritingAgentResponses:
    """
    Static conversational responses for Underwriting Agent
    """
    
    CHECKING_ELIGIBILITY = "Let me check your loan eligibility. This will just take a moment..."
    
    FETCHING_CREDIT_SCORE = "Fetching your credit score from the bureau..."
    
    HIGH_CREDIT_SCORE = "Excellent! Your credit score of {score} qualifies you for our best rates."
    
    MEDIUM_CREDIT_SCORE = "Good news! Your credit score of {score} qualifies you for a loan."
    
    LOW_CREDIT_SCORE = "I'm sorry, but your credit score of {score} is below our minimum requirement of 700."
    
    CALCULATING_LIMIT = "Calculating your pre-approved loan limit..."
    
    INSTANT_APPROVAL = "Great news! You're instantly approved for ₹{amount:,} at {rate}% interest for {tenure} months."
    
    CONDITIONAL_APPROVAL = "You can get ₹{amount:,}, but I'll need your latest salary slip to proceed."
    
    REJECTION_AMOUNT = "I'm sorry, but ₹{amount:,} exceeds our maximum limit for your profile."
    
    REJECTION_AFFORDABILITY = "I'm sorry, but the EMI of ₹{emi:,} would exceed 50% of your monthly income."
    
    OFFER_CREATED = "I've created a loan offer for you. Let me share the details."


if __name__ == "__main__":
    print("Underwriting Agent - Ready for testing")
    print("This agent handles credit checks and loan eligibility determination")
