# 🏦 BFSI Agentic AI Loan Chatbot

An end-to-end personal loan processing system powered by AI agents for the BFSI sector. Built for the EY Techathon - Tata Capital challenge.

## 📋 Overview

This application simulates a complete personal loan journey from initial conversation to sanction letter generation using a **Master Agent** that orchestrates multiple specialized **Worker AI Agents**.

### Key Features

- ✅ **End-to-End Loan Processing** - Complete journey in a single chat session
- 🤖 **Multi-Agent Architecture** - Master Agent + 4 Worker Agents
- 📊 **Deterministic Underwriting** - Rule-based decisions (no AI hallucinations)
- 💳 **Real-time Credit Checks** - Instant eligibility assessment
- 📄 **Automated Sanction Letters** - PDF generation with download
- 🔒 **Compliance-First** - All business rules enforced programmatically

---

## 🏗️ Architecture

### Agent System

```
┌─────────────────────────────────────────────────────────────┐
│                      MASTER AGENT                            │
│              (Orchestrator & State Manager)                  │
└──────────────┬──────────────────────────────────────────────┘
               │
       ┌───────┴───────┬───────────┬──────────┬────────────┐
       │               │           │          │            │
   ┌───▼───┐     ┌────▼────┐  ┌───▼───┐  ┌───▼────┐  ┌───▼────┐
   │Verify │     │Underwrite│  │ Sales │  │Sanction│  │  File  │
   │Agent  │     │  Agent   │  │ Agent │  │ Letter │  │ Upload │
   └───────┘     └──────────┘  └───────┘  └────────┘  └────────┘
```

### Technology Stack

- **Backend**: FastAPI (Python)
- **Database**: PostgreSQL (Neon DB)
- **ORM**: SQLAlchemy
- **PDF Generation**: ReportLab
- **Frontend**: React (to be built)

---

## 🎯 Agent Roles

### 1. **Master Agent** (Orchestrator)
- Session management
- Workflow orchestration
- Agent routing
- State transitions
- Policy enforcement

### 2. **Verification Agent**
- Customer lookup in CRM
- New customer creation
- KYC data collection
- Data completeness validation

### 3. **Underwriting Agent**
- Credit score retrieval
- Pre-approved limit calculation
- Risk assessment
- Approve/Conditional/Reject decisions

**Hard Rules:**
- Credit score ≥750: limit = (salary × 20) - active_loans
- Credit score 700-749: limit = (salary × 15)
- Credit score <700: Reject
- EMI affordability: (existing_EMI + new_EMI) ≤ 50% income

### 4. **Sales Agent**
- Offer presentation
- Tenure negotiation
- Document requests
- Objection handling

**Forbidden Actions:**
- Cannot approve loans
- Cannot override underwriting
- Cannot change interest rates arbitrarily

### 5. **Sanction Letter Agent**
- PDF generation
- Document storage
- Download link provision

---

## 📊 Database Schema

### Tables

1. **crm_server** - Customer information
2. **credit_bureau** - Credit scores
3. **offer_mart** - Loan offers
4. **sessions** - Conversation state
5. **uploaded_documents** - Document tracking
6. **sanction_letters** - Generated PDFs

---

## 🚀 Getting Started

### Prerequisites

- Python 3.9+
- PostgreSQL database (Neon DB configured)
- pip

### Installation

1. **Clone the repository**
```bash
cd Application
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Initialize database**
```bash
python database.py
```

This will:
- Create all tables
- Seed sample data (5 customers with different credit profiles)

4. **Run the application**
```bash
python main.py
```

Or using uvicorn:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

5. **Access the API**
- API: http://localhost:8000
- Swagger Docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

---

## 📡 API Endpoints

### Chat Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/chat/start` | Start new chat session |
| POST | `/api/chat/message/{session_id}` | Send message |
| GET | `/api/chat/history/{session_id}` | Get conversation history |
| GET | `/api/chat/session/{session_id}` | Get session details |

### Customer Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/customer/{customer_id}` | Get customer details |

### Offer Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/offer/{offer_id}` | Get offer details |
| GET | `/api/offers/customer/{customer_id}` | Get customer offers |

### File Upload Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/upload/salary-slip/{session_id}` | Upload salary slip |

### Sanction Letter Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/sanction/generate/{offer_id}` | Generate sanction letter |
| GET | `/api/sanction/download/{letter_id}` | Download PDF |

### Admin Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/admin/customers` | List all customers |
| GET | `/api/admin/sessions` | List all sessions |

---

## 🧪 Sample Test Scenarios

### Scenario 1: Instant Approval (John Doe)
- **Phone**: +919876543210
- **Credit Score**: 780
- **Salary**: ₹75,000/month
- **Expected**: Instant approval for ₹2,00,000

### Scenario 2: Conditional Approval (Jane Smith)
- **Phone**: +919876543211
- **Credit Score**: 720
- **Salary**: ₹50,000/month
- **Expected**: Conditional approval (salary slip required)

### Scenario 3: Rejection (Bob Wilson)
- **Phone**: +919876543212
- **Credit Score**: 650
- **Expected**: Immediate rejection (score < 700)

### Scenario 4: High-Value Customer (Alice Johnson)
- **Phone**: +919876543213
- **Credit Score**: 810
- **Salary**: ₹1,20,000/month
- **Expected**: High limit approval

### Scenario 5: Borderline Case (Charlie Brown)
- **Phone**: +919876543214
- **Credit Score**: 705
- **Salary**: ₹60,000/month
- **Expected**: Conditional approval

---

## 🔄 User Journey Flow

```
1. ONBOARDING
   ↓ (Provide phone/email)
   
2. VERIFICATION
   ↓ (Complete KYC: name, PAN, address, salary, DOB)
   
3. UNDERWRITING
   ↓ (Credit check + eligibility calculation)
   
4. OFFER PRESENTATION
   ↓ (View loan offer details)
   
5. NEGOTIATION
   ↓ (Accept / Adjust tenure / Request more amount)
   
6. COMPLETED
   ↓ (Sanction letter generated)
```

---

## 📁 Project Structure

```
Application/
├── services/
│   ├── master_agent.py          # Orchestrator
│   ├── verification_agent.py    # KYC & customer management
│   ├── underwriting_agent.py    # Credit checks & offers
│   ├── sales_agent.py           # Negotiation & presentation
│   └── sanction_letter_agent.py # PDF generation
├── utils/
│   ├── emi_calculator.py        # EMI calculations
│   ├── rules_engine.py          # Business rules
│   ├── pdf_generator.py         # PDF creation
│   └── state_manager.py         # Session state
├── uploads/                     # Uploaded documents
├── sanction_letters/            # Generated PDFs
├── database.py                  # Database setup
├── models.py                    # SQLAlchemy models
├── main.py                      # FastAPI application
├── requirements.txt             # Dependencies
└── README.md                    # This file
```

---

## 🔐 Business Rules

### Credit Score Rules
- **≥750**: Premium tier (20x salary limit)
- **700-749**: Standard tier (15x salary limit)
- **<700**: Automatic rejection

### Loan Amount Rules
- **≤ Pre-approved**: Instant approval
- **≤ 2× Pre-approved**: Conditional (salary slip required)
- **> 2× Pre-approved**: Rejection

### Affordability Rule
- **(Existing EMI + New EMI) ≤ 50% of monthly salary**

### Interest Rates
- **≥800**: 9.5% p.a.
- **≥750**: 10.5% p.a.
- **≥700**: 12.0% p.a.

---

## 🎨 Frontend (To Be Built)

The frontend will be a React application with:
- Modern chat interface
- Offer display cards
- File upload component
- Sanction letter download
- Session state visualization

---

## 🚧 Current Status

### ✅ Completed
- [x] Database schema and models
- [x] All 5 agent services
- [x] Utility functions (EMI calculator, rules engine, PDF generator)
- [x] FastAPI backend with all endpoints
- [x] Sample data seeding
- [x] Static response system (no LLM)

### 🔄 In Progress
- [ ] Frontend React application
- [ ] LLM integration (Gemini 2.5 Flash)
- [ ] Enhanced error handling
- [ ] Unit tests

### 📋 Planned
- [ ] Authentication & authorization
- [ ] Rate limiting
- [ ] Logging & monitoring
- [ ] Deployment configuration

---

## 🧪 Testing

### Manual Testing with Swagger UI

1. Go to http://localhost:8000/docs
2. Start a new chat session: `POST /api/chat/start`
3. Copy the `session_id`
4. Send messages: `POST /api/chat/message/{session_id}`
5. Follow the conversation flow

### Example API Call

```bash
# Start session
curl -X POST http://localhost:8000/api/chat/start

# Send message
curl -X POST http://localhost:8000/api/chat/message/SESS_ABC123 \
  -H "Content-Type: application/json" \
  -d '{"message": "+919876543210"}'
```

---

## 📝 Notes

- **No LLM calls**: Currently using static responses for testing
- **Database**: Connected to Neon PostgreSQL
- **PDF Storage**: Local file system (`sanction_letters/` directory)
- **File Uploads**: Local file system (`uploads/` directory)

---
