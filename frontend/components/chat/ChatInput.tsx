'use client';

/**
 * Chat Input Component
 * Input field for user messages with send button
 */

import React, { useState, useRef, KeyboardEvent } from 'react';
import { Send, Paperclip } from 'lucide-react';
import { cn } from '@/utils/helpers';

interface ChatInputProps {
    onSendMessage: (message: string) => void;
    onFileUpload?: () => void;
    disabled?: boolean;
    placeholder?: string;
    showFileUpload?: boolean;
}

export function ChatInput({
    onSendMessage,
    onFileUpload,
    disabled = false,
    placeholder = 'Type your message...',
    showFileUpload = false,
}: ChatInputProps) {
    const [message, setMessage] = useState('');
    const textareaRef = useRef<HTMLTextAreaElement>(null);

    const handleSubmit = () => {
        const trimmedMessage = message.trim();
        if (trimmedMessage && !disabled) {
            onSendMessage(trimmedMessage);
            setMessage('');

            // Reset textarea height
            if (textareaRef.current) {
                textareaRef.current.style.height = 'auto';
            }
        }
    };

    const handleKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            handleSubmit();
        }
    };

    const handleChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
        setMessage(e.target.value);

        // Auto-resize textarea
        if (textareaRef.current) {
            textareaRef.current.style.height = 'auto';
            textareaRef.current.style.height = `${Math.min(textareaRef.current.scrollHeight, 120)}px`;
        }
    };

    return (
        <div className="border-t border-gray-200 bg-white p-4">
            <div className="max-w-4xl mx-auto">
                <div className="flex items-end gap-2">
                    {/* File Upload Button */}
                    {showFileUpload && onFileUpload && (
                        <button
                            type="button"
                            onClick={onFileUpload}
                            disabled={disabled}
                            className={cn(
                                'flex-shrink-0 p-3 rounded-lg transition-colors',
                                'hover:bg-gray-100 active:bg-gray-200',
                                'disabled:opacity-50 disabled:cursor-not-allowed'
                            )}
                            aria-label="Upload file"
                        >
                            <Paperclip className="w-5 h-5 text-gray-600" />
                        </button>
                    )}

                    {/* Text Input */}
                    <div className="flex-1 relative">
                        <textarea
                            ref={textareaRef}
                            value={message}
                            onChange={handleChange}
                            onKeyDown={handleKeyDown}
                            disabled={disabled}
                            placeholder={placeholder}
                            rows={1}
                            className={cn(
                                'w-full px-4 py-3 pr-12 rounded-lg resize-none',
                                'border border-gray-300 focus:border-blue-500 focus:ring-2 focus:ring-blue-500/20',
                                'outline-none transition-all',
                                'disabled:bg-gray-50 disabled:cursor-not-allowed',
                                'text-sm md:text-base'
                            )}
                            style={{ minHeight: '48px', maxHeight: '120px' }}
                        />

                        {/* Character Count (optional) */}
                        {message.length > 0 && (
                            <div className="absolute bottom-1 right-14 text-xs text-gray-400">
                                {message.length}
                            </div>
                        )}
                    </div>

                    {/* Send Button */}
                    <button
                        type="button"
                        onClick={handleSubmit}
                        disabled={disabled || !message.trim()}
                        className={cn(
                            'flex-shrink-0 p-3 rounded-lg transition-all',
                            'bg-gradient-to-r from-blue-500 to-blue-600',
                            'hover:from-blue-600 hover:to-blue-700',
                            'active:scale-95',
                            'disabled:opacity-50 disabled:cursor-not-allowed disabled:active:scale-100',
                            'shadow-md hover:shadow-lg'
                        )}
                        aria-label="Send message"
                    >
                        <Send className="w-5 h-5 text-white" />
                    </button>
                </div>

                {/* Helper Text */}
                <div className="mt-2 text-xs text-gray-500 text-center">
                    Press <kbd className="px-1.5 py-0.5 bg-gray-100 border border-gray-300 rounded text-xs">Enter</kbd> to send, <kbd className="px-1.5 py-0.5 bg-gray-100 border border-gray-300 rounded text-xs">Shift + Enter</kbd> for new line
                </div>
            </div>
        </div>
    );
}

export default ChatInput;
