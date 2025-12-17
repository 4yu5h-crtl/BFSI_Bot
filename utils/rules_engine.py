"""
Rules Engine for Loan Underwriting
Implements all hard-coded business rules from the system context
"""

from typing import Dict, Tuple


class UnderwritingRules:
    """
    Deterministic underwriting rules - NO AI decision making
    All rules are based on the authoritative system context
    """
    
    # Interest rate tiers
    INTEREST_RATE_PREMIUM = 9.5   # Credit score >= 800
    INTEREST_RATE_STANDARD = 10.5  # Credit score >= 750
    INTEREST_RATE_MEDIUM = 12.0    # Credit score 700-749
    INTEREST_RATE_HIGH = 15.0      # Credit score < 700 (usually rejected)
    
    # Affordability threshold
    MAX_EMI_TO_INCOME_RATIO = 0.50  # 50% of monthly income
    
    @staticmethod
    def calculate_preapproved_limit(
        credit_score: int,
        monthly_salary: int,
        active_loan_balance: int
    ) -> Tuple[int, str]:
        """
        Calculate pre-approved loan limit based on credit score
        
        Rules:
        - Credit score >= 750: limit = (salary × 20) - active_loan_balance
        - Credit score 700-749: limit = (salary × 15)
        - Credit score < 700: REJECT
        
        Args:
            credit_score: Customer's credit score (0-900)
            monthly_salary: Monthly income in rupees
            active_loan_balance: Outstanding loan balance
        
        Returns:
            Tuple of (preapproved_limit, decision_type)
            decision_type: "APPROVED", "CONDITIONAL", "REJECTED"
        """
        if credit_score < 700:
            return 0, "REJECTED"
        
        if credit_score >= 750:
            # High credit score: factor in existing loans
            limit = (monthly_salary * 20) - active_loan_balance
            return max(0, limit), "APPROVED"
        
        # Medium credit score (700-749)
        limit = monthly_salary * 15
        return limit, "CONDITIONAL"
    
    @staticmethod
    def evaluate_loan_request(
        requested_amount: int,
        preapproved_limit: int,
        credit_score: int
    ) -> Dict[str, any]:
        """
        Evaluate if requested amount can be approved
        
        Rules:
        - Requested <= preapproved: Instant approval
        - Requested <= 2× preapproved: Conditional (salary slip required)
        - Requested > 2× preapproved: Reject
        
        Args:
            requested_amount: Amount customer wants to borrow
            preapproved_limit: Pre-calculated limit
            credit_score: Customer's credit score
        
        Returns:
            Dictionary with evaluation results
        """
        if credit_score < 700:
            return {
                "decision": "REJECTED",
                "reason": "Credit score below minimum threshold (700)",
                "offer_type": "REJECTED",
                "requires_documents": False
            }
        
        if requested_amount <= preapproved_limit:
            return {
                "decision": "APPROVED",
                "reason": "Within pre-approved limit",
                "offer_type": "INSTANT_APPROVAL",
                "requires_documents": False,
                "approved_amount": requested_amount
            }
        
        if requested_amount <= (preapproved_limit * 2):
            return {
                "decision": "CONDITIONAL",
                "reason": "Amount exceeds pre-approved limit but within 2x threshold",
                "offer_type": "CONDITIONAL",
                "requires_documents": True,
                "document_required": "SALARY_SLIP",
                "approved_amount": requested_amount
            }
        
        return {
            "decision": "REJECTED",
            "reason": "Requested amount exceeds 2x pre-approved limit",
            "offer_type": "REJECTED",
            "requires_documents": False,
            "max_eligible": preapproved_limit * 2
        }
    
    @staticmethod
    def check_affordability(
        monthly_salary: int,
        existing_emi: int,
        new_emi: int
    ) -> Tuple[bool, str]:
        """
        Check if customer can afford the new loan
        
        Rule: (Existing EMI + New EMI) <= 50% of monthly income
        
        Args:
            monthly_salary: Monthly income
            existing_emi: Current EMI obligations
            new_emi: Proposed new loan EMI
        
        Returns:
            Tuple of (is_affordable, reason)
        """
        total_emi = existing_emi + new_emi
        max_allowed_emi = monthly_salary * UnderwritingRules.MAX_EMI_TO_INCOME_RATIO
        
        if total_emi <= max_allowed_emi:
            utilization = (total_emi / monthly_salary) * 100
            return True, f"Affordable - EMI utilization: {utilization:.1f}%"
        
        utilization = (total_emi / monthly_salary) * 100
        return False, f"Not affordable - EMI utilization: {utilization:.1f}% exceeds 50% limit"
    
    @staticmethod
    def get_interest_rate(credit_score: int) -> float:
        """
        Determine interest rate based on credit score
        
        Args:
            credit_score: Customer's credit score
        
        Returns:
            Annual interest rate
        """
        if credit_score >= 800:
            return UnderwritingRules.INTEREST_RATE_PREMIUM
        elif credit_score >= 750:
            return UnderwritingRules.INTEREST_RATE_STANDARD
        elif credit_score >= 700:
            return UnderwritingRules.INTEREST_RATE_MEDIUM
        else:
            return UnderwritingRules.INTEREST_RATE_HIGH
    
    @staticmethod
    def validate_tenure(tenure_months: int) -> bool:
        """
        Validate loan tenure
        
        Args:
            tenure_months: Requested tenure in months
        
        Returns:
            True if valid, False otherwise
        """
        # Typical personal loan tenure: 12-60 months
        return 12 <= tenure_months <= 60


class SalesNegotiationRules:
    """
    Rules for what Sales Agent can and cannot do
    """
    
    ALLOWED_TENURE_RANGE = (12, 60)  # Min and max tenure in months
    
    @staticmethod
    def can_adjust_tenure(current_tenure: int, requested_tenure: int) -> Tuple[bool, str]:
        """
        Check if tenure adjustment is allowed
        
        Args:
            current_tenure: Current tenure
            requested_tenure: Requested new tenure
        
        Returns:
            Tuple of (is_allowed, reason)
        """
        min_tenure, max_tenure = SalesNegotiationRules.ALLOWED_TENURE_RANGE
        
        if requested_tenure < min_tenure:
            return False, f"Minimum tenure is {min_tenure} months"
        
        if requested_tenure > max_tenure:
            return False, f"Maximum tenure is {max_tenure} months"
        
        return True, "Tenure adjustment allowed"
    
    @staticmethod
    def can_request_documents(offer_type: str) -> bool:
        """
        Check if Sales Agent can request additional documents
        
        Args:
            offer_type: Current offer type
        
        Returns:
            True if documents can be requested
        """
        return offer_type in ["CONDITIONAL", "INSTANT_APPROVAL"]
    
    @staticmethod
    def forbidden_actions() -> list:
        """
        List of actions Sales Agent CANNOT perform
        
        Returns:
            List of forbidden actions
        """
        return [
            "Approve loans",
            "Override underwriting decisions",
            "Change interest rates arbitrarily",
            "Ignore credit score requirements",
            "Offer interest-only periods",
            "Invent new policies or limits"
        ]


if __name__ == "__main__":
    # Test the rules engine
    print("Underwriting Rules Engine - Test Cases")
    print("=" * 60)
    
    # Test Case 1: High credit score
    print("\n📊 Test Case 1: High Credit Score (780)")
    limit, decision = UnderwritingRules.calculate_preapproved_limit(780, 75000, 0)
    print(f"Pre-approved limit: ₹{limit:,}")
    print(f"Decision: {decision}")
    
    # Test Case 2: Medium credit score
    print("\n📊 Test Case 2: Medium Credit Score (720)")
    limit, decision = UnderwritingRules.calculate_preapproved_limit(720, 50000, 100000)
    print(f"Pre-approved limit: ₹{limit:,}")
    print(f"Decision: {decision}")
    
    # Test Case 3: Low credit score
    print("\n📊 Test Case 3: Low Credit Score (650)")
    limit, decision = UnderwritingRules.calculate_preapproved_limit(650, 40000, 0)
    print(f"Pre-approved limit: ₹{limit:,}")
    print(f"Decision: {decision}")
    
    # Test Case 4: Affordability check
    print("\n📊 Test Case 4: Affordability Check")
    affordable, reason = UnderwritingRules.check_affordability(75000, 5000, 20000)
    print(f"Affordable: {affordable}")
    print(f"Reason: {reason}")
