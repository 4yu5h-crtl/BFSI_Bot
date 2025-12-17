/**
 * API Service Layer
 * Centralized API communication with the backend
 */

import axios, { AxiosInstance, AxiosError } from 'axios';
import type {
    ChatStartResponse,
    ChatMessageResponse,
    ChatHistoryResponse,
    LoanOffer,
    Customer,
    FileUploadResponse,
    SanctionLetterDetails,
} from '@/types';

// ============================================
// API CONFIGURATION
// ============================================

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

class ApiService {
    private client: AxiosInstance;

    constructor() {
        this.client = axios.create({
            baseURL: API_BASE_URL,
            timeout: 30000,
            headers: {
                'Content-Type': 'application/json',
            },
        });

        // Request interceptor
        this.client.interceptors.request.use(
            (config) => {
                // Add any auth tokens here if needed
                return config;
            },
            (error) => {
                return Promise.reject(error);
            }
        );

        // Response interceptor
        this.client.interceptors.response.use(
            (response) => response,
            (error: any) => {
                // Handle errors globally with detailed logging
                // First, log the raw error to understand its structure
                console.log('[DEBUG] Raw error object:', {
                    hasResponse: !!error.response,
                    hasRequest: !!error.request,
                    hasConfig: !!error.config,
                    errorType: error?.constructor?.name,
                    errorKeys: error ? Object.keys(error) : [],
                });
                
                const errorResponse = error?.response;
                const errorRequest = error?.request;
                const errorConfig = error?.config;
                
                if (errorResponse) {
                    // Server responded with error status
                    const errorData = errorResponse.data;
                    const statusCode = errorResponse.status || 0;
                    const statusText = errorResponse.statusText || 'Unknown';
                    let errorMessage = `Server error (${statusCode})`;
                    
                    // Try to extract error message from various possible formats
                    if (errorData !== null && errorData !== undefined) {
                        if (typeof errorData === 'string') {
                            errorMessage = errorData;
                        } else if (typeof errorData === 'object') {
                            // Check for common error message fields
                            const detail = errorData?.detail;
                            const message = errorData?.message;
                            const errorMsg = errorData?.error;
                            const msg = errorData?.msg;
                            
                            errorMessage = detail || message || errorMsg || msg || errorMessage;
                            
                            // If we still don't have a message and data is not empty, stringify it
                            if (errorMessage === `Server error (${statusCode})`) {
                                const dataKeys = Object.keys(errorData);
                                if (dataKeys.length > 0) {
                                    try {
                                        errorMessage = JSON.stringify(errorData);
                                    } catch (e) {
                                        errorMessage = `Error data has ${dataKeys.length} keys but couldn't be stringified`;
                                    }
                                } else {
                                    errorMessage = 'Empty error response from server';
                                }
                            }
                        }
                    }
                    
                    // Build error info object with all available data
                    const errorInfo: Record<string, any> = {
                        status: statusCode || 'unknown',
                        statusText: statusText,
                        message: errorMessage,
                    };
                    
                    // Add URL and method
                    if (errorConfig) {
                        if (errorConfig.url) errorInfo.url = errorConfig.url;
                        if (errorConfig.method) errorInfo.method = errorConfig.method.toUpperCase();
                        if (errorConfig.baseURL) errorInfo.baseURL = errorConfig.baseURL;
                    }
                    
                    // Add response data - always include it for debugging
                    if (errorData !== null && errorData !== undefined) {
                        if (typeof errorData === 'object') {
                            const keys = Object.keys(errorData);
                            if (keys.length > 0) {
                                errorInfo.data = errorData;
                            } else {
                                errorInfo.data = '(empty object)';
                                errorInfo.dataType = 'empty_object';
                            }
                        } else {
                            errorInfo.data = errorData;
                            errorInfo.dataType = typeof errorData;
                        }
                    } else {
                        errorInfo.data = '(no data)';
                        errorInfo.dataType = 'null_or_undefined';
                    }
                    
                    // Add headers if available
                    if (errorResponse.headers) {
                        errorInfo.hasHeaders = true;
                        // Don't log full headers as they can be large, just indicate they exist
                    }
                    
                    // Log the error info
                    console.error('API Error Response:', JSON.stringify(errorInfo, null, 2));
                    
                    // Also log raw error for debugging
                    try {
                        console.error('[DEBUG] Error response status:', statusCode);
                        console.error('[DEBUG] Error response data:', errorData);
                        console.error('[DEBUG] Error response data type:', typeof errorData);
                        console.error('[DEBUG] Error config URL:', errorConfig?.url);
                    } catch (debugError) {
                        console.error('[DEBUG] Failed to log debug info:', debugError);
                    }
                } else if (errorRequest) {
                    // Request was made but no response received
                    console.error('API Network Error:', {
                        message: 'No response received from server',
                        url: errorConfig?.url,
                        baseURL: errorConfig?.baseURL,
                        error: error.message,
                    });
                } else {
                    // Error in request setup
                    console.error('API Request Error:', {
                        message: error.message,
                        stack: error.stack,
                    });
                }
                return Promise.reject(error);
            }
        );
    }

    // ============================================
    // CHAT ENDPOINTS
    // ============================================

    /**
     * Start a new chat session
     */
    async startChat(): Promise<ChatStartResponse> {
        const response = await this.client.post<ChatStartResponse>('/api/chat/start');
        return response.data;
    }

    /**
     * Send a message in an existing chat session
     */
    async sendMessage(
        sessionId: string,
        message: string,
        metadata?: Record<string, any>
    ): Promise<ChatMessageResponse> {
        const response = await this.client.post<ChatMessageResponse>(
            `/api/chat/message/${sessionId}`,
            { message, metadata }
        );
        return response.data;
    }

    /**
     * Get conversation history for a session
     */
    async getChatHistory(sessionId: string): Promise<ChatHistoryResponse> {
        const response = await this.client.get<ChatHistoryResponse>(
            `/api/chat/history/${sessionId}`
        );
        return response.data;
    }

    /**
     * Get full session details
     */
    async getSession(sessionId: string): Promise<any> {
        const response = await this.client.get(`/api/chat/session/${sessionId}`);
        return response.data;
    }

    // ============================================
    // CUSTOMER ENDPOINTS
    // ============================================

    /**
     * Get customer details
     */
    async getCustomer(customerId: number): Promise<{ status: string; customer: Customer }> {
        const response = await this.client.get(`/api/customer/${customerId}`);
        return response.data;
    }

    // ============================================
    // OFFER ENDPOINTS
    // ============================================

    /**
     * Get offer details
     */
    async getOffer(offerId: number): Promise<{ status: string; offer: LoanOffer }> {
        const response = await this.client.get(`/api/offer/${offerId}`);
        return response.data;
    }

    /**
     * Get all offers for a customer
     */
    async getCustomerOffers(customerId: number): Promise<{ status: string; offers: LoanOffer[] }> {
        const response = await this.client.get(`/api/offers/customer/${customerId}`);
        return response.data;
    }

    // ============================================
    // FILE UPLOAD ENDPOINTS
    // ============================================

    /**
     * Upload salary slip
     */
    async uploadSalarySlip(
        sessionId: string,
        file: File,
        onProgress?: (progress: number) => void
    ): Promise<FileUploadResponse> {
        const formData = new FormData();
        formData.append('file', file);

        const response = await this.client.post<FileUploadResponse>(
            `/api/upload/salary-slip/${sessionId}`,
            formData,
            {
                headers: {
                    'Content-Type': 'multipart/form-data',
                },
                onUploadProgress: (progressEvent) => {
                    if (progressEvent.total && onProgress) {
                        const percentCompleted = Math.round(
                            (progressEvent.loaded * 100) / progressEvent.total
                        );
                        onProgress(percentCompleted);
                    }
                },
            }
        );
        return response.data;
    }

    // ============================================
    // SANCTION LETTER ENDPOINTS
    // ============================================

    /**
     * Generate sanction letter
     */
    async generateSanctionLetter(offerId: number): Promise<SanctionLetterDetails> {
        const response = await this.client.post<SanctionLetterDetails>(
            `/api/sanction/generate/${offerId}`
        );
        return response.data;
    }

    /**
     * Download sanction letter
     */
    async downloadSanctionLetter(letterId: number): Promise<Blob> {
        const response = await this.client.get(`/api/sanction/download/${letterId}`, {
            responseType: 'blob',
        });
        return response.data;
    }

    /**
     * Get download URL for sanction letter
     */
    getSanctionLetterDownloadUrl(letterId: number): string {
        return `${API_BASE_URL}/api/sanction/download/${letterId}`;
    }

    // ============================================
    // HEALTH CHECK
    // ============================================

    /**
     * Check API health
     */
    async healthCheck(): Promise<any> {
        const response = await this.client.get('/health');
        return response.data;
    }
}

// Export singleton instance
export const apiService = new ApiService();

// Export class for testing
export default ApiService;
