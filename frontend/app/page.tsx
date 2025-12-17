'use client';

/**
 * Main Chat Page
 * Entry point for the loan chatbot application
 */

import { useEffect, useState } from 'react';
import { ChatInterface } from '@/components/chat/ChatInterface';
import { OfferCard } from '@/components/offer/OfferCard';
import { useChatStore, selectActiveOffer, selectSessionId, selectCurrentStage } from '@/store/chatStore';
import { Building2, Loader2 } from 'lucide-react';
import { getStageDisplayName, getStageProgress } from '@/utils/helpers';

export default function HomePage() {
  const [isInitializing, setIsInitializing] = useState(true);
  const sessionId = useChatStore(selectSessionId);
  const activeOffer = useChatStore(selectActiveOffer);
  const currentStage = useChatStore(selectCurrentStage);
  const startSession = useChatStore((state) => state.startSession);
  const sendMessage = useChatStore((state) => state.sendMessage);

  // Initialize session on mount
  useEffect(() => {
    const initializeSession = async () => {
      try {
        await startSession();
      } catch (error) {
        console.error('Failed to initialize session:', error);
      } finally {
        setIsInitializing(false);
      }
    };

    if (!sessionId) {
      initializeSession();
    } else {
      setIsInitializing(false);
    }
  }, [sessionId, startSession]);

  const handleAcceptOffer = async () => {
    await sendMessage('accept');
  };

  const handleRejectOffer = async () => {
    await sendMessage('reject');
  };

  const handleNegotiateOffer = async () => {
    await sendMessage('I would like to negotiate the terms');
  };

  if (isInitializing) {
    return (
      <div className="h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 to-indigo-50">
        <div className="text-center">
          <Loader2 className="w-12 h-12 text-blue-600 animate-spin mx-auto mb-4" />
          <h2 className="text-xl font-semibold text-gray-900 mb-2">
            Initializing Loan Assistant
          </h2>
          <p className="text-gray-600">Please wait while we set up your session...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="h-screen flex flex-col bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 shadow-sm">
        <div className="max-w-7xl mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            {/* Logo and Title */}
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-gradient-to-br from-blue-600 to-indigo-600 rounded-lg flex items-center justify-center">
                <Building2 className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-gray-900">Tata Capital</h1>
                <p className="text-sm text-gray-600">Personal Loan Assistant</p>
              </div>
            </div>

            {/* Session Info */}
            {sessionId && (
              <div className="hidden md:flex items-center gap-4">
                <div className="text-right">
                  <p className="text-sm font-medium text-gray-900">
                    {getStageDisplayName(currentStage)}
                  </p>
                  <p className="text-xs text-gray-500">Session: {sessionId.slice(0, 12)}...</p>
                </div>

                {/* Progress Bar */}
                <div className="w-32 h-2 bg-gray-200 rounded-full overflow-hidden">
                  <div
                    className="h-full bg-gradient-to-r from-blue-500 to-indigo-600 transition-all duration-500"
                    style={{ width: `${getStageProgress(currentStage)}%` }}
                  />
                </div>
              </div>
            )}
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 overflow-hidden">
        <div className="h-full max-w-7xl mx-auto flex">
          {/* Chat Area */}
          <div className="flex-1 flex flex-col">
            <ChatInterface />
          </div>

          {/* Sidebar (for offers, etc.) - Optional */}
          {activeOffer && (
            <aside className="hidden lg:block w-96 border-l border-gray-200 bg-white overflow-y-auto p-6">
              <h2 className="text-lg font-semibold text-gray-900 mb-4">Active Offer</h2>
              <OfferCard
                offer={activeOffer}
                onAccept={handleAcceptOffer}
                onReject={handleRejectOffer}
                onNegotiate={handleNegotiateOffer}
              />
            </aside>
          )}
        </div>
      </main>

      {/* Footer */}
      <footer className="bg-white border-t border-gray-200 py-3">
        <div className="max-w-7xl mx-auto px-4">
          <p className="text-xs text-center text-gray-500">
            © 2025 Tata Capital Limited. This is a demo application for the EY Techathon.
            <span className="mx-2">•</span>
            All loan decisions are rule-based and deterministic.
          </p>
        </div>
      </footer>
    </div>
  );
}
