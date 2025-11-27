import React from 'react';
import { X } from 'lucide-react';
import { PerformanceDashboard } from './PerformanceDashboard';

interface PerformanceModalProps {
    botId: string;
    onClose: () => void;
}

export default function PerformanceModal({ botId, onClose }: PerformanceModalProps) {
    return (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 backdrop-blur-sm p-4">
            <div className="relative w-full max-w-6xl max-h-[90vh] overflow-y-auto bg-[#131722] rounded-2xl border border-white/10 shadow-2xl">
                {/* Header */}
                <div className="sticky top-0 z-10 flex items-center justify-between p-6 bg-[#131722]/95 border-b border-white/5 backdrop-blur-md">
                    <div>
                        <h2 className="text-xl font-bold text-white">Bot Performance</h2>
                        <p className="text-sm text-gray-400">ID: {botId}</p>
                    </div>
                    <button
                        onClick={onClose}
                        className="p-2 rounded-full hover:bg-white/5 text-gray-400 hover:text-white transition-colors"
                    >
                        <X className="w-6 h-6" />
                    </button>
                </div>

                {/* Content */}
                <div className="p-6">
                    <PerformanceDashboard botId={botId} />
                </div>
            </div>
        </div>
    );
}
