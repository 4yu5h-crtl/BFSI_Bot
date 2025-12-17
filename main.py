"""
FastAPI Main Application
BFSI Agentic AI Loan Chatbot - Backend API
"""

from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, Dict, List
from datetime import datetime
import os
import shutil

# Import database and models
from database import get_db, create_tables, seed_database
from models import Customer, OfferMart, SanctionLetter, Session as SessionModel

# Import agents
from services.master_agent import MasterAgent
from services.verification_agent import VerificationAgent
from services.underwriting_agent import UnderwritingAgent
from services.sales_agent import SalesAgent
from services.sanction_letter_agent import SanctionLetterAgent

# Initialize FastAPI app
app = FastAPI(
    title="BFSI Agentic AI Loan Chatbot",
    description="End-to-end personal loan processing system with AI agents",
    version="1.0.0"
)

# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Handle all unhandled exceptions"""
    import traceback
    error_trace = traceback.format_exc()
    print(f"[GLOBAL ERROR] Unhandled exception: {str(exc)}")
    print(f"[GLOBAL ERROR] Traceback: {error_trace}")
    
    if isinstance(exc, HTTPException):
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.detail}
        )
    
    return JSONResponse(
        status_code=500,
        content={"detail": f"Internal server error: {str(exc)}"}
    )

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models for request/response
class ChatStartRequest(BaseModel):
    """Request to start a new chat session"""
    pass

class ChatMessageRequest(BaseModel):
    """Request to send a chat message"""
    message: str
    metadata: Optional[Dict] = None

class ChatResponse(BaseModel):
    """Response from chat"""
    session_id: str
    message: str
    current_stage: str
    status: str
    conversation_history: List[Dict]
    metadata: Optional[Dict] = None

class CustomerResponse(BaseModel):
    """Customer information response"""
    customer_id: int
    name: Optional[str]
    phone: Optional[str]
    email: Optional[str]
    pan: Optional[str]
    salary: Optional[int]
    kyc_complete: bool

class OfferResponse(BaseModel):
    """Loan offer response"""
    offer_id: int
    customer_id: int
    offered_amount: int
    interest_rate: float
    tenure_months: int
    emi_amount: int
    offer_type: str
    status: str


# ========================================
# STARTUP EVENT
# ========================================
@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    print("[STARTUP] Starting BFSI Agentic AI Loan Chatbot...")
    try:
        # Create tables first
        if not create_tables():
            print("[WARNING] Table creation had issues, but continuing...")
        
        # Run migration to ensure all columns exist
        try:
            from migrate_db import migrate_database
            migrate_database()
        except Exception as e:
            print(f"[WARNING] Migration warning: {e}")
        
        # Seed database
        if not seed_database():
            print("[WARNING] Database seeding had issues, but continuing...")
        
        print("[OK] Application ready!")
    except Exception as e:
        print(f"[ERROR] Critical error during startup: {e}")
        import traceback
        traceback.print_exc()
        raise


# ========================================
# HEALTH CHECK
# ========================================
@app.get("/")
async def root():
    """Root endpoint - health check"""
    return {
        "status": "healthy",
        "service": "BFSI Agentic AI Loan Chatbot",
        "version": "1.0.0",
        "timestamp": datetime.utcnow().isoformat()
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "database": "connected",
        "timestamp": datetime.utcnow().isoformat()
    }


# ========================================
# CHAT ENDPOINTS
# ========================================
@app.post("/api/chat/start")
async def start_chat(db: Session = Depends(get_db)):
    """
    Start a new chat session
    
    Returns:
        Session details with greeting message
    """
    try:
        master_agent = MasterAgent(db)
        result = master_agent.start_session()
        
        return {
            "status": "success",
            "session_id": result["session_id"],
            "message": result["message"],
            "current_stage": result["current_stage"],
            "conversation_history": result["conversation_history"]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/chat/message/{session_id}")
async def send_message(
    session_id: str,
    request: ChatMessageRequest,
    db: Session = Depends(get_db)
):
    """
    Send a message in an existing chat session
    
    Args:
        session_id: Session ID
        request: Chat message request
    
    Returns:
        Agent response
    """
    try:
        master_agent = MasterAgent(db)
        result = master_agent.process_message(
            session_id=session_id,
            user_message=request.message,
            metadata=request.metadata
        )
        
        # Check if result contains an error status
        if result and isinstance(result, dict) and result.get("status") == "error":
            error_message = result.get("message", "An error occurred")
            raise HTTPException(status_code=400, detail=error_message)
        
        # Validate result structure
        if not result or not isinstance(result, dict):
            raise HTTPException(status_code=500, detail="Invalid response from agent")
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        print(f"[ERROR] Exception in send_message: {str(e)}")
        print(f"[ERROR] Traceback: {error_trace}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/chat/history/{session_id}")
async def get_chat_history(session_id: str, db: Session = Depends(get_db)):
    """
    Get conversation history for a session
    
    Args:
        session_id: Session ID
    
    Returns:
        Conversation history
    """
    try:
        master_agent = MasterAgent(db)
        session = master_agent.get_session(session_id)
        
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        return {
            "status": "success",
            "session_id": session_id,
            "conversation_history": session["conversation_history"],
            "current_stage": session["current_stage"]
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/chat/session/{session_id}")
async def get_session(session_id: str, db: Session = Depends(get_db)):
    """
    Get full session details
    
    Args:
        session_id: Session ID
    
    Returns:
        Complete session information
    """
    try:
        master_agent = MasterAgent(db)
        session = master_agent.get_session(session_id)
        
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        return {
            "status": "success",
            "session": session
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ========================================
# CUSTOMER ENDPOINTS
# ========================================
@app.get("/api/customer/{customer_id}")
async def get_customer(customer_id: int, db: Session = Depends(get_db)):
    """
    Get customer details
    
    Args:
        customer_id: Customer ID
    
    Returns:
        Customer information
    """
    try:
        verification_agent = VerificationAgent(db)
        customer = db.query(Customer).filter(Customer.customer_id == customer_id).first()
        
        if not customer:
            raise HTTPException(status_code=404, detail="Customer not found")
        
        return {
            "status": "success",
            "customer": verification_agent.get_customer_summary(customer)
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ========================================
# OFFER ENDPOINTS
# ========================================
@app.get("/api/offer/{offer_id}")
async def get_offer(offer_id: int, db: Session = Depends(get_db)):
    """
    Get offer details
    
    Args:
        offer_id: Offer ID
    
    Returns:
        Offer information
    """
    try:
        underwriting_agent = UnderwritingAgent(db)
        offer = db.query(OfferMart).filter(OfferMart.offer_id == offer_id).first()
        
        if not offer:
            raise HTTPException(status_code=404, detail="Offer not found")
        
        return {
            "status": "success",
            "offer": underwriting_agent.get_offer_details(offer)
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/offers/customer/{customer_id}")
async def get_customer_offers(customer_id: int, db: Session = Depends(get_db)):
    """
    Get all offers for a customer
    
    Args:
        customer_id: Customer ID
    
    Returns:
        List of offers
    """
    try:
        underwriting_agent = UnderwritingAgent(db)
        offers = db.query(OfferMart).filter(OfferMart.customer_id == customer_id).all()
        
        return {
            "status": "success",
            "offers": [underwriting_agent.get_offer_details(offer) for offer in offers]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ========================================
# FILE UPLOAD ENDPOINTS
# ========================================
@app.post("/api/upload/salary-slip/{session_id}")
async def upload_salary_slip(
    session_id: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Upload salary slip document
    
    Args:
        session_id: Session ID
        file: Uploaded file
    
    Returns:
        Upload confirmation
    """
    try:
        # Validate file type
        allowed_extensions = [".pdf", ".jpg", ".jpeg", ".png"]
        file_ext = os.path.splitext(file.filename)[1].lower()
        
        if file_ext not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type. Allowed: {', '.join(allowed_extensions)}"
            )
        
        # Create uploads directory if not exists
        upload_dir = "uploads"
        os.makedirs(upload_dir, exist_ok=True)
        
        # Save file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"salary_slip_{session_id}_{timestamp}{file_ext}"
        filepath = os.path.join(upload_dir, filename)
        
        with open(filepath, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Store in database (simplified - you can add UploadedDocument record)
        
        return {
            "status": "success",
            "message": "Salary slip uploaded successfully",
            "filename": filename,
            "filepath": filepath
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ========================================
# SANCTION LETTER ENDPOINTS
# ========================================
@app.post("/api/sanction/generate/{offer_id}")
async def generate_sanction_letter(offer_id: int, db: Session = Depends(get_db)):
    """
    Generate sanction letter for an offer
    
    Args:
        offer_id: Offer ID
    
    Returns:
        Sanction letter details
    """
    try:
        sanction_agent = SanctionLetterAgent(db)
        result = sanction_agent.generate_sanction_letter(offer_id)
        
        if result["status"] == "error":
            raise HTTPException(status_code=400, detail=result["message"])
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/sanction/download/{letter_id}")
async def download_sanction_letter(letter_id: int, db: Session = Depends(get_db)):
    """
    Download sanction letter PDF
    
    Args:
        letter_id: Sanction letter ID
    
    Returns:
        PDF file
    """
    try:
        sanction_agent = SanctionLetterAgent(db)
        letter = sanction_agent.get_sanction_letter(letter_id)
        
        if not letter:
            raise HTTPException(status_code=404, detail="Sanction letter not found")
        
        if not os.path.exists(letter.file_path):
            raise HTTPException(status_code=404, detail="PDF file not found")
        
        return FileResponse(
            path=letter.file_path,
            filename=letter.file_name,
            media_type="application/pdf"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ========================================
# ADMIN/DEBUG ENDPOINTS
# ========================================
@app.get("/api/admin/customers")
async def list_all_customers(db: Session = Depends(get_db)):
    """List all customers (for testing)"""
    try:
        customers = db.query(Customer).all()
        return {
            "status": "success",
            "count": len(customers),
            "customers": [
                {
                    "customer_id": c.customer_id,
                    "name": c.name,
                    "phone": c.phone,
                    "email": c.email,
                    "pan": c.pan
                }
                for c in customers
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/admin/sessions")
async def list_all_sessions(db: Session = Depends(get_db)):
    """List all sessions (for testing)"""
    try:
        sessions = db.query(SessionModel).all()
        return {
            "status": "success",
            "count": len(sessions),
            "sessions": [
                {
                    "session_id": s.session_id,
                    "customer_id": s.customer_id,
                    "current_stage": s.current_stage,
                    "created_at": s.created_at.isoformat() if s.created_at else None
                }
                for s in sessions
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
