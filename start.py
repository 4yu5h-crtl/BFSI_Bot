"""
Quick Start Script for BFSI Agentic AI Loan Chatbot
Initializes database and starts the FastAPI server
"""

import sys
import subprocess
import os

def check_dependencies():
    """Check if required packages are installed"""
    print("[CHECK] Checking dependencies...")
    try:
        import fastapi
        import sqlalchemy
        import reportlab
        print("[OK] All dependencies installed")
        return True
    except ImportError as e:
        print(f"[ERROR] Missing dependency: {e}")
        print("\n[INFO] Install dependencies with: pip install -r requirements.txt")
        return False

def initialize_database():
    """Initialize database with tables and sample data"""
    print("\n[DB] Initializing database...")
    try:
        from database import create_tables, seed_database
        create_tables()
        seed_database()
        print("[OK] Database initialized successfully")
        return True
    except Exception as e:
        print(f"[ERROR] Database initialization failed: {e}")
        return False

def start_server():
    """Start the FastAPI server"""
    print("\n[START] Starting FastAPI server...")
    print("[INFO] Server will be available at: http://localhost:8000")
    print("[INFO] API Documentation: http://localhost:8000/docs")
    print("\n[INFO] Press Ctrl+C to stop the server\n")
    
    try:
        import uvicorn
        uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
    except KeyboardInterrupt:
        print("\n\n[INFO] Server stopped")
    except Exception as e:
        print(f"[ERROR] Server failed to start: {e}")

def main():
    """Main entry point"""
    print("=" * 60)
    print("BFSI Agentic AI Loan Chatbot - Quick Start")
    print("=" * 60)
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Initialize database
    if not initialize_database():
        print("\n[WARNING] Database initialization failed")
        response = input("Do you want to continue anyway? (y/n): ")
        if response.lower() != 'y':
            sys.exit(1)
    
    # Start server
    start_server()

if __name__ == "__main__":
    main()
