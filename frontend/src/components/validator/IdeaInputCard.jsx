import React from 'react';
import { Sparkles, ArrowRight, Loader2 } from 'lucide-react';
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

const MAX_CHARS = 2000;

export const IdeaInputCard = ({
  ideaText,
  onChangeIdea,
  onSubmit,
  loading = false,
  compact = false,
}) => {
  const charCount = ideaText.length;
  const isOverLimit = charCount > MAX_CHARS;
  const isDisabled = !ideaText.trim() || loading || isOverLimit;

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
      <form onSubmit={onSubmit} className="space-y-5">
        <div className="space-y-2.5">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <label
              htmlFor="startupIdeaInput"
              className="text-sm font-semibold text-slate-900 flex items-center gap-2"
            >
              <Sparkles className="w-4 h-4 text-blue-600" aria-hidden="true" />
              <span>Describe your startup idea</span>
            </label>
            <span
              className={`text-xs font-medium tabular-nums ${
                isOverLimit ? 'text-red-600' : 'text-slate-400'
              }`}
              aria-live="polite"
            >
              {charCount} / {MAX_CHARS} characters
            </span>
          </div>

          <textarea
            id="startupIdeaInput"
            name="idea"
            rows={compact ? 4 : 6}
            maxLength={MAX_CHARS}
            value={ideaText}
            onChange={(e) => onChangeIdea(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Describe the core problem, target users, solution approach, and pricing model (e.g., I want to build an AI platform that helps students prepare for interviews)..."
            required
            disabled={loading}
            className="w-full min-h-[140px] p-4 border border-slate-300 rounded-xl bg-slate-50/40 text-slate-900 text-sm sm:text-base leading-relaxed placeholder:text-slate-400 focus:bg-white focus:outline-none focus:border-blue-600 focus:ring-4 focus:ring-blue-500/10 disabled:bg-slate-100 disabled:text-slate-500 transition resize-y"
          />

          {/* Example Prompts */}
          <div className="pt-1 space-y-2">
            <p className="text-xs font-medium text-slate-500">Try a sample startup idea:</p>
            <div className="flex flex-wrap gap-2">
              {EXAMPLE_IDEAS.map((example) => (
                <button
                  key={example.label}
                  type="button"
                  disabled={loading}
                  onClick={() => onChangeIdea(example.text)}
                  className="text-xs font-medium px-3 py-1.5 rounded-full bg-slate-100 hover:bg-blue-50 text-slate-700 hover:text-blue-700 border border-slate-200 hover:border-blue-200 transition focus:outline-none focus-visible:ring-2 focus-visible:ring-blue-600 disabled:opacity-50"
                >
                  {example.label}
                </button>
              ))}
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
};

export default IdeaInputCard;
