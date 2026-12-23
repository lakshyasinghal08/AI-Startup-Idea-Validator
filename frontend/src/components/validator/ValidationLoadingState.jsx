import React, { useEffect, useState } from 'react';
import {
  CheckCircle2,
  Circle,
  Cpu,
  Layers,
  Loader2,
  Rocket,
  Search,
  ShieldCheck,
  Swords,
  TrendingUp,
} from 'lucide-react';

const ORCHESTRATION_STAGES = [
  {
    key: 'idea',
    label: 'Structuring venture concept & keywords',
    detail: 'Extracting target buyer, problem urgency, monetization, and domain keywords.',
    icon: Cpu,
    startSec: 0,
  },
  {
    key: 'search',
    label: 'Searching live competitors, pricing & market data',
    detail: 'Running parallel Tavily web queries across software alternatives and CAGR reports.',
    icon: Search,
    startSec: 8,
  },
  {
    key: 'market',
    label: 'Analyzing market opportunity & entry barriers',
    detail: 'Evaluating TAM/SAM/SOM scale, market maturity, and demand indicators.',
    icon: TrendingUp,
    startSec: 22,
  },
  {
    key: 'competitor',
    label: 'Benchmarking competitors & market gaps',
    detail: 'Comparing incumbent pricing, strengths, weaknesses, and defensible moats.',
    icon: Swords,
    startSec: 38,
  },
  {
    key: 'swot',
    label: 'Running SWOT, risk & consistency validation',
    detail: 'Stress-testing vulnerabilities against barriers and cross-checking claims.',
    icon: ShieldCheck,
    startSec: 54,
  },
  {
    key: 'mvp',
    label: 'Scoping lean MVP roadmap & build order',
    detail: 'Prioritizing high-ROI core features, stack choices, and validation metrics.',
    icon: Layers,
    startSec: 70,
  },
  {
    key: 'gtm',
    label: 'Designing Go-To-Market & final decision brief',
    detail: 'Synthesizing ICP, pricing wedge, 7-30-90 roadmap, and Executive Decision Memo.',
    icon: Rocket,
    startSec: 86,
  },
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

  let activeIdx = 0;
  for (let i = ORCHESTRATION_STAGES.length - 1; i >= 0; i -= 1) {
    if (elapsedSeconds >= ORCHESTRATION_STAGES[i].startSec) {
      activeIdx = i;
      break;
    }
  }

  const estimatedPercent = isCompleted
    ? 100
    : Math.min(92, Math.round(12 + (elapsedSeconds / 110) * 80));
  const currentStage = ORCHESTRATION_STAGES[activeIdx];

  return (
    <div
      role="status"
      aria-live="polite"
      className="bg-white border border-slate-200 rounded-2xl p-6 sm:p-10 shadow-sm max-w-3xl mx-auto space-y-6"
    >
      {/* Top Status & Current Activity */}
      <div className="text-center space-y-3">
        <div className="w-12 h-12 rounded-2xl bg-blue-50 border border-blue-100 flex items-center justify-center mx-auto">
          <Loader2 className="w-6 h-6 text-blue-600 animate-spin" aria-hidden="true" />
        </div>
        <div className="space-y-1">
          <p className="text-xs font-bold uppercase tracking-wider text-blue-700">
            {isCompleted ? 'Report Ready' : currentStage.label}
          </p>
          <h2 className="text-xl sm:text-2xl font-bold text-slate-900 tracking-tight">
            Generating Your Strategy Dossier
          </h2>
        </div>
        <p className="text-sm text-slate-600 max-w-lg mx-auto leading-relaxed">
          {currentStage.detail}
        </p>

        {/* Estimated Progress Bar */}
        <div className="max-w-md mx-auto pt-2 space-y-1.5">
          <div className="flex items-center justify-between text-xs font-medium text-slate-600 tabular-nums">
            <span>Estimated Progress: {estimatedPercent}%</span>
            <span>Elapsed: {elapsedSeconds}s</span>
          </div>
          <div className="h-2 w-full bg-slate-100 rounded-full overflow-hidden border border-slate-200/80">
            <div
              className="h-full bg-blue-600 rounded-full transition-all duration-700"
              style={{ width: `${estimatedPercent}%` }}
            />
          </div>
          <p className="text-[11px] text-slate-500">
            Single synchronous pipeline request &bull; Typically finishes in 60&ndash;130 seconds
          </p>
        </div>
      </div>

      {/* Stage Sequence List */}
      <div className="bg-slate-50/80 border border-slate-200/80 rounded-xl p-4 sm:p-5 space-y-3">
        <div className="flex items-center justify-between">
          <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
            Multi-Agent Execution Sequence
          </p>
          <span className="text-[11px] font-medium text-slate-500">Estimated Stage Focus</span>
        </div>

        <ol className="space-y-2">
          {ORCHESTRATION_STAGES.map((stage, idx) => {
            const Icon = stage.icon;
            const stageCompleted = isCompleted || idx < activeIdx;
            const stageActive = !isCompleted && idx === activeIdx;
            return (
              <li
                key={stage.key}
                className={`flex items-center gap-3 rounded-xl px-4 py-2.5 border transition ${
                  stageActive
                    ? 'bg-white border-blue-200 shadow-sm'
                    : stageCompleted
                      ? 'bg-white/80 border-emerald-200/70'
                      : 'bg-white/60 border-slate-200/70 opacity-75'
                }`}
              >
                <div
                  className={`w-8 h-8 rounded-lg border flex items-center justify-center flex-shrink-0 ${
                    stageActive
                      ? 'bg-blue-50 border-blue-200 text-blue-600'
                      : stageCompleted
                        ? 'bg-emerald-50 border-emerald-200 text-emerald-600'
                        : 'bg-slate-50 border-slate-200 text-slate-500'
                  }`}
                >
                  <Icon className="w-4 h-4" aria-hidden="true" />
                </div>
                <div className="min-w-0 flex-1">
                  <p className="text-xs sm:text-sm font-semibold text-slate-900 break-words">
                    {idx + 1}. {stage.label}
                  </p>
                </div>
                <div className="flex-shrink-0">
                  {stageCompleted ? (
                    <span className="inline-flex items-center gap-1 text-xs font-medium text-emerald-700">
                      <CheckCircle2 className="w-4 h-4" aria-hidden="true" />
                      <span className="hidden sm:inline">Prior Stage</span>
                    </span>
                  ) : stageActive ? (
                    <span className="inline-flex items-center gap-1.5 text-xs font-medium text-blue-700 bg-blue-50 px-2.5 py-0.5 rounded-full border border-blue-200">
                      <Loader2 className="w-3 h-3 animate-spin" aria-hidden="true" />
                      <span>Active</span>
                    </span>
                  ) : (
                    <span className="inline-flex items-center gap-1 text-xs font-medium text-slate-500">
                      <Circle className="w-3.5 h-3.5" aria-hidden="true" />
                      <span className="hidden sm:inline">Upcoming</span>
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
