'use client';

/**
 * Offer Card Component
 * Displays loan offer details with accept/negotiate options
 */

import React, { useState } from 'react';
import { Check, X, Clock, TrendingUp, Calendar, CreditCard } from 'lucide-react';
import { formatCurrency, formatPercentage, formatDate, cn } from '@/utils/helpers';
import type { LoanOffer } from '@/types';

interface OfferCardProps {
    offer: LoanOffer;
    onAccept?: () => void;
    onReject?: () => void;
    onNegotiate?: () => void;
}

export function OfferCard({ offer, onAccept, onReject, onNegotiate }: OfferCardProps) {
    const [isExpanded, setIsExpanded] = useState(false);

    const getOfferTypeColor = (type: string) => {
        switch (type) {
            case 'INSTANT_APPROVAL':
                return 'from-green-500 to-emerald-600';
            case 'CONDITIONAL':
                return 'from-yellow-500 to-orange-600';
            case 'APPROVED':
                return 'from-blue-500 to-indigo-600';
            default:
                return 'from-gray-500 to-gray-600';
        }
    };

    const getOfferTypeLabel = (type: string) => {
        switch (type) {
            case 'INSTANT_APPROVAL':
                return 'Instant Approval';
            case 'CONDITIONAL':
                return 'Conditional Approval';
            case 'APPROVED':
                return 'Approved';
            default:
                return type;
        }
    };

    return (
        <div className="my-6 animate-fadeIn">
            <div className="max-w-2xl mx-auto">
                {/* Offer Card */}
                <div className="bg-white rounded-2xl shadow-xl border border-gray-200 overflow-hidden">
                    {/* Header */}
                    <div className={cn(
                        'bg-gradient-to-r p-6 text-white',
                        getOfferTypeColor(offer.offer_type)
                    )}>
                        <div className="flex items-center justify-between mb-2">
                            <span className="text-sm font-medium opacity-90">
                                {getOfferTypeLabel(offer.offer_type)}
                            </span>
                            <span className="text-xs opacity-75 flex items-center gap-1">
                                <Clock className="w-3 h-3" />
                                Valid until {formatDate(offer.offer_validity, 'MMM dd, yyyy')}
                            </span>
                        </div>
                        <h3 className="text-3xl font-bold mb-1">
                            {formatCurrency(offer.offered_amount)}
                        </h3>
                        <p className="text-sm opacity-90">Loan Amount</p>
                    </div>

                    {/* Details Grid */}
                    <div className="p-6 grid grid-cols-2 gap-4">
                        {/* EMI */}
                        <div className="col-span-2 bg-gradient-to-br from-blue-50 to-indigo-50 rounded-xl p-4 border border-blue-100">
                            <div className="flex items-center gap-2 mb-1">
                                <CreditCard className="w-4 h-4 text-blue-600" />
                                <span className="text-sm text-gray-600">Monthly EMI</span>
                            </div>
                            <p className="text-2xl font-bold text-blue-600">
                                {formatCurrency(offer.emi_amount)}
                            </p>
                        </div>

                        {/* Interest Rate */}
                        <div className="bg-gray-50 rounded-lg p-4">
                            <div className="flex items-center gap-2 mb-1">
                                <TrendingUp className="w-4 h-4 text-gray-600" />
                                <span className="text-xs text-gray-600">Interest Rate</span>
                            </div>
                            <p className="text-lg font-semibold text-gray-900">
                                {formatPercentage(offer.interest_rate)} p.a.
                            </p>
                        </div>

                        {/* Tenure */}
                        <div className="bg-gray-50 rounded-lg p-4">
                            <div className="flex items-center gap-2 mb-1">
                                <Calendar className="w-4 h-4 text-gray-600" />
                                <span className="text-xs text-gray-600">Tenure</span>
                            </div>
                            <p className="text-lg font-semibold text-gray-900">
                                {offer.tenure_months} months
                            </p>
                        </div>

                        {/* Credit Score */}
                        <div className="bg-gray-50 rounded-lg p-4">
                            <span className="text-xs text-gray-600">Credit Score</span>
                            <p className="text-lg font-semibold text-gray-900">
                                {offer.credit_score}
                            </p>
                        </div>

                        {/* Pre-approved Limit */}
                        <div className="bg-gray-50 rounded-lg p-4">
                            <span className="text-xs text-gray-600">Pre-approved Limit</span>
                            <p className="text-lg font-semibold text-gray-900">
                                {formatCurrency(offer.preapproved_limit)}
                            </p>
                        </div>
                    </div>

                    {/* Expandable Details */}
                    {isExpanded && (
                        <div className="px-6 pb-6 border-t border-gray-100 pt-4 animate-fadeIn">
                            <h4 className="font-semibold text-gray-900 mb-3">Loan Breakdown</h4>
                            <div className="space-y-2 text-sm">
                                <div className="flex justify-between">
                                    <span className="text-gray-600">Principal Amount</span>
                                    <span className="font-medium">{formatCurrency(offer.offered_amount)}</span>
                                </div>
                                <div className="flex justify-between">
                                    <span className="text-gray-600">Total Interest</span>
                                    <span className="font-medium">
                                        {formatCurrency((offer.emi_amount * offer.tenure_months) - offer.offered_amount)}
                                    </span>
                                </div>
                                <div className="flex justify-between border-t border-gray-200 pt-2 font-semibold">
                                    <span className="text-gray-900">Total Payable</span>
                                    <span className="text-gray-900">
                                        {formatCurrency(offer.emi_amount * offer.tenure_months)}
                                    </span>
                                </div>
                            </div>
                        </div>
                    )}

                    {/* Toggle Details Button */}
                    <button
                        onClick={() => setIsExpanded(!isExpanded)}
                        className="w-full py-2 text-sm text-blue-600 hover:bg-blue-50 transition-colors border-t border-gray-100"
                    >
                        {isExpanded ? 'Show Less' : 'Show More Details'}
                    </button>

                    {/* Action Buttons */}
                    <div className="p-6 bg-gray-50 border-t border-gray-200 flex gap-3">
                        {onReject && (
                            <button
                                onClick={onReject}
                                className="flex-1 px-4 py-3 border border-gray-300 rounded-lg font-medium text-gray-700 hover:bg-gray-100 transition-colors flex items-center justify-center gap-2"
                            >
                                <X className="w-4 h-4" />
                                Decline
                            </button>
                        )}

                        {onNegotiate && (
                            <button
                                onClick={onNegotiate}
                                className="flex-1 px-4 py-3 border border-blue-300 bg-blue-50 rounded-lg font-medium text-blue-700 hover:bg-blue-100 transition-colors"
                            >
                                Negotiate
                            </button>
                        )}

                        {onAccept && (
                            <button
                                onClick={onAccept}
                                className="flex-1 px-4 py-3 bg-gradient-to-r from-green-500 to-emerald-600 rounded-lg font-medium text-white hover:from-green-600 hover:to-emerald-700 transition-all shadow-md hover:shadow-lg flex items-center justify-center gap-2"
                            >
                                <Check className="w-4 h-4" />
                                Accept Offer
                            </button>
                        )}
                    </div>
                </div>
            </div>
        </div>
    );
}

export default OfferCard;
