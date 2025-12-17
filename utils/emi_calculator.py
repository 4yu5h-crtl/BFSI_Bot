"""
EMI Calculator Utility
Calculates Equated Monthly Installment (EMI) for loans
"""

def calculate_emi(principal: int, annual_rate: float, tenure_months: int) -> int:
    """
    Calculate EMI using the standard formula:
    EMI = [P x R x (1+R)^N] / [(1+R)^N-1]
    
    Args:
        principal: Loan amount in rupees
        annual_rate: Annual interest rate (e.g., 10.5 for 10.5%)
        tenure_months: Loan tenure in months
    
    Returns:
        Monthly EMI amount (rounded to nearest rupee)
    """
    if principal <= 0 or tenure_months <= 0:
        return 0
    
    # Convert annual rate to monthly rate
    monthly_rate = annual_rate / (12 * 100)
    
    if monthly_rate == 0:
        # If interest rate is 0, simple division
        return int(principal / tenure_months)
    
    # EMI formula
    emi = principal * monthly_rate * ((1 + monthly_rate) ** tenure_months) / \
          (((1 + monthly_rate) ** tenure_months) - 1)
    
    return int(round(emi))


def calculate_total_interest(principal: int, emi: int, tenure_months: int) -> int:
    """
    Calculate total interest payable over the loan tenure
    
    Args:
        principal: Loan amount
        emi: Monthly EMI
        tenure_months: Loan tenure in months
    
    Returns:
        Total interest amount
    """
    total_payment = emi * tenure_months
    total_interest = total_payment - principal
    return int(total_interest)


def get_interest_rate_by_credit_score(credit_score: int) -> float:
    """
    Determine interest rate based on credit score
    
    Args:
        credit_score: Credit score (0-900)
    
    Returns:
        Annual interest rate
    """
    if credit_score >= 800:
        return 9.5  # Premium rate
    elif credit_score >= 750:
        return 10.5  # Standard rate
    elif credit_score >= 700:
        return 12.0  # Higher rate for medium score
    else:
        return 15.0  # Highest rate (usually rejected)


if __name__ == "__main__":
    # Test cases
    print("EMI Calculator Test Cases")
    print("=" * 50)
    
    test_cases = [
        (200000, 10.5, 24),
        (500000, 10.5, 36),
        (1000000, 9.5, 60),
    ]
    
    for principal, rate, tenure in test_cases:
        emi = calculate_emi(principal, rate, tenure)
        interest = calculate_total_interest(principal, emi, tenure)
        print(f"\nPrincipal: ₹{principal:,}")
        print(f"Rate: {rate}% p.a.")
        print(f"Tenure: {tenure} months")
        print(f"EMI: ₹{emi:,}")
        print(f"Total Interest: ₹{interest:,}")
