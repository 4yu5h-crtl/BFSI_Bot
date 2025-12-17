'use client';

/**
 * Typing Indicator Component
 * Shows animated dots when agent is typing
 */

import React from 'react';
import { Bot } from 'lucide-react';

export function TypingIndicator() {
    return (
        <div className="flex gap-3 mb-4 animate-fadeIn">
            {/* Avatar */}
            <div className="flex-shrink-0 w-10 h-10 rounded-full bg-gradient-to-br from-purple-500 to-purple-600 flex items-center justify-center">
                <Bot className="w-5 h-5 text-white" />
            </div>

            {/* Typing Animation */}
            <div className="flex flex-col">
                <div className="px-4 py-3 rounded-2xl rounded-tl-sm bg-white border border-gray-200">
                    <div className="flex gap-1.5 items-center">
                        <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce [animation-delay:-0.3s]"></div>
                        <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce [animation-delay:-0.15s]"></div>
                        <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                    </div>
                </div>
                <span className="text-xs text-gray-500 mt-1 px-1">Agent is typing...</span>
            </div>
        </div>
    );
}

export default TypingIndicator;
