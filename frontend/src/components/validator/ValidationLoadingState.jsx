import React, { useEffect, useState } from 'react';
import { Loader2, Cpu, Search, TrendingUp, Swords, FileText } from 'lucide-react';

const PIPELINE_STAGES = [
  { label: 'Idea Analysis', detail: 'Extracting problem, solution, audience & business model', icon: Cpu },
  { label: 'Searching Market', detail: 'Running live web research queries via Tavily Search', icon: Search },
  { label: 'Market Analysis', detail: 'Estimating TAM, SAM, SOM, CAGR & growth drivers', icon: TrendingUp },
  { label: 'Competitor Analysis', detail: 'Benchmarking real companies, pricing, gaps & moats', icon: Swords },
  { label: 'Report Generation', detail: 'Synthesizing executive dossier & validation scores', icon: FileText },
];

export const ValidationLoadingState = () => {
  const [elapsedSeconds, setElapsedSeconds] = useState(0);

  useEffect(() => {
    const timer = setInterval(() => {
      setElapsedSeconds((prev) => prev + 1);
    }, 1000);
    return () => clearInterval(timer);
  }, []);

  return (
    <div
      role="status"
      aria-live="polite"
      className="bg-white border border-slate-200 rounded-2xl p-8 sm:p-12 shadow-sm max-w-2xl mx-auto space-y-8"
    >
      <div className="text-center space-y-3">
        <div className="w-12 h-12 rounded-2xl bg-blue-50 border border-blue-100 flex items-center justify-center mx-auto">
          <Loader2 className="w-6 h-6 text-blue-600 animate-spin" aria-hidden="true" />
        </div>
        <h2 className="text-xl font-bold text-slate-900 tracking-tight">
          Running Multi-Agent Validation Pipeline
        </h2>
        <p className="text-sm text-slate-600 max-w-md mx-auto">
          The backend orchestrator is executing sequential AI analysis and live Tavily market research.
          This typically completes within 15&ndash;35 seconds.
        </p>
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-slate-100 text-slate-600 text-xs font-medium tabular-nums">
          <span className="w-2 h-2 rounded-full bg-blue-600 animate-pulse" aria-hidden="true" />
          <span>Processing request &bull; {elapsedSeconds}s elapsed</span>
        </div>
      </div>

      {/* Transparent Pipeline Sequence (No fake progress assertions) */}
      <div className="bg-slate-50/80 border border-slate-200/80 rounded-xl p-5 space-y-3">
        <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
          Orchestrated Execution Sequence
        </p>
        <ul className="space-y-3">
          {PIPELINE_STAGES.map((stage, idx) => {
            const Icon = stage.icon;
            return (
              <li key={stage.label} className="flex items-start gap-3">
                <div className="w-7 h-7 rounded-lg bg-white border border-slate-200 flex items-center justify-center flex-shrink-0 text-slate-600">
                  <Icon className="w-3.5 h-3.5" aria-hidden="true" />
                </div>
                <div className="min-w-0 flex-1">
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-sm font-semibold text-slate-800">
                      {idx + 1}. {stage.label}
                    </span>
                    <span className="text-[11px] font-medium text-slate-400">Queued in pipeline</span>
                  </div>
                  <p className="text-xs text-slate-500">{stage.detail}</p>
                </div>
              </li>
            );
          })}
        </ul>
      </div>
    </div>
  );
};

export default ValidationLoadingState;
