import React, { useCallback, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { ArrowRight, Target, TrendingUp, Swords, Layers, Rocket, MessageSquare, Sparkles } from 'lucide-react';
import Button from '@/components/common/Button';
import Card from '@/components/common/Card';
import IdeaInputCard from '@/components/validator/IdeaInputCard';
import WritingTipsCard from '@/components/validator/WritingTipsCard';

export const HomePage = () => {
  const navigate = useNavigate();
  const [heroIdea, setHeroIdea] = useState('');

  const handleHeroSubmit = useCallback(
    (e) => {
      e.preventDefault();
      if (!heroIdea.trim()) return;
      navigate('/validator', { state: { initialIdea: heroIdea, autoSubmit: true } });
    },
    [heroIdea, navigate]
  );

  const features = [
    {
      icon: Target,
      iconClass: 'text-blue-600 bg-blue-50 border-blue-100',
      title: 'Problem-Solution Fit',
      description:
        'Structures your startup proposition into clear customer personas, monetization mechanics, and value drivers.',
    },
    {
      icon: TrendingUp,
      iconClass: 'text-emerald-600 bg-emerald-50 border-emerald-100',
      title: 'Live Market Sizing (TAM/SAM/SOM)',
      description:
        'Queries real-time web intelligence via Tavily to surface industry sizing, growth trajectories (CAGR), and trends.',
    },
    {
      icon: Swords,
      iconClass: 'text-orange-600 bg-orange-50 border-orange-100',
      title: 'Real Competitor Intelligence',
      description:
        'Discovers existing market players with live evidence, comparing pricing, strengths, weaknesses, and defensive moats.',
    },
    {
      icon: Layers,
      iconClass: 'text-purple-600 bg-purple-50 border-purple-100',
      title: 'SWOT & Lean MVP Roadmap',
      description:
        'Synthesizes an evidence-backed SWOT risk matrix plus prioritized MoSCoW MVP features, tech stack, and pilot KPIs.',
    },
    {
      icon: Rocket,
      iconClass: 'text-indigo-600 bg-indigo-50 border-indigo-100',
      title: 'Go-To-Market Launch Playbook',
      description:
        'Generates a capital-efficient ICP, beachhead wedge, pricing tiers, acquisition channels, and First 100 Customers roadmap.',
    },
    {
      icon: MessageSquare,
      iconClass: 'text-teal-600 bg-teal-50 border-teal-100',
      title: 'Conversational AI Startup Advisor',
      description:
        'Ask multi-turn follow-up questions grounded strictly in your cached validation dossier without re-running web searches.',
    },
  ];

  const steps = [
    {
      step: '01',
      title: 'Describe Your Concept',
      description:
        'Share a plain-English summary of the startup idea, target users, or problem you want to solve.',
    },
    {
      step: '02',
      title: '8-Stage Sequential Pipeline',
      description:
        'ValidationOrchestrator runs Idea, Search (Tavily), Market, Competitor, SWOT, MVP Recommendation, and Go-To-Market agents.',
    },
    {
      step: '03',
      title: 'Explore, Export & Ask Advisor',
      description:
        'Inspect interactive dashboard cards, export as Markdown or PDF, and ask follow-up strategy questions via Conversational Advisor.',
    },
  ];

  return (
    <div className="space-y-16 sm:space-y-20 py-4 sm:py-8">
      {/* Hero Section with Interactive Input Card */}
      <section className="relative">
        <div className="max-w-4xl mx-auto text-center space-y-6">
          <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-white border border-slate-200 shadow-sm text-slate-700 text-xs font-medium">
            <Sparkles className="w-3.5 h-3.5 text-blue-600" aria-hidden="true" />
            <span>Evidence-Grounded Venture Strategy Workspace</span>
          </div>

          <h1 className="text-3xl sm:text-5xl lg:text-6xl font-bold tracking-tight text-slate-900 leading-[1.12]">
            Validate Your Startup Idea with{' '}
            <span className="text-blue-600">Live Market Intelligence</span>
          </h1>

          <p className="text-base sm:text-lg text-slate-600 leading-relaxed max-w-2xl mx-auto">
            Turn a plain-English idea into an investor-grade 14-section dossier: real competitors,
            grounded market sizing, prioritized actions, MVP scope, and Go-To-Market playbook.
          </p>
        </div>

        {/* Interactive Hero Input Card */}
        <div className="max-w-3xl mx-auto mt-10 space-y-6">
          <IdeaInputCard
            ideaText={heroIdea}
            onChangeIdea={setHeroIdea}
            onSubmit={handleHeroSubmit}
            compact
          />
          <WritingTipsCard compact />
        </div>
      </section>

      {/* Sample Report Preview */}
      <section className="max-w-5xl mx-auto space-y-4">
        <div className="text-center space-y-1">
          <p className="text-xs font-bold uppercase tracking-wider text-blue-700">
            Example Output Preview
          </p>
          <h2 className="text-xl sm:text-2xl font-bold text-slate-900 tracking-tight">
            From Raw Idea to Actionable Executive Dossier
          </h2>
        </div>

        <div className="bg-white border border-slate-200/90 rounded-2xl p-5 sm:p-6 shadow-sm space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-3.5">
            <div>
              <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
                Sample Report &bull; Healthcare SaaS
              </p>
              <h3 className="text-lg font-bold text-slate-900">ClinicTriage AI</h3>
            </div>
            <div className="flex flex-wrap items-center gap-2">
              <span className="text-xs font-bold px-3 py-1 rounded-full bg-emerald-50 text-emerald-800 border border-emerald-200">
                Verdict: Proceed
              </span>
              <span className="text-xs font-semibold px-2.5 py-1 rounded-full bg-slate-100 text-slate-700 border border-slate-200">
                Viability: 86/100
              </span>
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs">
            <div className="rounded-xl border border-slate-200 bg-slate-50/70 p-3.5 space-y-1">
              <p className="font-bold uppercase tracking-wider text-slate-500">Market &amp; Competitors</p>
              <p className="text-slate-800 leading-relaxed">
                $7.8B category &bull; 15.2% CAGR. Outperforms $350/mo legacy portals on self-serve speed.
              </p>
            </div>
            <div className="rounded-xl border border-blue-200/80 bg-blue-50/40 p-3.5 space-y-1">
              <p className="font-bold uppercase tracking-wider text-blue-800">P0 First Priority</p>
              <p className="text-slate-800 leading-relaxed">
                Launch Guided CSV Intake Importer in 3 weeks to eliminate clinic onboarding friction.
              </p>
            </div>
            <div className="rounded-xl border border-emerald-200/80 bg-emerald-50/40 p-3.5 space-y-1">
              <p className="font-bold uppercase tracking-wider text-emerald-800">Next 7-Day Action</p>
              <p className="text-slate-800 leading-relaxed">
                Interview 10 outpatient clinic managers and validate $149/mo pilot tier acceptance.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Capabilities Grid */}
      <section className="space-y-8 max-w-6xl mx-auto">
        <div className="text-center max-w-2xl mx-auto space-y-2">
          <h2 className="text-2xl sm:text-3xl font-bold text-slate-900 tracking-tight">
            Built Like a Modern AI Strategy Partner
          </h2>
          <p className="text-sm sm:text-base text-slate-600">
            Every claim is grounded in live web evidence and structured multi-stage reasoning.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {features.map((feature) => (
            <Card
              key={feature.title}
              title={feature.title}
              icon={feature.icon}
              iconClassName={feature.iconClass}
              className="hover:border-slate-300 transition"
            >
              <p className="text-sm text-slate-600 leading-relaxed">{feature.description}</p>
            </Card>
          ))}
        </div>
      </section>

      {/* How It Works */}
      <section className="bg-white border border-slate-200/90 rounded-2xl p-8 sm:p-10 max-w-6xl mx-auto shadow-sm space-y-8">
        <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 border-b border-slate-100 pb-6">
          <div className="space-y-1.5">
            <h2 className="text-2xl font-bold text-slate-900 tracking-tight">How the Pipeline Works</h2>
            <p className="text-sm text-slate-600">
              A transparent, sequential multi-agent workflow built for founders and evaluators.
            </p>
          </div>
          <Link to="/validator" className="flex-shrink-0">
            <Button variant="secondary" size="sm">
              <span>Open Full Validator</span>
              <ArrowRight className="w-3.5 h-3.5" aria-hidden="true" />
            </Button>
          </Link>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {steps.map((item) => (
            <div
              key={item.step}
              className="bg-slate-50/70 border border-slate-200/80 rounded-xl p-6 space-y-3"
            >
              <span className="inline-flex items-center px-2.5 py-0.5 rounded-md text-xs font-bold bg-blue-50 text-blue-700 border border-blue-100 tracking-wider">
                STEP {item.step}
              </span>
              <h3 className="text-base font-semibold text-slate-900">{item.title}</h3>
              <p className="text-sm text-slate-600 leading-relaxed">{item.description}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Bottom CTA */}
      <section className="bg-slate-900 text-white rounded-2xl p-8 sm:p-12 max-w-5xl mx-auto text-center space-y-5 shadow-md">
        <h2 className="text-2xl sm:text-3xl font-bold tracking-tight">
          Ready to Stress-Test Your Next Idea?
        </h2>
        <p className="text-sm sm:text-base text-slate-300 max-w-xl mx-auto">
          Run your startup concept through our live Groq + Tavily validation pipeline in under a minute.
        </p>
        <div className="pt-1">
          <Link to="/validator">
            <Button variant="accent" size="lg">
              <span>Start Validation Now</span>
              <ArrowRight className="w-4 h-4" aria-hidden="true" />
            </Button>
          </Link>
        </div>
      </section>
    </div>
  );
};

export default HomePage;
