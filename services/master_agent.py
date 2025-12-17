"""
Master Agent (Orchestrator)
Coordinates all worker agents and manages the conversation flow
"""

from sqlalchemy.orm import Session
from models import Session as SessionModel, Customer, OfferMart
from services.verification_agent import VerificationAgent, VerificationAgentResponses
from services.underwriting_agent import UnderwritingAgent, UnderwritingAgentResponses
from services.sales_agent import SalesAgent, SalesAgentResponses
from services.sanction_letter_agent import SanctionLetterAgent, SanctionLetterAgentResponses
from utils.state_manager import StateManager, ConversationContext
from typing import Dict, Optional
from datetime import datetime
import json


class MasterAgent:
    """
    Master Agent - Orchestrates the entire loan journey
    
    Responsibilities:
    - Session management
    - Workflow orchestration
    - Agent routing
    - State transitions
    - Policy enforcement
    
    Does NOT:
    - Approve loans
    - Perform underwriting
    - Negotiate terms directly
    """
    
    def __init__(self, db: Session):
        """
        Initialize Master Agent with all worker agents
        
        Args:
            db: Database session
        """
        self.db = db
        self.verification_agent = VerificationAgent(db)
        self.underwriting_agent = UnderwritingAgent(db)
        self.sales_agent = SalesAgent(db)
        self.sanction_letter_agent = SanctionLetterAgent(db)
        self.state_manager = StateManager()
        self.responses = VerificationAgentResponses()
    
    def start_session(self) -> Dict:
        """
        Start a new conversation session
        
        Returns:
            Session details with greeting
        """
        # Create new session
        session_id = self.state_manager.generate_session_id()
        
        session = SessionModel(
            session_id=session_id,
            current_stage="ONBOARDING",
            conversation_history=[]
        )
        
        self.db.add(session)
        self.db.commit()
        self.db.refresh(session)
        
        # Add greeting message
        greeting = (
            "👋 Hello! Welcome to Tata Capital.\n\n"
            "I'm your AI loan assistant, and I'm here to help you get a personal loan "
            "quickly and easily. I can process your application end-to-end in just a few minutes!\n\n"
            "To get started, please provide your phone number or email address."
        )
        
        conversation_history = self.state_manager.add_message(
            [],
            "agent",
            greeting
        )
        
        session.conversation_history = conversation_history
        self.db.commit()
        
        return {
            "session_id": session_id,
            "message": greeting,
            "current_stage": "ONBOARDING",
            "conversation_history": conversation_history
        }
    
    def process_message(self, session_id: str, user_message: str, metadata: Optional[Dict] = None) -> Dict:
        """
        Process user message and route to appropriate agent
        
        Args:
            session_id: Session ID
            user_message: User's message
            metadata: Optional metadata (e.g., uploaded files)
        
        Returns:
            Agent response
        """
        # Fetch session
        session = self.db.query(SessionModel).filter(SessionModel.session_id == session_id).first()
        
        if not session:
            return {
                "status": "error",
                "message": "Session not found. Please start a new conversation."
            }
        
        # Add user message to history
        conversation_history = session.conversation_history or []
        conversation_history = self.state_manager.add_message(
            conversation_history,
            "user",
            user_message,
            metadata
        )
        session.conversation_history = conversation_history
        self.db.commit()
        
        # Route based on current stage
        current_stage = session.current_stage
        
        if current_stage == "ONBOARDING":
            response = self._handle_onboarding(session, user_message)
        elif current_stage == "VERIFICATION":
            response = self._handle_verification(session, user_message)
        elif current_stage == "UNDERWRITING":
            response = self._handle_underwriting(session, user_message)
        elif current_stage == "OFFER_PRESENTATION":
            response = self._handle_offer_presentation(session, user_message)
        elif current_stage == "NEGOTIATION":
            response = self._handle_negotiation(session, user_message, metadata)
        elif current_stage == "COMPLETED":
            response = self._handle_completed(session)
        elif current_stage == "REJECTED":
            response = self._handle_rejected(session)
        else:
            response = {
                "status": "error",
                "message": "Invalid session stage"
            }
        
        # Add agent response to history
        conversation_history = self.state_manager.add_message(
            conversation_history,
            "agent",
            response.get("message", ""),
            response.get("metadata", {})
        )
        session.conversation_history = conversation_history
        session.updated_at = datetime.utcnow()
        self.db.commit()
        
        response["session_id"] = session_id
        response["current_stage"] = session.current_stage
        response["conversation_history"] = conversation_history
        
        return response
    
    def _handle_onboarding(self, session: SessionModel, user_message: str) -> Dict:
        """Handle onboarding stage - collect phone/email"""
        # Try to extract phone or email
        phone = ConversationContext.extract_phone_number(user_message)
        email = ConversationContext.extract_email(user_message)
        
        if not phone and not email:
            return {
                "status": "awaiting_input",
                "message": "I need your phone number or email to proceed. Please provide one of them."
            }
        
        # Look up customer
        customer = None
        if phone:
            customer = self.verification_agent.lookup_customer_by_phone(phone)
        elif email:
            customer = self.verification_agent.lookup_customer_by_email(email)
        
        if customer:
            # Existing customer
            session.customer_id = customer.customer_id
            session.current_stage = "VERIFICATION"
            self.db.commit()
            
            return {
                "status": "customer_found",
                "message": f"Welcome back, {customer.name}! Let me verify your details.",
                "customer_id": customer.customer_id
            }
        else:
            # New customer - create profile
            customer = self.verification_agent.create_new_customer(
                phone=phone or "",
                email=email
            )
            session.customer_id = customer.customer_id
            session.current_stage = "VERIFICATION"
            self.db.commit()
            
            return {
                "status": "customer_created",
                "message": "Welcome to Tata Capital! I've created your profile. Let's collect some details.\n\nWhat is your full name?",
                "customer_id": customer.customer_id
            }
    
    def _handle_verification(self, session: SessionModel, user_message: str) -> Dict:
        """Handle verification stage - collect KYC data"""
        customer = self.db.query(Customer).filter(Customer.customer_id == session.customer_id).first()
        
        if not customer:
            return {"status": "error", "message": "Customer not found"}
        
        # Check what's missing
        is_complete, missing_fields = self.verification_agent.check_kyc_completeness(customer)
        
        if is_complete:
            # Move to underwriting
            session.current_stage = "UNDERWRITING"
            self.db.commit()
            return self._handle_underwriting(session, user_message)
        
        # Collect missing fields one by one
        if 'name' in missing_fields:
            self.verification_agent.update_customer_kyc(customer.customer_id, name=user_message)
            is_complete, missing_fields = self.verification_agent.check_kyc_completeness(customer)
            if 'pan' in missing_fields:
                return {
                    "status": "collecting_kyc",
                    "message": f"Thank you, {user_message}! Now, what is your PAN number? (Format: ABCDE1234F)"
                }
        
        elif 'pan' in missing_fields:
            pan = user_message.upper().strip()
            self.verification_agent.update_customer_kyc(customer.customer_id, pan=pan)
            is_complete, missing_fields = self.verification_agent.check_kyc_completeness(customer)
            if 'address' in missing_fields:
                return {
                    "status": "collecting_kyc",
                    "message": "Great! What is your current residential address?"
                }
        
        elif 'address' in missing_fields:
            self.verification_agent.update_customer_kyc(customer.customer_id, address=user_message)
            is_complete, missing_fields = self.verification_agent.check_kyc_completeness(customer)
            if 'salary' in missing_fields:
                return {
                    "status": "collecting_kyc",
                    "message": "Perfect! What is your monthly salary in rupees?"
                }
        
        elif 'salary' in missing_fields:
            salary = ConversationContext.extract_amount(user_message)
            if salary:
                self.verification_agent.update_customer_kyc(customer.customer_id, salary=salary)
                is_complete, missing_fields = self.verification_agent.check_kyc_completeness(customer)
                if 'dob' in missing_fields:
                    return {
                        "status": "collecting_kyc",
                        "message": "Excellent! Finally, what is your date of birth? (Format: DD/MM/YYYY)"
                    }
            else:
                return {
                    "status": "awaiting_input",
                    "message": "I couldn't understand the amount. Please provide your monthly salary in rupees (e.g., 50000)."
                }
        
        elif 'dob' in missing_fields:
            # Parse DOB (simplified - you can add better parsing)
            from datetime import datetime
            try:
                dob = datetime.strptime(user_message.strip(), "%d/%m/%Y").date()
                self.verification_agent.update_customer_kyc(customer.customer_id, dob=dob)
            except:
                return {
                    "status": "awaiting_input",
                    "message": "Invalid date format. Please provide your date of birth in DD/MM/YYYY format (e.g., 15/05/1990)."
                }
        
        # Check if complete now
        is_complete, missing_fields = self.verification_agent.check_kyc_completeness(customer)
        
        if is_complete:
            session.current_stage = "UNDERWRITING"
            self.db.commit()
            return {
                "status": "kyc_complete",
                "message": "Perfect! Your profile is complete. Let me check your loan eligibility now..."
            }
        
        return {
            "status": "collecting_kyc",
            "message": "Please provide the required information."
        }
    
    def _handle_underwriting(self, session: SessionModel, user_message: str) -> Dict:
        """Handle underwriting stage - credit check and offer creation"""
        customer = self.db.query(Customer).filter(Customer.customer_id == session.customer_id).first()
        
        if not customer:
            return {
                "status": "error",
                "message": "Customer not found. Please start a new conversation."
            }
        
        # Extract requested amount
        requested_amount = ConversationContext.extract_amount(user_message)
        
        # Debug logging
        print(f"[DEBUG] User message: '{user_message}'")
        print(f"[DEBUG] Extracted amount: {requested_amount}")
        
        if not requested_amount:
            # Check if user is trying to provide amount but extraction failed
            # Look for common patterns that might have been missed
            import re
            text_lower = user_message.lower().strip()
            
            # Check if message contains any numbers at all
            has_numbers = bool(re.search(r'\d', user_message))
            
            if has_numbers:
                # User provided numbers but extraction failed - give helpful message
                return {
                    "status": "awaiting_amount",
                    "message": "I see you mentioned a number, but I couldn't understand the amount format. Please provide the loan amount clearly, for example:\n- '2 lakh' or '2L'\n- '200000' or '2,00,000'\n- '50 thousand' or '50k'\n\nHow much loan amount do you need?"
                }
            else:
                # Ask for amount
                return {
                    "status": "awaiting_amount",
                    "message": "How much loan amount do you need? Please provide the amount, for example:\n- '2 lakh' or '2L'\n- '200000' or '2,00,000'\n- '50 thousand' or '50k'"
                }
        
        try:
            # Perform underwriting
            result = self.underwriting_agent.evaluate_loan_request(
                customer=customer,
                requested_amount=requested_amount,
                requested_tenure=24  # Default tenure
            )
            
            # Check if result is valid
            if not result or not isinstance(result, dict):
                # Don't change stage - let user try again
                return {
                    "status": "error",
                    "message": "An error occurred during loan evaluation. Please try providing the loan amount again (e.g., '2 lakh' or '200000')."
                }
            
            # Handle rejected cases
            if result.get("decision") == "REJECTED":
                session.current_stage = "REJECTED"
                self.db.commit()
                return {
                    "status": "rejected",
                    "message": result.get("message", "Your loan request has been rejected."),
                    "reason": result.get("reason")
                }
            
            # Handle error status from result
            if result.get("status") == "error":
                # Don't change stage - let user try again
                return {
                    "status": "error",
                    "message": result.get("message", "An error occurred. Please try providing the loan amount again (e.g., '2 lakh' or '200000').")
                }
            
            # Check if offer exists in result
            if "offer" not in result or not result["offer"]:
                # Don't change stage - let user try again with different amount
                return {
                    "status": "error",
                    "message": f"Failed to create loan offer for ₹{requested_amount:,}. Please try a different amount (e.g., '1 lakh' or '150000')."
                }
            
            # Store offer ID in session
            offer_id = result["offer"].get("offer_id")
            if not offer_id:
                # Don't change stage - let user try again
                return {
                    "status": "error",
                    "message": f"Invalid offer created for ₹{requested_amount:,}. Please try providing the amount again (e.g., '2 lakh' or '200000')."
                }
            
            session.active_offer_id = offer_id
            session.current_stage = "OFFER_PRESENTATION"
            self.db.commit()
            
            return {
                "status": "offer_created",
                "message": "Great news! I've created a loan offer for you. Let me present the details...",
                "offer": result["offer"]
            }
            
        except Exception as e:
            import traceback
            error_trace = traceback.format_exc()
            print(f"[ERROR] Exception in _handle_underwriting: {str(e)}")
            print(f"[ERROR] Traceback: {error_trace}")
            return {
                "status": "error",
                "message": f"An error occurred while processing your loan request: {str(e)}"
            }
    
    def _handle_offer_presentation(self, session: SessionModel, user_message: str) -> Dict:
        """Handle offer presentation stage"""
        offer = self.db.query(OfferMart).filter(OfferMart.offer_id == session.active_offer_id).first()
        
        if not offer:
            return {"status": "error", "message": "Offer not found"}
        
        # Present offer
        presentation = self.sales_agent.present_offer(offer)
        session.current_stage = "NEGOTIATION"
        self.db.commit()
        
        return presentation
    
    def _handle_negotiation(self, session: SessionModel, user_message: str, metadata: Optional[Dict]) -> Dict:
        """Handle negotiation stage"""
        user_message_lower = user_message.lower()
        
        # Check for acceptance
        if any(word in user_message_lower for word in ["accept", "yes", "proceed", "agree", "ok"]):
            # Generate sanction letter
            result = self.sanction_letter_agent.generate_sanction_letter(session.active_offer_id)
            session.current_stage = "COMPLETED"
            self.db.commit()
            return result
        
        # Check for rejection
        if any(word in user_message_lower for word in ["reject", "no", "cancel", "not interested"]):
            session.current_stage = "REJECTED"
            self.db.commit()
            return {
                "status": "rejected",
                "message": "I understand. Thank you for your time. Feel free to reach out if you change your mind!"
            }
        
        # Check for negotiation requests
        if any(word in user_message_lower for word in ["tenure", "emi", "monthly", "reduce"]):
            # Handle tenure negotiation
            return {
                "status": "negotiating",
                "message": "I can help adjust the tenure to reduce your EMI. What tenure would you prefer? (12-60 months)"
            }
        
        if any(word in user_message_lower for word in ["amount", "more", "increase", "higher"]):
            # Handle amount negotiation
            return {
                "status": "negotiating",
                "message": "I can check if we can increase the amount. How much do you need in total?"
            }
        
        return {
            "status": "awaiting_decision",
            "message": "Would you like to accept this offer, or would you like to negotiate the terms?"
        }
    
    def _handle_completed(self, session: SessionModel) -> Dict:
        """Handle completed stage"""
        return {
            "status": "completed",
            "message": "Your loan has been approved and the sanction letter has been generated. Is there anything else I can help you with?"
        }
    
    def _handle_rejected(self, session: SessionModel) -> Dict:
        """Handle rejected stage"""
        return {
            "status": "rejected",
            "message": "This application has been closed. You can start a new application anytime!"
        }
    
    def get_session(self, session_id: str) -> Optional[Dict]:
        """
        Get session details
        
        Args:
            session_id: Session ID
        
        Returns:
            Session details or None
        """
        session = self.db.query(SessionModel).filter(SessionModel.session_id == session_id).first()
        
        if not session:
            return None
        
        return {
            "session_id": session.session_id,
            "customer_id": session.customer_id,
            "current_stage": session.current_stage,
            "active_offer_id": session.active_offer_id,
            "pending_action": session.pending_action,
            "conversation_history": session.conversation_history,
            "created_at": session.created_at.isoformat() if session.created_at else None,
            "updated_at": session.updated_at.isoformat() if session.updated_at else None
        }


if __name__ == "__main__":
    print("Master Agent - Ready for testing")
    print("This is the main orchestrator for the loan journey")
