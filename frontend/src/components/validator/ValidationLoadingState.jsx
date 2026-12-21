import React, { useEffect, useState } from 'react';
import { CheckCircle2, Circle, Cpu, Layers, Loader2, MessageSquare, Rocket, Search, ShieldCheck, Swords, TrendingUp } from 'lucide-react';

const ORCHESTRATION_NODES = [
  { key: 'idea', label: 'Idea', detail: 'Structured problem, audience & business model extraction', icon: Cpu },
  { key: 'search', label: 'Search', detail: 'Live multi-query Tavily web intelligence & source retrieval', icon: Search },
  { key: 'market', label: 'Market', detail: 'TAM/SAM/SOM sizing, CAGR projections & growth drivers', icon: TrendingUp },
  { key: 'competitor', label: 'Competitor', detail: 'Benchmarking real companies, pricing & competitive gaps', icon: Swords },
  { key: 'swot', label: 'SWOT', detail: 'Strategic 4-quadrant strengths, weaknesses & venture risks', icon: ShieldCheck },
  { key: 'mvp', label: 'MVP', detail: 'Lean MoSCoW feature scope, tech stack & pilot metrics', icon: Layers },
  { key: 'gtm', label: 'Go-To-Market', detail: 'Beachhead market, pricing tiers, channels & first 100 plan', icon: Rocket },
  { key: 'advisor', label: 'Conversational Advisor', detail: 'Interactive Q&A session context caching for follow-ups', icon: MessageSquare },
];

export const ValidationLoadingState = ({ requestPhase = 'running' }) => {
  const [elapsedSeconds, setElapsedSeconds] = useState(0);

  useEffect(() => {
    const timer = setInterval(() => {
      setElapsedSeconds((prev) => prev + 1);
    }, 1000);
    return () => clearInterval(timer);
  }, []);

  const isCompleted = requestPhase === 'completed';

  return (
    <div
      role="status"
      aria-live="polite"
      className="bg-white border border-slate-200 rounded-2xl p-6 sm:p-10 shadow-sm max-w-3xl mx-auto space-y-8"
    >
      {/* Top Banner */}
      <div className="text-center space-y-3">
        <div className="w-12 h-12 rounded-2xl bg-blue-50 border border-blue-100 flex items-center justify-center mx-auto">
          <Loader2 className="w-6 h-6 text-blue-600 animate-spin" aria-hidden="true" />
        </div>
        <h2 className="text-xl sm:text-2xl font-bold text-slate-900 tracking-tight">
          Multi-Agent Validation in Progress
        </h2>
        <p className="text-sm text-slate-600 max-w-lg mx-auto">
          Your startup idea has been sent to the FastAPI Multi-Agent Orchestrator. Real-time Tavily searches
          and Groq LLM stages run sequentially and typically complete in 60&ndash;150 seconds.
        </p>
        {elapsedSeconds >= 60 && !isCompleted && (
          <p className="text-xs font-medium text-blue-700 bg-blue-50/80 border border-blue-100 rounded-lg px-3 py-1.5 w-fit mx-auto">
            Synthesizing deep SWOT, MVP roadmap &amp; Go-To-Market playbook — almost ready...
          </p>
        )}

        {/* Honest Request Lifecycle Bar */}
        <div className="flex flex-wrap items-center justify-center gap-3 pt-1 text-xs font-medium">
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200">
            <CheckCircle2 className="w-3.5 h-3.5" aria-hidden="true" />
            <span>Request Submitted</span>
          </span>
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-blue-50 text-blue-700 border border-blue-200 tabular-nums">
            <Loader2 className="w-3.5 h-3.5 animate-spin" aria-hidden="true" />
            <span>Awaiting Backend Pipeline ({elapsedSeconds}s)</span>
          </span>
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-slate-100 text-slate-500 border border-slate-200">
            <Circle className="w-3 h-3" aria-hidden="true" />
            <span>Render Dashboard</span>
          </span>
        </div>
      </div>

      {/* Visual Pipeline Sequence */}
      <div className="bg-slate-50/80 border border-slate-200/80 rounded-xl p-5 space-y-3">
        <div className="flex items-center justify-between">
          <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
            Active Backend Pipeline Topology
          </p>
          <span className="text-[11px] font-medium text-slate-500">Single Synchronous Request</span>
        </div>

        <ol className="space-y-2.5">
          {ORCHESTRATION_NODES.map((node, idx) => {
            const Icon = node.icon;
            return (
              <li
                key={node.key}
                className="flex items-center gap-3 bg-white border border-slate-200/80 rounded-xl px-4 py-3"
              >
                <div className="w-8 h-8 rounded-lg bg-slate-50 border border-slate-200 flex items-center justify-center flex-shrink-0 text-blue-600">
                  <Icon className="w-4 h-4" aria-hidden="true" />
                </div>
                <div className="min-w-0 flex-1">
                  <p className="text-sm font-semibold text-slate-900">
                    {idx + 1}. {node.label}
                  </p>
                  <p className="text-xs text-slate-500 truncate sm:whitespace-normal">{node.detail}</p>
                </div>
                <div className="flex-shrink-0">
                  {isCompleted ? (
                    <span className="inline-flex items-center gap-1 text-xs font-medium text-emerald-700">
                      <CheckCircle2 className="w-4 h-4" aria-hidden="true" />
                      <span className="hidden sm:inline">Completed</span>
                    </span>
                  ) : idx === 0 ? (
                    <span className="inline-flex items-center gap-1.5 text-xs font-medium text-blue-700 bg-blue-50 px-2.5 py-1 rounded-full border border-blue-100">
                      <Loader2 className="w-3 h-3 animate-spin" aria-hidden="true" />
                      <span>Running</span>
                    </span>
                  ) : (
                    <span className="inline-flex items-center gap-1 text-xs font-medium text-slate-400">
                      <Circle className="w-3.5 h-3.5" aria-hidden="true" />
                      <span className="hidden sm:inline">In Pipeline</span>
                    </span>
                  )}
                </div>
              </li>
            );
          })}
        </ol>
      </div>
    </div>
  );
};

export default ValidationLoadingState;
