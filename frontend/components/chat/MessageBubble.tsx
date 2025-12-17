'use client';

/**
 * Message Bubble Component
 * Displays individual chat messages with proper styling
 */

import React from 'react';
import { User, Bot } from 'lucide-react';
import { formatRelativeTime, cn } from '@/utils/helpers';
import type { Message } from '@/types';

interface MessageBubbleProps {
    message: Message;
}

export function MessageBubble({ message }: MessageBubbleProps) {
    const isUser = message.role === 'user';
    const isAgent = message.role === 'agent';

    return (
        <div
            className={cn(
                'flex gap-3 mb-4 animate-fadeIn',
                isUser && 'flex-row-reverse'
            )}
        >
            {/* Avatar */}
            <div
                className={cn(
                    'flex-shrink-0 w-10 h-10 rounded-full flex items-center justify-center',
                    isUser
                        ? 'bg-gradient-to-br from-blue-500 to-blue-600'
                        : 'bg-gradient-to-br from-purple-500 to-purple-600'
                )}
            >
                {isUser ? (
                    <User className="w-5 h-5 text-white" />
                ) : (
                    <Bot className="w-5 h-5 text-white" />
                )}
            </div>

            {/* Message Content */}
            <div
                className={cn(
                    'flex flex-col max-w-[75%] md:max-w-[65%]',
                    isUser && 'items-end'
                )}
            >
                {/* Message Bubble */}
                <div
                    className={cn(
                        'px-4 py-3 rounded-2xl shadow-sm',
                        isUser
                            ? 'bg-gradient-to-br from-blue-500 to-blue-600 text-white rounded-tr-sm'
                            : 'bg-white border border-gray-200 text-gray-900 rounded-tl-sm'
                    )}
                >
                    <p className="text-sm md:text-base whitespace-pre-wrap break-words leading-relaxed">
                        {message.content}
                    </p>
                </div>

                {/* Timestamp */}
                <span
                    className={cn(
                        'text-xs text-gray-500 mt-1 px-1',
                        isUser && 'text-right'
                    )}
                >
                    {formatRelativeTime(message.timestamp)}
                </span>
            </div>
        </div>
    );
}

export default MessageBubble;
