/**
 * TypeScript Type Definitions
 * Centralized type definitions for the entire application
 */

// ============================================
// MESSAGE TYPES
// ============================================

export interface Message {
    role: 'user' | 'agent';
    content: string;
    timestamp: string;
    metadata?: Record<string, any>;
}

export interface ConversationHistory extends Array<Message> { }

// ============================================
// SESSION TYPES
// ============================================

export type SessionStage =
    | 'ONBOARDING'
    | 'VERIFICATION'
    | 'UNDERWRITING'
    | 'OFFER_PRESENTATION'
    | 'NEGOTIATION'
    | 'COMPLETED'
    | 'REJECTED';

export interface SessionState {
    session_id: string;
    customer_id: number | null;
    current_stage: SessionStage;
    active_offer_id: number | null;
    pending_action: string | null;
    conversation_history: ConversationHistory;
    session_metadata?: Record<string, any>;
    created_at?: string;
    updated_at?: string;
}

// ============================================
// CUSTOMER TYPES
// ============================================

export interface Customer {
    customer_id: number;
    name: string | null;
    phone: string | null;
    email: string | null;
    pan: string | null;
    salary: number | null;
    address: string | null;
    active_loan_balance: number;
    existing_emi: number;
    dob: string | null;
    kyc_complete: boolean;
    missing_fields?: string[];
}

// ============================================
// OFFER TYPES
// ============================================

export type OfferType =
    | 'INSTANT_APPROVAL'
    | 'CONDITIONAL'
    | 'REJECTED'
    | 'APPROVED';

export type OfferStatus = 'ACTIVE' | 'EXPIRED' | 'ACCEPTED' | 'REJECTED';

export interface LoanOffer {
    offer_id: number;
    customer_id: number;
    credit_score: number;
    preapproved_limit: number;
    offered_amount: number;
    interest_rate: number;
    tenure_months: number;
    emi_amount: number;
    offer_validity: string;
    offer_type: OfferType;
    status: OfferStatus;
    created_at?: string;
}

// ============================================
// SANCTION LETTER TYPES
// ============================================

export interface SanctionLetter {
    letter_id: number;
    offer_id: number;
    customer_id: number;
    file_name: string;
    file_path: string;
    generated_at: string;
}

export interface SanctionLetterDetails {
    status: string;
    message: string;
    letter_details: {
        letter_id: number;
        file_name: string;
        file_path: string;
        generated_at: string;
    };
    download_link: string;
    offer_summary: {
        amount: number;
        rate: number;
        tenure: number;
        emi: number;
    };
}

// ============================================
// API RESPONSE TYPES
// ============================================

export interface ApiResponse<T = any> {
    status: string;
    message?: string;
    data?: T;
    error?: string;
}

export interface ChatStartResponse {
    status: string;
    session_id: string;
    message: string;
    current_stage: SessionStage;
    conversation_history: ConversationHistory;
}

export interface ChatMessageResponse {
    session_id: string;
    message: string;
    current_stage: SessionStage;
    status: string;
    conversation_history: ConversationHistory;
    metadata?: {
        offer?: LoanOffer;
        customer?: Customer;
        sanction_letter?: SanctionLetterDetails;
    };
}

export interface ChatHistoryResponse {
    status: string;
    session_id: string;
    conversation_history: ConversationHistory;
    current_stage: SessionStage;
}

// ============================================
// FILE UPLOAD TYPES
// ============================================

export interface UploadedFile {
    file: File;
    preview?: string;
    progress: number;
    status: 'pending' | 'uploading' | 'success' | 'error';
    error?: string;
}

export interface FileUploadResponse {
    status: string;
    message: string;
    filename: string;
    filepath: string;
}

// ============================================
// UI STATE TYPES
// ============================================

export interface UIState {
    isLoading: boolean;
    isTyping: boolean;
    error: string | null;
    showOfferCard: boolean;
    showFileUpload: boolean;
    showSanctionLetter: boolean;
}

// ============================================
// FORM TYPES
// ============================================

export interface ChatInputState {
    message: string;
    isSubmitting: boolean;
}

export interface TenureAdjustment {
    currentTenure: number;
    requestedTenure: number;
    newEmi: number;
}

// ============================================
// UTILITY TYPES
// ============================================

export type Nullable<T> = T | null;
export type Optional<T> = T | undefined;
export type AsyncData<T> = {
    data: T | null;
    loading: boolean;
    error: Error | null;
};
