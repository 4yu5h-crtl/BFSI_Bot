/**
 * Utility Functions
 * Helper functions for formatting, validation, and common operations
 */

import { format, formatDistanceToNow } from 'date-fns';
import { type ClassValue, clsx } from 'clsx';

// ============================================
// CLASSNAME UTILITIES
// ============================================

/**
 * Merge class names with Tailwind CSS support
 */
export function cn(...inputs: ClassValue[]) {
    return clsx(inputs);
}

// ============================================
// FORMATTING UTILITIES
// ============================================

/**
 * Format currency in Indian Rupees
 */
export function formatCurrency(amount: number): string {
    return new Intl.NumberFormat('en-IN', {
        style: 'currency',
        currency: 'INR',
        maximumFractionDigits: 0,
    }).format(amount);
}

/**
 * Format number with Indian numbering system
 */
export function formatNumber(num: number): string {
    return new Intl.NumberFormat('en-IN').format(num);
}

/**
 * Format date to readable string
 */
export function formatDate(date: string | Date, formatStr: string = 'PPP'): string {
    const dateObj = typeof date === 'string' ? new Date(date) : date;
    return format(dateObj, formatStr);
}

/**
 * Format date to relative time (e.g., "2 minutes ago")
 */
export function formatRelativeTime(date: string | Date): string {
    const dateObj = typeof date === 'string' ? new Date(date) : date;
    return formatDistanceToNow(dateObj, { addSuffix: true });
}

/**
 * Format phone number
 */
export function formatPhoneNumber(phone: string): string {
    // Remove all non-digit characters
    const cleaned = phone.replace(/\D/g, '');

    // Format as +91 XXXXX XXXXX
    if (cleaned.startsWith('91') && cleaned.length === 12) {
        return `+91 ${cleaned.slice(2, 7)} ${cleaned.slice(7)}`;
    }

    if (cleaned.length === 10) {
        return `+91 ${cleaned.slice(0, 5)} ${cleaned.slice(5)}`;
    }

    return phone;
}

/**
 * Format PAN number
 */
export function formatPAN(pan: string): string {
    return pan.toUpperCase();
}

/**
 * Format percentage
 */
export function formatPercentage(value: number, decimals: number = 1): string {
    return `${value.toFixed(decimals)}%`;
}

// ============================================
// VALIDATION UTILITIES
// ============================================

/**
 * Validate phone number
 */
export function isValidPhone(phone: string): boolean {
    const phoneRegex = /^(\+91|91)?[6-9]\d{9}$/;
    return phoneRegex.test(phone.replace(/\s/g, ''));
}

/**
 * Validate email
 */
export function isValidEmail(email: string): boolean {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
}

/**
 * Validate PAN number
 */
export function isValidPAN(pan: string): boolean {
    const panRegex = /^[A-Z]{5}[0-9]{4}[A-Z]{1}$/;
    return panRegex.test(pan.toUpperCase());
}

/**
 * Validate file type
 */
export function isValidFileType(file: File, allowedTypes: string[]): boolean {
    return allowedTypes.some(type => file.type.includes(type) || file.name.endsWith(type));
}

/**
 * Validate file size (in MB)
 */
export function isValidFileSize(file: File, maxSizeMB: number): boolean {
    const fileSizeMB = file.size / (1024 * 1024);
    return fileSizeMB <= maxSizeMB;
}

// ============================================
// EMI CALCULATION UTILITIES
// ============================================

/**
 * Calculate EMI using standard formula
 * EMI = [P x R x (1+R)^N] / [(1+R)^N-1]
 */
export function calculateEMI(
    principal: number,
    annualRate: number,
    tenureMonths: number
): number {
    if (principal <= 0 || tenureMonths <= 0) return 0;

    const monthlyRate = annualRate / (12 * 100);

    if (monthlyRate === 0) {
        return Math.round(principal / tenureMonths);
    }

    const emi =
        (principal * monthlyRate * Math.pow(1 + monthlyRate, tenureMonths)) /
        (Math.pow(1 + monthlyRate, tenureMonths) - 1);

    return Math.round(emi);
}

/**
 * Calculate total interest
 */
export function calculateTotalInterest(
    principal: number,
    emi: number,
    tenureMonths: number
): number {
    const totalPayment = emi * tenureMonths;
    return totalPayment - principal;
}

/**
 * Calculate total payment
 */
export function calculateTotalPayment(emi: number, tenureMonths: number): number {
    return emi * tenureMonths;
}

// ============================================
// STRING UTILITIES
// ============================================

/**
 * Truncate string with ellipsis
 */
export function truncate(str: string, length: number): string {
    if (str.length <= length) return str;
    return str.slice(0, length) + '...';
}

/**
 * Capitalize first letter
 */
export function capitalize(str: string): string {
    return str.charAt(0).toUpperCase() + str.slice(1).toLowerCase();
}

/**
 * Convert to title case
 */
export function toTitleCase(str: string): string {
    return str
        .toLowerCase()
        .split(' ')
        .map(word => capitalize(word))
        .join(' ');
}

// ============================================
// STAGE UTILITIES
// ============================================

/**
 * Get stage display name
 */
export function getStageDisplayName(stage: string): string {
    const stageNames: Record<string, string> = {
        ONBOARDING: 'Getting Started',
        VERIFICATION: 'Verification',
        UNDERWRITING: 'Credit Check',
        OFFER_PRESENTATION: 'Loan Offer',
        NEGOTIATION: 'Finalizing',
        COMPLETED: 'Approved',
        REJECTED: 'Declined',
    };
    return stageNames[stage] || stage;
}

/**
 * Get stage progress percentage
 */
export function getStageProgress(stage: string): number {
    const stageProgress: Record<string, number> = {
        ONBOARDING: 16,
        VERIFICATION: 33,
        UNDERWRITING: 50,
        OFFER_PRESENTATION: 66,
        NEGOTIATION: 83,
        COMPLETED: 100,
        REJECTED: 100,
    };
    return stageProgress[stage] || 0;
}

/**
 * Get stage color
 */
export function getStageColor(stage: string): string {
    const stageColors: Record<string, string> = {
        ONBOARDING: 'blue',
        VERIFICATION: 'indigo',
        UNDERWRITING: 'purple',
        OFFER_PRESENTATION: 'violet',
        NEGOTIATION: 'fuchsia',
        COMPLETED: 'green',
        REJECTED: 'red',
    };
    return stageColors[stage] || 'gray';
}

// ============================================
// FILE UTILITIES
// ============================================

/**
 * Get file extension
 */
export function getFileExtension(filename: string): string {
    return filename.slice(((filename.lastIndexOf('.') - 1) >>> 0) + 2);
}

/**
 * Format file size
 */
export function formatFileSize(bytes: number): string {
    if (bytes === 0) return '0 Bytes';

    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));

    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

/**
 * Create object URL for file preview
 */
export function createFilePreviewUrl(file: File): string {
    return URL.createObjectURL(file);
}

/**
 * Revoke object URL
 */
export function revokeFilePreviewUrl(url: string): void {
    URL.revokeObjectURL(url);
}

// ============================================
// DOWNLOAD UTILITIES
// ============================================

/**
 * Download file from blob
 */
export function downloadFile(blob: Blob, filename: string): void {
    const url = window.URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    window.URL.revokeObjectURL(url);
}

/**
 * Download file from URL
 */
export function downloadFileFromUrl(url: string, filename: string): void {
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    link.target = '_blank';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
}

// ============================================
// DELAY UTILITY
// ============================================

/**
 * Delay execution
 */
export function delay(ms: number): Promise<void> {
    return new Promise(resolve => setTimeout(resolve, ms));
}

// ============================================
// SCROLL UTILITIES
// ============================================

/**
 * Scroll to bottom of element
 */
export function scrollToBottom(element: HTMLElement, smooth: boolean = true): void {
    element.scrollTo({
        top: element.scrollHeight,
        behavior: smooth ? 'smooth' : 'auto',
    });
}

/**
 * Check if scrolled to bottom
 */
export function isScrolledToBottom(element: HTMLElement, threshold: number = 50): boolean {
    return element.scrollHeight - element.scrollTop - element.clientHeight < threshold;
}
