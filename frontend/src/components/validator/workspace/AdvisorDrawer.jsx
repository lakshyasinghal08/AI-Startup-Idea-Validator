import React, { useEffect } from 'react';
import { Sparkles, X } from 'lucide-react';
import AdvisorPanel from '@/components/validator/AdvisorPanel';

/**
 * Persistent slide-over Co-pilot Drawer enabling strategic follow-up Q&A from
 * any report tab without losing visual context of market charts or scorecards.
 */
export const AdvisorDrawer = ({ open, onClose, report }) => {
  useEffect(() => {
    if (!open) return undefined;
    const handleKey = (e) => {
      if (e.key === 'Escape') onClose();
    };
    window.addEventListener('keydown', handleKey);
    const focusTimer = setTimeout(() => {
      document.getElementById('advisor-chat-input')?.focus();
    }, 80);
    return () => {
      window.removeEventListener('keydown', handleKey);
      clearTimeout(focusTimer);
    };
  }, [open, onClose]);

  if (!open) return null;

  return (
    <div
      className="fixed inset-0 z-50 flex justify-end no-print"
      role="dialog"
      aria-modal="true"
      aria-label="AI Startup Advisor Co-pilot Drawer"
    >
      {/* Backdrop */}
      <div
        className="fixed inset-0 bg-slate-900/40 backdrop-blur-[1px] transition-opacity"
        onClick={onClose}
        aria-hidden="true"
      />

      {/* Panel */}
      <div className="relative z-10 w-full max-w-2xl bg-slate-50 h-full shadow-2xl border-l border-slate-200 flex flex-col">
        <div className="flex items-center justify-between px-5 py-3.5 bg-white border-b border-slate-200">
          <div className="flex items-center gap-2 text-sm font-semibold text-slate-900">
            <Sparkles className="w-4 h-4 text-indigo-600" aria-hidden="true" />
            <span>Startup Strategy Co-pilot</span>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close Advisor Drawer"
            className="p-1.5 rounded-lg text-slate-500 hover:text-slate-900 hover:bg-slate-100 transition focus:outline-none focus-visible:ring-2 focus-visible:ring-primary"
          >
            <X className="w-4 h-4" aria-hidden="true" />
          </button>
        </div>

        <div className="flex-1 overflow-y-auto p-4 sm:p-5">
          <AdvisorPanel report={report} />
        </div>
      </div>
    </div>
  );
};

export default AdvisorDrawer;
