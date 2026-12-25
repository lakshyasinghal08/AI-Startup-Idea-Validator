import React, { useRef } from 'react';
import { Sparkles, ArrowRight, Loader2, X, Info } from 'lucide-react';
import Card from '@/components/common/Card';
import Button from '@/components/common/Button';

const EXAMPLE_IDEAS = [
  {
    label: 'AI Interview Coach',
    text: 'I want to build an AI platform that helps students prepare for interviews with realistic mock sessions and personalized vocal and technical feedback.',
  },
  {
    label: 'Green Fleet Routing SaaS',
    text: 'A B2B SaaS platform for regional freight carriers that uses AI route optimization to cut diesel fuel consumption and track real-time fleet emissions.',
  },
  {
    label: 'Automated Clinic Triage',
    text: 'An AI patient intake and triage assistant for independent medical clinics that collects symptoms before appointments and reduces front-desk scheduling bottlenecks.',
  },
  {
    label: 'SMB Cashflow Copilot',
    text: 'A lightweight financial forecasting dashboard for small e-commerce brands that predicts 90-day cashflow gaps and automates supplier payment scheduling.',
  },
];

const MIN_CHARS = 15;
const MAX_CHARS = 2000;

export const IdeaInputCard = React.memo(
  ({ ideaText, onChangeIdea, onSubmit, loading = false, compact = false }) => {
    const textareaRef = useRef(null);
    const trimmedLength = ideaText.trim().length;
    const alnumCount = (ideaText.match(/[A-Za-z0-9]/g) || []).length;
    const charCount = ideaText.length;
    const isTooShort = charCount > 0 && trimmedLength < MIN_CHARS;
    const isUnclearSymbols = trimmedLength >= MIN_CHARS && alnumCount < 8;
    const isOverLimit = charCount > MAX_CHARS;
    const isDisabled = trimmedLength < MIN_CHARS || isUnclearSymbols || loading || isOverLimit;

    const handleKeyDown = (e) => {
      if ((e.metaKey || e.ctrlKey) && e.key === 'Enter' && !isDisabled) {
        e.preventDefault();
        onSubmit(e);
      }
    };

    return (
      <Card
        className="shadow-md border-slate-200/90"
        contentClassName={compact ? 'p-5 sm:p-6' : 'p-6 sm:p-8'}
      >
        <form onSubmit={onSubmit} className="space-y-5" noValidate>
          <div className="space-y-2.5">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <label
                htmlFor="startupIdeaInput"
                className="text-sm font-semibold text-slate-900 flex items-center gap-2"
              >
                <Sparkles className="w-4 h-4 text-blue-600" aria-hidden="true" />
                <span>Describe your startup idea</span>
              </label>

              <div className="flex items-center gap-3">
                {charCount > 0 && !loading && (
                  <button
                    type="button"
                    onClick={() => onChangeIdea('')}
                    aria-label="Clear startup idea text"
                    className="inline-flex items-center gap-1 text-xs font-medium text-slate-600 hover:text-slate-900 transition focus:outline-none focus-visible:ring-2 focus-visible:ring-blue-600 rounded px-1.5 py-0.5"
                  >
                    <X className="w-3 h-3" aria-hidden="true" />
                    <span>Clear</span>
                  </button>
                )}
                {trimmedLength >= MIN_CHARS && !isOverLimit && (
                  <span className="text-[11px] font-semibold text-emerald-700 bg-emerald-50 border border-emerald-200 px-2 py-0.5 rounded-full">
                    Ready
                  </span>
                )}
                <span
                  className={`text-xs font-medium tabular-nums ${
                    isOverLimit
                      ? 'text-red-600'
                      : isTooShort
                      ? 'text-amber-700'
                      : 'text-slate-500'
                  }`}
                  aria-live="polite"
                >
                  {charCount} / {MAX_CHARS}
                </span>
              </div>
            </div>

            <textarea
              ref={textareaRef}
              id="startupIdeaInput"
              name="idea"
              rows={compact ? 4 : 6}
              maxLength={MAX_CHARS}
              value={ideaText}
              onChange={(e) => onChangeIdea(e.target.value)}
              onKeyDown={handleKeyDown}
              aria-invalid={isTooShort || isUnclearSymbols || isOverLimit}
              aria-describedby="ideaInputHint"
              placeholder="Describe the core problem, target users, solution approach, and pricing model (e.g., I want to build an AI platform that helps students prepare for interviews)..."
              required
              disabled={loading}
              className={`w-full min-h-[140px] p-4 border rounded-xl bg-slate-50/40 text-slate-900 text-sm sm:text-base leading-relaxed placeholder:text-slate-400 focus:bg-white focus:outline-none focus:ring-4 disabled:bg-slate-100 disabled:text-slate-500 transition resize-y ${
                isTooShort || isUnclearSymbols
                  ? 'border-amber-300 focus:border-amber-500 focus:ring-amber-500/10'
                  : 'border-slate-300 focus:border-blue-600 focus:ring-blue-500/10'
              }`}
            />

            {/* Validation / Hint Message */}
            <div id="ideaInputHint" className="min-h-[20px]">
              {isTooShort ? (
                <p className="text-xs font-medium text-amber-700 flex items-center gap-1.5" role="status">
                  <Info className="w-3.5 h-3.5 flex-shrink-0" aria-hidden="true" />
                  <span>
                    Please write at least {MIN_CHARS} characters ({MIN_CHARS - trimmedLength} more) so the
                    AI agents have enough context for real competitor and market search.
                  </span>
                </p>
              ) : isUnclearSymbols ? (
                <p className="text-xs font-medium text-amber-700 flex items-center gap-1.5" role="status">
                  <Info className="w-3.5 h-3.5 flex-shrink-0" aria-hidden="true" />
                  <span>
                    Please include meaningful words describing your startup concept (not only punctuation or spaces).
                  </span>
                </p>
              ) : (
                <p className="text-xs text-slate-500">
                  Include who it is for, the problem solved, and your monetization angle for best accuracy.
                </p>
              )}
            </div>

            {/* Sample Prompts */}
            <div className="pt-1 space-y-2">
              <p className="text-xs font-medium text-slate-500">Try a sample startup idea:</p>
              <div className="flex flex-wrap gap-2">
                {EXAMPLE_IDEAS.map((example) => {
                  const isSelected = ideaText.trim() === example.text.trim();
                  return (
                    <button
                      key={example.label}
                      type="button"
                      disabled={loading}
                      aria-pressed={isSelected}
                      onClick={() => {
                        onChangeIdea(example.text);
                        textareaRef.current?.focus();
                      }}
                      className={`text-xs font-medium px-3 py-1.5 rounded-full border transition focus:outline-none focus-visible:ring-2 focus-visible:ring-blue-600 disabled:opacity-50 ${
                        isSelected
                          ? 'bg-blue-50 text-blue-700 border-blue-300 ring-1 ring-blue-200'
                          : 'bg-slate-100 hover:bg-blue-50 text-slate-700 hover:text-blue-700 border-slate-200 hover:border-blue-200'
                      }`}
                    >
                      {example.label}
                    </button>
                  );
                })}
              </div>
            </div>
          </div>

          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pt-3 border-t border-slate-100">
            <p className="text-xs text-slate-500">
              Powered by Groq LLM & Tavily Web Search &bull;{' '}
              <kbd className="hidden sm:inline-block px-1.5 py-0.5 text-[11px] font-mono bg-slate-100 border border-slate-200 rounded text-slate-600">
                Ctrl/Cmd + Enter
              </kbd>
              <span className="hidden sm:inline"> to submit</span>
            </p>

            <Button
              type="submit"
              variant="accent"
              size="lg"
              disabled={isDisabled}
              aria-busy={loading}
              className="w-full sm:w-auto px-6"
            >
              {loading ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin" aria-hidden="true" />
                  <span>Analyzing Idea...</span>
                </>
              ) : (
                <>
                  <span>Validate Startup Idea</span>
                  <ArrowRight className="w-4 h-4" aria-hidden="true" />
                </>
              )}
            </Button>
          </div>
        </form>
      </Card>
    );
  }
);

IdeaInputCard.displayName = 'IdeaInputCard';

export default IdeaInputCard;
