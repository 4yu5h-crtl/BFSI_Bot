/**
 * Chat Store - Zustand State Management
 * Centralized state management for the chat application
 */

import { create } from 'zustand';
import { devtools } from 'zustand/middleware';
import type {
    SessionState,
    Message,
    LoanOffer,
    Customer,
    SanctionLetterDetails,
    SessionStage,
} from '@/types';
import { apiService } from '@/lib/api';

// ============================================
// STORE INTERFACE
// ============================================

interface ChatStore {
    // Session State
    sessionId: string | null;
    customerId: number | null;
    currentStage: SessionStage;
    conversationHistory: Message[];

    // Active Data
    activeOffer: LoanOffer | null;
    customer: Customer | null;
    sanctionLetter: SanctionLetterDetails | null;

    // UI State
    isLoading: boolean;
    isTyping: boolean;
    error: string | null;

    // Actions
    startSession: () => Promise<void>;
    sendMessage: (message: string, metadata?: Record<string, any>) => Promise<void>;
    setActiveOffer: (offer: LoanOffer | null) => void;
    setCustomer: (customer: Customer | null) => void;
    setSanctionLetter: (letter: SanctionLetterDetails | null) => void;
    setError: (error: string | null) => void;
    resetSession: () => void;
    loadSession: (sessionId: string) => Promise<void>;
}

// ============================================
// INITIAL STATE
// ============================================

const initialState = {
    sessionId: null,
    customerId: null,
    currentStage: 'ONBOARDING' as SessionStage,
    conversationHistory: [],
    activeOffer: null,
    customer: null,
    sanctionLetter: null,
    isLoading: false,
    isTyping: false,
    error: null,
};

// ============================================
// STORE IMPLEMENTATION
// ============================================

export const useChatStore = create<ChatStore>()(
    devtools(
        (set, get) => ({
            ...initialState,

            /**
             * Start a new chat session
             */
            startSession: async () => {
                set({ isLoading: true, error: null });

                try {
                    const response = await apiService.startChat();

                    set({
                        sessionId: response.session_id,
                        currentStage: response.current_stage,
                        conversationHistory: response.conversation_history,
                        isLoading: false,
                    });
                } catch (error: any) {
                    let errorMessage = 'Failed to start session';
                    
                    if (error.response) {
                        const errorData = error.response.data;
                        if (typeof errorData === 'object' && errorData !== null) {
                            errorMessage = errorData.detail || errorData.message || errorMessage;
                        } else if (typeof errorData === 'string') {
                            errorMessage = errorData;
                        }
                    } else if (error.request) {
                        errorMessage = 'Network error: Unable to reach the server. Please check your connection.';
                    } else {
                        errorMessage = error.message || errorMessage;
                    }
                    
                    set({
                        error: errorMessage,
                        isLoading: false,
                    });
                    throw error;
                }
            },

            /**
             * Send a message in the current session
             */
            sendMessage: async (message: string, metadata?: Record<string, any>) => {
                const { sessionId } = get();

                if (!sessionId) {
                    set({ error: 'No active session' });
                    return;
                }

                // Add user message to history immediately
                const userMessage: Message = {
                    role: 'user',
                    content: message,
                    timestamp: new Date().toISOString(),
                    metadata,
                };

                set((state) => ({
                    conversationHistory: [...state.conversationHistory, userMessage],
                    isTyping: true,
                    error: null,
                }));

                try {
                    const response = await apiService.sendMessage(sessionId, message, metadata);

                    // Update state with response
                    set({
                        currentStage: response.current_stage,
                        conversationHistory: response.conversation_history,
                        isTyping: false,
                    });

                    // Handle metadata (offer, customer, sanction letter)
                    if (response.metadata) {
                        if (response.metadata.offer) {
                            set({ activeOffer: response.metadata.offer });
                        }
                        if (response.metadata.customer) {
                            set({ customer: response.metadata.customer });
                        }
                        if (response.metadata.sanction_letter) {
                            set({ sanctionLetter: response.metadata.sanction_letter });
                        }
                    }
                } catch (error: any) {
                    let errorMessage = 'Failed to send message';
                    
                    if (error.response) {
                        // Server responded with error
                        const errorData = error.response.data;
                        if (typeof errorData === 'object' && errorData !== null) {
                            errorMessage = errorData.detail || errorData.message || errorMessage;
                        } else if (typeof errorData === 'string') {
                            errorMessage = errorData;
                        }
                    } else if (error.request) {
                        // Network error
                        errorMessage = 'Network error: Unable to reach the server. Please check your connection.';
                    } else {
                        // Other error
                        errorMessage = error.message || errorMessage;
                    }
                    
                    set({
                        error: errorMessage,
                        isTyping: false,
                    });
                    throw error;
                }
            },

            /**
             * Set active loan offer
             */
            setActiveOffer: (offer) => {
                set({ activeOffer: offer });
            },

            /**
             * Set customer data
             */
            setCustomer: (customer) => {
                set({ customer });
                if (customer) {
                    set({ customerId: customer.customer_id });
                }
            },

            /**
             * Set sanction letter
             */
            setSanctionLetter: (letter) => {
                set({ sanctionLetter: letter });
            },

            /**
             * Set error message
             */
            setError: (error) => {
                set({ error });
            },

            /**
             * Reset session to initial state
             */
            resetSession: () => {
                set(initialState);
            },

            /**
             * Load an existing session
             */
            loadSession: async (sessionId: string) => {
                set({ isLoading: true, error: null });

                try {
                    const response = await apiService.getChatHistory(sessionId);

                    set({
                        sessionId: response.session_id,
                        currentStage: response.current_stage,
                        conversationHistory: response.conversation_history,
                        isLoading: false,
                    });
                } catch (error: any) {
                    let errorMessage = 'Failed to load session';
                    
                    if (error.response) {
                        const errorData = error.response.data;
                        if (typeof errorData === 'object' && errorData !== null) {
                            errorMessage = errorData.detail || errorData.message || errorMessage;
                        } else if (typeof errorData === 'string') {
                            errorMessage = errorData;
                        }
                    } else if (error.request) {
                        errorMessage = 'Network error: Unable to reach the server. Please check your connection.';
                    } else {
                        errorMessage = error.message || errorMessage;
                    }
                    
                    set({
                        error: errorMessage,
                        isLoading: false,
                    });
                    throw error;
                }
            },
        }),
        { name: 'ChatStore' }
    )
);

// ============================================
// SELECTORS (for optimized re-renders)
// ============================================

export const selectSessionId = (state: ChatStore) => state.sessionId;
export const selectCurrentStage = (state: ChatStore) => state.currentStage;
export const selectConversationHistory = (state: ChatStore) => state.conversationHistory;
export const selectActiveOffer = (state: ChatStore) => state.activeOffer;
export const selectCustomer = (state: ChatStore) => state.customer;
export const selectSanctionLetter = (state: ChatStore) => state.sanctionLetter;
export const selectIsLoading = (state: ChatStore) => state.isLoading;
export const selectIsTyping = (state: ChatStore) => state.isTyping;
export const selectError = (state: ChatStore) => state.error;
