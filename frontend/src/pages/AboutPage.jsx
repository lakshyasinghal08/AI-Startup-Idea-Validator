import React from 'react';
import { Layers, Target, BookOpen, ExternalLink } from 'lucide-react';
import Card from '@/components/common/Card';

export const AboutPage = () => {
  return (
    <div className="max-w-4xl mx-auto py-4 space-y-8">
      {/* Header */}
      <div className="border-b border-slate-200 pb-5 space-y-1.5">
        <h1 className="text-2xl sm:text-3xl font-bold text-slate-900 tracking-tight">
          Methodology &amp; Platform Architecture
        </h1>
        <p className="text-sm sm:text-base text-slate-600">
          Evidence-grounded multi-agent intelligence built on FastAPI, Groq LPU inference, and Tavily Live Search
        </p>
      </div>

      {/* Main Narrative */}
      <div className="space-y-6">
        <Card
          title="Project Motivation"
          subtitle="Addressing the primary reason early-stage startups fail"
          icon={Target}
          iconClassName="text-rose-600 bg-rose-50 border-rose-100"
        >
          <div className="space-y-3 text-sm text-slate-700 leading-relaxed">
            <p>
              Over 90% of early-stage startups fail because they build products without verified market demand.
              Founders and evaluators frequently spend weeks conducting fragmented market sizing, ad-hoc
              competitor comparisons, and subjective SWOT exercises.
            </p>
            <p>
              The <strong>AI-Based Startup Idea Validator with Market Analysis Assistance</strong> accelerates
              early-stage evaluation using a coordinated multi-agent pipeline powered by live Tavily web search
              and high-speed Groq LLM reasoning.
            </p>
          </div>
        </Card>

        <Card
          title="Architectural Foundation"
          subtitle="Clean Architecture & Sequential Multi-Agent Orchestration"
          icon={Layers}
          iconClassName="text-blue-600 bg-blue-50 border-blue-100"
        >
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-5 text-sm text-slate-700">
            <div className="bg-slate-50 border border-slate-200/80 rounded-xl p-4 space-y-1">
              <h4 className="font-semibold text-slate-900">1. Presentation Layer</h4>
              <p className="text-xs sm:text-sm text-slate-600 leading-relaxed">
                Built with React 19, Vite, and Tailwind CSS for responsive, accessible desktop and mobile UX
                deployed on Vercel.
              </p>
            </div>

            <div className="bg-slate-50 border border-slate-200/80 rounded-xl p-4 space-y-1">
              <h4 className="font-semibold text-slate-900">2. FastAPI API Gateway</h4>
              <p className="text-xs sm:text-sm text-slate-600 leading-relaxed">
                Powered by FastAPI and Uvicorn on Render, enforcing Pydantic v2 request validation and consistent
                JSON envelopes.
              </p>
            </div>

            <div className="bg-slate-50 border border-slate-200/80 rounded-xl p-4 space-y-1">
              <h4 className="font-semibold text-slate-900">3. Sequential Multi-Agent Orchestrator</h4>
              <p className="text-xs sm:text-sm text-slate-600 leading-relaxed">
                Coordinates Idea, Search (Tavily), Market, Competitor, SWOT &amp; Risk, MVP Recommendation,
                Go-To-Market Strategy, and Conversational Advisor cleanly through shared PipelineContext.
              </p>
            </div>

            <div className="bg-slate-50 border border-slate-200/80 rounded-xl p-4 space-y-1">
              <h4 className="font-semibold text-slate-900">4. Evidence-First Guardrails</h4>
              <p className="text-xs sm:text-sm text-slate-600 leading-relaxed">
                Grounds market sizing and competitor profiles in live Tavily web intelligence without fabricated
                companies or placeholder metrics.
              </p>
            </div>
          </div>
        </Card>

        <Card
          title="Documentation & Source Repository"
          subtitle="Architecture specifications and open-source codebase"
          icon={BookOpen}
          iconClassName="text-emerald-600 bg-emerald-50 border-emerald-100"
        >
          <div className="text-sm text-slate-700 space-y-2.5">
            <p className="flex items-center gap-1.5">
              <strong className="text-slate-900">Maintainer:</strong>
              <a
                href="https://github.com/lakshyasinghal08"
                target="_blank"
                rel="noopener noreferrer"
                className="text-blue-600 hover:underline font-medium inline-flex items-center gap-1"
              >
                <span>Lakshya Singhal</span>
                <ExternalLink className="w-3 h-3" aria-hidden="true" />
              </a>
            </p>
            <p className="flex items-center gap-1.5">
              <strong className="text-slate-900">Source Code:</strong>
              <a
                href="https://github.com/lakshyasinghal08/AI-Startup-Idea-Validator"
                target="_blank"
                rel="noopener noreferrer"
                className="text-blue-600 hover:underline font-medium inline-flex items-center gap-1"
              >
                <span>lakshyasinghal08/AI-Startup-Idea-Validator</span>
                <ExternalLink className="w-3 h-3" aria-hidden="true" />
              </a>
            </p>
            <p className="flex items-center gap-1.5">
              <strong className="text-slate-900">Interactive API:</strong>
              <a
                href="https://ai-startup-idea-validator-rlfz.onrender.com/docs"
                target="_blank"
                rel="noopener noreferrer"
                className="text-blue-600 hover:underline font-medium inline-flex items-center gap-1"
              >
                <span>OpenAPI / Swagger Documentation</span>
                <ExternalLink className="w-3 h-3" aria-hidden="true" />
              </a>
            </p>
          </div>
        </Card>
      </div>
    </div>
  );
};

export default AboutPage;
