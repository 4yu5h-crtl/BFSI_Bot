'use client';

/**
 * Chat Interface Component
 * Main chat container with message list and input
 */

import React, { useEffect, useRef } from 'react';
import { MessageBubble } from './MessageBubble';
import { TypingIndicator } from './TypingIndicator';
import { ChatInput } from './ChatInput';
import { useChatStore, selectConversationHistory, selectIsTyping } from '@/store/chatStore';
import { scrollToBottom, isScrolledToBottom } from '@/utils/helpers';
import { Loader2 } from 'lucide-react';

interface ChatInterfaceProps {
    onFileUploadClick?: () => void;
    showFileUpload?: boolean;
}

export function ChatInterface({ onFileUploadClick, showFileUpload = false }: ChatInterfaceProps) {
    const conversationHistory = useChatStore(selectConversationHistory);
    const isTyping = useChatStore(selectIsTyping);
    const sendMessage = useChatStore((state) => state.sendMessage);
    const isLoading = useChatStore((state) => state.isLoading);
    const error = useChatStore((state) => state.error);
    const setError = useChatStore((state) => state.setError);

    const messagesEndRef = useRef<HTMLDivElement>(null);
    const messagesContainerRef = useRef<HTMLDivElement>(null);
    const [autoScroll, setAutoScroll] = React.useState(true);

    // Auto-scroll to bottom when new messages arrive
    useEffect(() => {
        if (autoScroll && messagesContainerRef.current) {
            scrollToBottom(messagesContainerRef.current);
        }
    }, [conversationHistory, isTyping, autoScroll]);

    // Check if user has scrolled up
    const handleScroll = () => {
        if (messagesContainerRef.current) {
            const scrolledToBottom = isScrolledToBottom(messagesContainerRef.current);
            setAutoScroll(scrolledToBottom);
        }
    };

    const handleSendMessage = async (message: string) => {
        try {
            setError(null); // Clear any previous errors
            await sendMessage(message);
        } catch (error) {
            console.error('Failed to send message:', error);
            // Error is already set in the store by sendMessage
        }
    };

    return (
        <div className="flex flex-col h-full bg-gray-50">
            {/* Messages Container */}
            <div
                ref={messagesContainerRef}
                onScroll={handleScroll}
                className="flex-1 overflow-y-auto px-4 py-6 space-y-4"
            >
                <div className="max-w-4xl mx-auto">
                    {/* Loading State */}
                    {isLoading && conversationHistory.length === 0 && (
                        <div className="flex items-center justify-center h-64">
                            <div className="text-center">
                                <Loader2 className="w-8 h-8 text-blue-500 animate-spin mx-auto mb-2" />
                                <p className="text-gray-600">Starting conversation...</p>
                            </div>
                        </div>
                    )}

                    {/* Error Message */}
                    {error && (
                        <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-4">
                            <div className="flex items-start">
                                <div className="flex-shrink-0">
                                    <svg className="h-5 w-5 text-red-400" viewBox="0 0 20 20" fill="currentColor">
                                        <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
                                    </svg>
                                </div>
                                <div className="ml-3 flex-1">
                                    <p className="text-sm text-red-800">{error}</p>
                                </div>
                                <div className="ml-auto pl-3">
                                    <button
                                        onClick={() => setError(null)}
                                        className="inline-flex text-red-400 hover:text-red-600"
                                    >
                                        <svg className="h-5 w-5" viewBox="0 0 20 20" fill="currentColor">
                                            <path fillRule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clipRule="evenodd" />
                                        </svg>
                                    </button>
                                </div>
                            </div>
                        </div>
                    )}

                    {/* Messages */}
                    {conversationHistory.map((message, index) => (
                        <MessageBubble key={`${message.timestamp}-${index}`} message={message} />
                    ))}

                    {/* Typing Indicator */}
                    {isTyping && <TypingIndicator />}

                    {/* Scroll Anchor */}
                    <div ref={messagesEndRef} />
                </div>

                {/* Scroll to Bottom Button */}
                {!autoScroll && (
                    <button
                        onClick={() => {
                            if (messagesContainerRef.current) {
                                scrollToBottom(messagesContainerRef.current);
                                setAutoScroll(true);
                            }
                        }}
                        className="fixed bottom-24 right-8 p-3 bg-white border border-gray-300 rounded-full shadow-lg hover:shadow-xl transition-shadow z-10"
                        aria-label="Scroll to bottom"
                    >
                        <svg
                            className="w-5 h-5 text-gray-600"
                            fill="none"
                            stroke="currentColor"
                            viewBox="0 0 24 24"
                        >
                            <path
                                strokeLinecap="round"
                                strokeLinejoin="round"
                                strokeWidth={2}
                                d="M19 14l-7 7m0 0l-7-7m7 7V3"
                            />
                        </svg>
                    </button>
                )}
            </div>

            {/* Chat Input */}
            <ChatInput
                onSendMessage={handleSendMessage}
                onFileUpload={onFileUploadClick}
                disabled={isLoading || isTyping}
                showFileUpload={showFileUpload}
            />
        </div>
    );
}

export default ChatInterface;
