import React, { useEffect, useState } from 'react';
import {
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
  },
  {
    key: 'search',
    label: 'Searching live competitors, pricing & market data',
    detail: 'Running parallel web queries across alternatives, pricing pages, and industry reports.',
    icon: Search,
  },
  {
    key: 'market',
    label: 'Analyzing market opportunity & entry barriers',
    detail: 'Evaluating TAM/SAM/SOM scale, demand growth, and regulatory friction.',
    icon: TrendingUp,
  },
  {
    key: 'competitor',
    label: 'Benchmarking competitors & market gaps',
    detail: 'Comparing incumbent positioning, pricing, strengths, weaknesses, and moats.',
    icon: Swords,
  },
  {
    key: 'swot',
    label: 'Running SWOT, risk & consistency audit',
    detail: 'Stress-testing assumptions against barriers and cross-checking claim alignment.',
    icon: ShieldCheck,
  },
  {
    key: 'mvp',
    label: 'Scoping lean MVP roadmap & build order',
    detail: 'Prioritizing launch-critical capabilities, stack choices, and validation metrics.',
    icon: Layers,
  },
  {
    key: 'gtm',
    label: 'Synthesizing Go-To-Market & executive verdict',
    detail: 'Assembling ICP, pricing wedge, 7-30-90 roadmap, and Executive Decision Brief.',
    icon: Rocket,
  },
];

export const ValidationLoadingState = ({ requestPhase = 'running' }) => {
  const [elapsedSeconds, setElapsedSeconds] = useState(0);
  const [focusIdx, setFocusIdx] = useState(0);

  useEffect(() => {
    const timer = setInterval(() => {
      setElapsedSeconds((prev) => prev + 1);
    }, 1000);
    return () => clearInterval(timer);
  }, []);

  useEffect(() => {
    const rotator = setInterval(() => {
      setFocusIdx((prev) => (prev + 1) % ORCHESTRATION_STAGES.length);
    }, 6500);
    return () => clearInterval(rotator);
  }, []);

  const isCompleted = requestPhase === 'completed';
  const currentStage = ORCHESTRATION_STAGES[focusIdx];

  return (
    <div
      role="status"
      aria-live="polite"
      className="bg-surface border border-slate-200 rounded-2xl p-6 sm:p-10 shadow-sm max-w-3xl mx-auto space-y-6"
    >
      <div className="text-center space-y-3">
        <div className="w-12 h-12 rounded-2xl bg-primary-soft border border-blue-100 flex items-center justify-center mx-auto">
          <Loader2 className="w-6 h-6 text-primary animate-spin" aria-hidden="true" />
        </div>
        <div className="space-y-1">
          <p className="text-xs font-bold uppercase tracking-wider text-primary">
            {isCompleted ? 'Report Ready' : currentStage.label}
          </p>
          <h2 className="text-xl sm:text-2xl font-bold text-slate-900 tracking-tight">
            Generating Your Executive Brief
          </h2>
        </div>
        <p className="text-sm text-muted max-w-lg mx-auto leading-relaxed">
          {currentStage.detail}
        </p>

        <div className="max-w-md mx-auto pt-2 space-y-2">
          <div className="flex items-center justify-between text-xs font-medium text-muted tabular-nums">
            <span>Live multi-agent analysis running</span>
            <span>Elapsed: {elapsedSeconds}s</span>
          </div>
          <div className="h-1.5 w-full bg-muted-soft rounded-full overflow-hidden">
            <div className="h-full w-2/5 bg-primary rounded-full animate-pulse" />
          </div>
          <p className="text-[11px] text-muted">
            Single synchronous request &bull; Typical analysis completes in 40&ndash;110 seconds
          </p>
        </div>
      </div>

      {/* Honest Stage Overview List (No simulated green checkmarks) */}
      <div className="bg-slate-50/80 border border-slate-200/80 rounded-xl p-4 sm:p-5 space-y-3">
        <div className="flex items-center justify-between">
          <p className="text-xs font-semibold text-muted uppercase tracking-wider">
            Research &amp; Synthesis Stages
          </p>
          <span className="text-[11px] font-medium text-muted">Sequential Pipeline</span>
        </div>

        <ol className="grid grid-cols-1 sm:grid-cols-2 gap-2">
          {ORCHESTRATION_STAGES.map((stage, idx) => {
            const Icon = stage.icon;
            const isHighlighted = !isCompleted && idx === focusIdx;
            return (
              <li
                key={stage.key}
                className={`flex items-center gap-3 rounded-xl px-3.5 py-2.5 border transition ${
                  isHighlighted
                    ? 'bg-surface border-blue-200 shadow-sm'
                    : 'bg-surface/60 border-slate-200/70'
                }`}
              >
                <div
                  className={`w-7 h-7 rounded-lg border flex items-center justify-center flex-shrink-0 ${
                    isHighlighted
                      ? 'bg-primary-soft border-blue-200 text-primary'
                      : 'bg-slate-50 border-slate-200 text-slate-500'
                  }`}
                >
                  <Icon className="w-3.5 h-3.5" aria-hidden="true" />
                </div>
                <p className="text-xs font-medium text-slate-800 break-words flex-1">
                  {idx + 1}. {stage.label}
                </p>
              </li>
            );
          })}
        </ol>
      </div>
    </div>
  );
};

export default ValidationLoadingState;
