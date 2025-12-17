"""
State Manager for Session Management
Handles conversation state and session lifecycle
"""

from typing import Dict, List, Optional
from datetime import datetime
import uuid


class StateManager:
    """
    Manages session state for loan conversations
    Tracks current stage, pending actions, and conversation history
    """
    
    # Valid stages in the loan journey
    VALID_STAGES = [
        "ONBOARDING",
        "VERIFICATION",
        "UNDERWRITING",
        "OFFER_PRESENTATION",
        "NEGOTIATION",
        "COMPLETED",
        "REJECTED"
    ]
    
    def __init__(self):
        """Initialize state manager"""
        pass
    
    @staticmethod
    def generate_session_id() -> str:
        """
        Generate a unique session ID
        
        Returns:
            Unique session ID string
        """
        return f"SESS_{uuid.uuid4().hex[:12].upper()}"
    
    @staticmethod
    def create_session_state(customer_id: Optional[int] = None) -> Dict:
        """
        Create initial session state
        
        Args:
            customer_id: Optional customer ID if already identified
        
        Returns:
            Session state dictionary
        """
        return {
            "session_id": StateManager.generate_session_id(),
            "customer_id": customer_id,
            "current_stage": "ONBOARDING",
            "active_offer_id": None,
            "pending_action": None,
            "conversation_history": [],
            "session_metadata": {},
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat()
        }
    
    @staticmethod
    def add_message(
        conversation_history: List[Dict],
        role: str,
        content: str,
        metadata: Optional[Dict] = None
    ) -> List[Dict]:
        """
        Add a message to conversation history
        
        Args:
            conversation_history: Current conversation history
            role: Message role ('user' or 'agent')
            content: Message content
            metadata: Optional metadata for the message
        
        Returns:
            Updated conversation history
        """
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.utcnow().isoformat(),
            "metadata": metadata or {}
        }
        conversation_history.append(message)
        return conversation_history
    
    @staticmethod
    def update_stage(current_stage: str, new_stage: str) -> str:
        """
        Update session stage with validation
        
        Args:
            current_stage: Current stage
            new_stage: New stage to transition to
        
        Returns:
            New stage if valid, current stage otherwise
        """
        if new_stage not in StateManager.VALID_STAGES:
            print(f"⚠️  Invalid stage: {new_stage}")
            return current_stage
        
        # Validate stage transitions (optional - can add more complex logic)
        return new_stage
    
    @staticmethod
    def set_pending_action(action: str) -> str:
        """
        Set a pending action for the session
        
        Args:
            action: Action description
        
        Returns:
            Action string
        """
        return action
    
    @staticmethod
    def clear_pending_action() -> None:
        """
        Clear pending action
        
        Returns:
            None
        """
        return None
    
    @staticmethod
    def get_stage_description(stage: str) -> str:
        """
        Get human-readable description of a stage
        
        Args:
            stage: Stage name
        
        Returns:
            Stage description
        """
        descriptions = {
            "ONBOARDING": "Initial greeting and customer identification",
            "VERIFICATION": "KYC verification and data collection",
            "UNDERWRITING": "Credit check and loan eligibility assessment",
            "OFFER_PRESENTATION": "Presenting loan offer to customer",
            "NEGOTIATION": "Handling customer requests and negotiations",
            "COMPLETED": "Loan approved and sanction letter generated",
            "REJECTED": "Loan application rejected"
        }
        return descriptions.get(stage, "Unknown stage")
    
    @staticmethod
    def get_next_stage(current_stage: str) -> Optional[str]:
        """
        Get the typical next stage in the workflow
        
        Args:
            current_stage: Current stage
        
        Returns:
            Next stage or None if terminal
        """
        workflow = {
            "ONBOARDING": "VERIFICATION",
            "VERIFICATION": "UNDERWRITING",
            "UNDERWRITING": "OFFER_PRESENTATION",
            "OFFER_PRESENTATION": "NEGOTIATION",
            "NEGOTIATION": "COMPLETED",
            "COMPLETED": None,
            "REJECTED": None
        }
        return workflow.get(current_stage)
    
    @staticmethod
    def is_terminal_stage(stage: str) -> bool:
        """
        Check if stage is terminal (no further progression)
        
        Args:
            stage: Stage name
        
        Returns:
            True if terminal, False otherwise
        """
        return stage in ["COMPLETED", "REJECTED"]
    
    @staticmethod
    def format_conversation_for_display(conversation_history: List[Dict]) -> str:
        """
        Format conversation history for display
        
        Args:
            conversation_history: List of conversation messages
        
        Returns:
            Formatted string
        """
        formatted = []
        for msg in conversation_history:
            role = msg.get("role", "unknown").upper()
            content = msg.get("content", "")
            timestamp = msg.get("timestamp", "")
            formatted.append(f"[{timestamp}] {role}: {content}")
        
        return "\n".join(formatted)


class ConversationContext:
    """
    Helper class to maintain conversation context
    """
    
    @staticmethod
    def extract_phone_number(text: str) -> Optional[str]:
        """
        Extract phone number from user input
        
        Args:
            text: User input text
        
        Returns:
            Phone number if found, None otherwise
        """
        import re
        # Indian phone number patterns
        patterns = [
            r'\+91[\s-]?\d{10}',  # +91 format
            r'91\d{10}',          # 91 format
            r'\d{10}'             # 10 digit format
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                number = match.group()
                # Normalize to +91 format
                number = re.sub(r'[\s-]', '', number)
                if not number.startswith('+'):
                    if number.startswith('91'):
                        number = '+' + number
                    else:
                        number = '+91' + number
                return number
        
        return None
    
    @staticmethod
    def extract_email(text: str) -> Optional[str]:
        """
        Extract email from user input
        
        Args:
            text: User input text
        
        Returns:
            Email if found, None otherwise
        """
        import re
        pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        match = re.search(pattern, text)
        return match.group() if match else None
    
    @staticmethod
    def extract_amount(text: str) -> Optional[int]:
        """
        Extract loan amount from user input
        
        Args:
            text: User input text
        
        Returns:
            Amount in rupees if found, None otherwise
        """
        import re
        if not text:
            return None
        
        # Look for patterns like "2 lakh", "200000", "2L", etc.
        text_lower = text.lower().strip()
        
        # Remove common currency symbols and commas
        text_clean = re.sub(r'[₹,\s]', '', text_lower)
        
        # Check for crore format (e.g., "2 crore", "2 cr")
        crore_match = re.search(r'(\d+(?:\.\d+)?)\s*(?:crore|cr)', text_lower)
        if crore_match:
            try:
                return int(float(crore_match.group(1)) * 10000000)
            except (ValueError, OverflowError):
                return None
        
        # Check for lakh/lac format (e.g., "2 lakh", "2 lac", "2L")
        lakh_match = re.search(r'(\d+(?:\.\d+)?)\s*(?:lakh|lac|l)\b', text_lower)
        if lakh_match:
            try:
                return int(float(lakh_match.group(1)) * 100000)
            except (ValueError, OverflowError):
                return None
        
        # Check for thousand format (e.g., "50 thousand", "50k")
        thousand_match = re.search(r'(\d+(?:\.\d+)?)\s*(?:thousand|k)\b', text_lower)
        if thousand_match:
            try:
                return int(float(thousand_match.group(1)) * 1000)
            except (ValueError, OverflowError):
                return None
        
        # Check for plain numbers (at least 4 digits to avoid matching years, etc.)
        # Also handle numbers with commas
        # First try to find numbers with commas (like 2,00,000)
        comma_number_match = re.search(r'(\d{1,2}(?:,\d{2})*(?:,\d{3})?)', text_lower)
        if comma_number_match:
            try:
                number_str = comma_number_match.group(1).replace(',', '')
                amount = int(float(number_str))
                # Only return if it's a reasonable loan amount (at least 10,000)
                if amount >= 10000:
                    return amount
            except (ValueError, OverflowError):
                pass
        
        # Then try to find plain numbers (4+ digits)
        # Look for numbers that are standalone or followed by common words
        plain_number_match = re.search(r'(\d{4,})', text_clean)
        if plain_number_match:
            try:
                number_str = plain_number_match.group(1)
                amount = int(float(number_str))
                # Only return if it's a reasonable loan amount (at least 10,000)
                if amount >= 10000:
                    return amount
            except (ValueError, OverflowError):
                pass
        
        # Also check the original text for numbers that might have been in context
        # This handles cases like "I want 50000" where the number is part of a sentence
        context_number_match = re.search(r'\b(\d{4,})\b', text_lower)
        if context_number_match:
            try:
                number_str = context_number_match.group(1)
                amount = int(float(number_str))
                # Only return if it's a reasonable loan amount (at least 10,000)
                if amount >= 10000:
                    return amount
            except (ValueError, OverflowError):
                pass
        
        return None


if __name__ == "__main__":
    # Test state manager
    print("State Manager Test")
    print("=" * 50)
    
    # Create session
    session = StateManager.create_session_state()
    print(f"\n✅ Created session: {session['session_id']}")
    print(f"Initial stage: {session['current_stage']}")
    
    # Add messages
    session['conversation_history'] = StateManager.add_message(
        session['conversation_history'],
        "agent",
        "Hello! Welcome to Tata Capital. How can I help you today?"
    )
    
    session['conversation_history'] = StateManager.add_message(
        session['conversation_history'],
        "user",
        "I need a personal loan"
    )
    
    print(f"\n📝 Conversation history:")
    print(StateManager.format_conversation_for_display(session['conversation_history']))
    
    # Test context extraction
    print("\n🔍 Context Extraction Tests:")
    test_text = "My phone is +91 9876543210 and email is john@example.com. I need 2 lakh rupees."
    print(f"Phone: {ConversationContext.extract_phone_number(test_text)}")
    print(f"Email: {ConversationContext.extract_email(test_text)}")
    print(f"Amount: ₹{ConversationContext.extract_amount(test_text):,}")
