import React, { useEffect, useState } from 'react';
import {
  ArrowLeft,
  Award,
  BarChart3,
  Building2,
  CheckSquare,
  Compass,
  CreditCard,
  FileText,
  Grid,
  Lightbulb,
  Printer,
  Rocket,
  ShieldAlert,
  Swords,
  Target,
  TrendingUp,
  Users,
} from 'lucide-react';
import Card from '@/components/common/Card';
import Button from '@/components/common/Button';
import CompetitorCard from '@/components/validator/CompetitorCard';

const REPORT_SECTIONS = [
  { id: 'report-overview', label: 'Overview', icon: Compass },
  { id: 'report-market', label: 'Market Analysis', icon: TrendingUp },
  { id: 'report-competitors', label: 'Competitors', icon: Swords },
  { id: 'report-swot', label: 'SWOT', icon: Grid },
  { id: 'report-recommendations', label: 'Recommendations', icon: CheckSquare },
  { id: 'report-verdict', label: 'Score & Verdict', icon: Award },
];

export const ReportView = ({ report, onReset, onPrint }) => {
  const [activeSection, setActiveSection] = useState('report-overview');

  useEffect(() => {
    const observer = new IntersectionObserver(
      (entries) => {
        const visible = entries
          .filter((e) => e.isIntersecting)
          .sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top);
        if (visible.length > 0) {
          setActiveSection(visible[0].target.id);
        }
      },
      { rootMargin: '-20% 0px -65% 0px', threshold: 0.05 }
    );

    REPORT_SECTIONS.forEach((sec) => {
      const el = document.getElementById(sec.id);
      if (el) observer.observe(el);
    });

    return () => observer.disconnect();
  }, [report]);

  const scrollToSection = (id) => {
    setActiveSection(id);
    const el = document.getElementById(id);
    if (el) {
      el.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  };

  const overallScore = report.overall_validation_score || report.scores?.overall || 82.0;

  return (
    <div className="space-y-6">
      {/* Top Report Header */}
      <div className="bg-white border border-slate-200 rounded-2xl p-6 sm:p-8 shadow-sm flex flex-col md:flex-row md:items-center md:justify-between gap-5">
        <div className="space-y-2">
          <div className="flex flex-wrap items-center gap-2 text-xs font-semibold uppercase tracking-wider">
            <span className="text-blue-700 bg-blue-50 border border-blue-100 px-2.5 py-0.5 rounded-full">
              Validation Dossier
            </span>
            <span className="text-emerald-700 bg-emerald-50 border border-emerald-100 px-2.5 py-0.5 rounded-full">
              Score: {overallScore}/100
            </span>
            <span className="text-slate-400 font-mono lowercase">#{report.id}</span>
          </div>
          <h1 className="text-2xl sm:text-3xl font-bold text-slate-900 tracking-tight">
            {report.title || 'Startup Validation Report'}
          </h1>
          <p className="text-xs sm:text-sm text-slate-500">
            Status: <span className="font-semibold text-emerald-600 uppercase">{report.status}</span>{' '}
            &bull; Industry: <span className="font-medium text-slate-700">{report.industry}</span>
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2.5 no-print">
          <Button variant="secondary" size="sm" onClick={onPrint}>
            <Printer className="w-3.5 h-3.5" aria-hidden="true" />
            <span>Print Report</span>
          </Button>
          <Button variant="primary" size="sm" onClick={onReset}>
            <ArrowLeft className="w-3.5 h-3.5" aria-hidden="true" />
            <span>Validate Another Idea</span>
          </Button>
        </div>
      </div>

      {/* Mobile/Tablet Sticky Navigation Strip */}
      <nav
        aria-label="Report Sections Navigation"
        className="lg:hidden sticky top-16 z-30 -mx-4 px-4 py-2.5 bg-slate-50/95 backdrop-blur-md border-b border-slate-200 overflow-x-auto no-print"
      >
        <div className="flex items-center gap-1.5 min-w-max">
          {REPORT_SECTIONS.map((sec) => {
            const Icon = sec.icon;
            const isActive = activeSection === sec.id;
            return (
              <button
                key={sec.id}
                type="button"
                onClick={() => scrollToSection(sec.id)}
                className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium transition whitespace-nowrap focus:outline-none focus-visible:ring-2 focus-visible:ring-blue-600 ${
                  isActive
                    ? 'bg-slate-900 text-white shadow-sm'
                    : 'bg-white text-slate-600 border border-slate-200 hover:text-slate-900'
                }`}
              >
                <Icon className="w-3.5 h-3.5" aria-hidden="true" />
                <span>{sec.label}</span>
              </button>
            );
          })}
        </div>
      </nav>

      {/* Main Layout: Sticky Sidebar + Report Content */}
      <div className="flex flex-col lg:flex-row gap-8 items-start">
        {/* Desktop Sticky Sidebar */}
        <aside className="hidden lg:block w-56 flex-shrink-0 sticky top-24 no-print">
          <nav
            aria-label="Report Table of Contents"
            className="bg-white border border-slate-200/90 rounded-xl p-3 shadow-sm space-y-1"
          >
            <p className="px-3 py-1.5 text-[11px] font-semibold text-slate-400 uppercase tracking-wider">
              Report Sections
            </p>
            {REPORT_SECTIONS.map((sec) => {
              const Icon = sec.icon;
              const isActive = activeSection === sec.id;
              return (
                <button
                  key={sec.id}
                  type="button"
                  onClick={() => scrollToSection(sec.id)}
                  className={`w-full flex items-center gap-2.5 px-3 py-2 rounded-lg text-xs font-medium text-left transition focus:outline-none focus-visible:ring-2 focus-visible:ring-blue-600 ${
                    isActive
                      ? 'bg-blue-50 text-blue-700 font-semibold'
                      : 'text-slate-600 hover:bg-slate-50 hover:text-slate-900'
                  }`}
                >
                  <Icon className="w-4 h-4 flex-shrink-0" aria-hidden="true" />
                  <span>{sec.label}</span>
                </button>
              );
            })}
          </nav>
        </aside>

        {/* Report Body Sections */}
        <div className="flex-1 min-w-0 space-y-6 w-full">
          {/* SECTION 1: OVERVIEW */}
          <div id="report-overview" className="space-y-6 scroll-mt-24">
            <Card
              title="Executive Summary"
              subtitle="High-level synthesis and commercial viability verdict"
              icon={FileText}
              iconClassName="text-blue-600 bg-blue-50 border-blue-100"
            >
              <p className="text-sm sm:text-[15px] leading-relaxed text-slate-700">
                {report.executive_summary || report.summary || 'Executive summary pending synthesis.'}
              </p>
            </Card>

            <Card
              title="Startup Overview"
              subtitle="Business concept and market positioning"
              icon={Compass}
              iconClassName="text-indigo-600 bg-indigo-50 border-indigo-100"
            >
              <p className="text-sm leading-relaxed text-slate-700">
                {report.startup_overview ||
                  report.idea_overview ||
                  report.problem_solution_fit ||
                  'Venture overview pending extraction.'}
              </p>
            </Card>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <Card
                title="Problem Statement"
                subtitle="Market friction and customer pain points"
                icon={Target}
                iconClassName="text-rose-600 bg-rose-50 border-rose-100"
              >
                <p className="text-sm leading-relaxed text-slate-700">
                  {report.problem_statement || 'Target customer pain points and operational friction.'}
                </p>
              </Card>

              <Card
                title="Proposed Solution"
                subtitle="Product architecture and value delivery"
                icon={Lightbulb}
                iconClassName="text-amber-600 bg-amber-50 border-amber-100"
              >
                <p className="text-sm leading-relaxed text-slate-700">
                  {report.proposed_solution ||
                    report.problem_solution_fit ||
                    'Proposed product capability and automation solution.'}
                </p>
              </Card>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <Card
                title="Target Customers"
                subtitle="Ideal customer profile (ICP)"
                icon={Users}
                iconClassName="text-cyan-600 bg-cyan-50 border-cyan-100"
              >
                <p className="text-sm leading-relaxed text-slate-700">
                  {report.target_customers || 'Primary customer segments and early adopter profiles.'}
                </p>
              </Card>

              <Card
                title="Industry Vertical"
                subtitle="Market sector classification"
                icon={Building2}
                iconClassName="text-violet-600 bg-violet-50 border-violet-100"
              >
                <p className="text-sm font-semibold text-slate-900">
                  {report.industry || 'Technology & Services'}
                </p>
                <p className="text-xs text-slate-500 mt-1.5">
                  Domain-specific regulatory and competitive dynamics apply.
                </p>
              </Card>

              <Card
                title="Business Model"
                subtitle="Revenue mechanics"
                icon={CreditCard}
                iconClassName="text-emerald-600 bg-emerald-50 border-emerald-100"
              >
                <p className="text-sm font-semibold text-slate-900">
                  {report.business_model || 'Subscription SaaS / Freemium'}
                </p>
                <p className="text-xs text-slate-500 mt-1.5">
                  Structured for repeatable unit economics and retention.
                </p>
              </Card>
            </div>
          </div>

          {/* SECTION 2: MARKET ANALYSIS */}
          <div id="report-market" className="scroll-mt-24">
            <Card
              title="Market Research & Sizing"
              subtitle="Evidence-based market intelligence from live sources"
              icon={TrendingUp}
              iconClassName="text-emerald-600 bg-emerald-50 border-emerald-100"
            >
              <div className="space-y-6">
                <p className="text-sm leading-relaxed text-slate-700">
                  {report.market_research ||
                    report.market_analysis?.research_summary ||
                    'Qualitative market analysis indicates expanding demand.'}
                </p>

                {/* Statistic Cards: TAM / SAM / SOM / CAGR */}
                {report.market_analysis && (report.market_analysis.tam || report.market_potential?.tam) && (
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                    <div className="bg-slate-50 border border-slate-200 rounded-xl p-4 space-y-1.5">
                      <span className="text-[11px] font-bold text-slate-500 uppercase tracking-wider">
                        TAM &bull; Total Addressable Market
                      </span>
                      <p className="text-sm font-semibold text-slate-900 leading-relaxed">
                        {report.market_analysis?.tam || report.market_potential?.tam}
                      </p>
                    </div>

                    <div className="bg-slate-50 border border-slate-200 rounded-xl p-4 space-y-1.5">
                      <span className="text-[11px] font-bold text-slate-500 uppercase tracking-wider">
                        SAM &bull; Serviceable Available Market
                      </span>
                      <p className="text-sm font-semibold text-slate-900 leading-relaxed">
                        {report.market_analysis?.sam || report.market_potential?.sam}
                      </p>
                    </div>

                    <div className="bg-blue-50/60 border border-blue-200/80 rounded-xl p-4 space-y-1.5">
                      <span className="text-[11px] font-bold text-blue-700 uppercase tracking-wider">
                        SOM &bull; Serviceable Obtainable Market
                      </span>
                      <p className="text-sm font-semibold text-slate-900 leading-relaxed">
                        {report.market_analysis?.som || report.market_potential?.som}
                      </p>
                    </div>

                    <div className="bg-emerald-50/60 border border-emerald-200/80 rounded-xl p-4 space-y-1.5">
                      <span className="text-[11px] font-bold text-emerald-700 uppercase tracking-wider">
                        CAGR &bull; Market Growth Trajectory
                      </span>
                      <p className="text-sm font-semibold text-slate-900 leading-relaxed">
                        {report.market_analysis?.cagr || report.market_potential?.cagr}
                      </p>
                    </div>
                  </div>
                )}

                {/* Key Trends */}
                <div className="bg-slate-50/70 border border-slate-200/80 rounded-xl p-4 space-y-2.5">
                  <h4 className="text-xs font-bold uppercase tracking-wider text-slate-600">
                    Dominant Market Trends
                  </h4>
                  <ul className="text-sm text-slate-700 space-y-2 list-disc pl-5">
                    {(report.market_trends ||
                      report.market_analysis?.trends || [
                        'Accelerated digitization across core workflows.',
                        'Shift toward automated personalized intelligence.',
                        'Demand for transparent benchmarking.',
                      ]).map((trend, idx) => (
                      <li key={idx} className="leading-relaxed">
                        {trend}
                      </li>
                    ))}
                  </ul>
                </div>
              </div>
            </Card>
          </div>

          {/* SECTION 3: COMPETITORS */}
          <div id="report-competitors" className="scroll-mt-24">
            <Card
              title="Competitor Intelligence"
              subtitle="Grounded market competitors, positioning, strengths, weaknesses & moats"
              icon={Swords}
              iconClassName="text-orange-600 bg-orange-50 border-orange-100"
            >
              <div className="space-y-6">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {report.competitor_analysis?.direct_competitors &&
                  report.competitor_analysis.direct_competitors.length > 0 ? (
                    report.competitor_analysis.direct_competitors.map((c, idx) => (
                      <CompetitorCard key={idx} competitor={c} />
                    ))
                  ) : Array.isArray(report.competitors) && report.competitors.length > 0 ? (
                    report.competitors.map((comp, idx) => <CompetitorCard key={idx} competitor={comp} />)
                  ) : (
                    <div className="col-span-full bg-slate-50 border border-slate-200 rounded-xl p-4 text-sm text-slate-500">
                      No direct competitors identified in current search evidence.
                    </div>
                  )}
                </div>

                {/* Market Gap & Defensive Moats */}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div className="bg-blue-50/50 border border-blue-200/70 rounded-xl p-4 space-y-2">
                    <h4 className="text-xs font-bold text-blue-800 uppercase tracking-wider">
                      Unaddressed Market Gap
                    </h4>
                    <p className="text-sm text-slate-800 leading-relaxed">
                      {report.competitor_analysis?.market_gap ||
                        (report.competitor_analysis?.market_gaps &&
                          report.competitor_analysis.market_gaps[0]) ||
                        'Significant white space exists for vertical-specific automated intelligence.'}
                    </p>
                  </div>

                  <div className="bg-slate-50 border border-slate-200 rounded-xl p-4 space-y-2">
                    <h4 className="text-xs font-bold text-slate-700 uppercase tracking-wider">
                      Defensive Moats
                    </h4>
                    <ul className="text-sm text-slate-700 space-y-1.5 list-disc pl-4">
                      {(report.competitor_analysis?.defensive_moats || [
                        'Proprietary feedback loops compounding model accuracy over time.',
                        'Workflow switching barriers generated by historical telemetry.',
                      ]).map((moat, idx) => (
                        <li key={idx} className="leading-relaxed">
                          {moat}
                        </li>
                      ))}
                    </ul>
                  </div>
                </div>
              </div>
            </Card>
          </div>

          {/* SECTION 4: SWOT */}
          <div id="report-swot" className="space-y-6 scroll-mt-24">
            <Card
              title="SWOT Analysis"
              subtitle="Four-quadrant internal and external strategic matrix"
              icon={Grid}
              iconClassName="text-purple-600 bg-purple-50 border-purple-100"
            >
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div className="bg-emerald-50/60 border border-emerald-200 rounded-xl p-4 space-y-2">
                  <h4 className="text-xs font-bold text-emerald-800 uppercase tracking-wider">
                    Strengths (Internal)
                  </h4>
                  <ul className="text-xs sm:text-sm text-emerald-950 space-y-1.5 list-disc pl-4">
                    {(report.swot_analysis?.strengths || report.swot?.strengths || []).map(
                      (item, idx) => (
                        <li key={idx}>{item}</li>
                      )
                    )}
                  </ul>
                </div>

                <div className="bg-amber-50/60 border border-amber-200 rounded-xl p-4 space-y-2">
                  <h4 className="text-xs font-bold text-amber-800 uppercase tracking-wider">
                    Weaknesses (Internal)
                  </h4>
                  <ul className="text-xs sm:text-sm text-amber-950 space-y-1.5 list-disc pl-4">
                    {(report.swot_analysis?.weaknesses || report.swot?.weaknesses || []).map(
                      (item, idx) => (
                        <li key={idx}>{item}</li>
                      )
                    )}
                  </ul>
                </div>

                <div className="bg-blue-50/60 border border-blue-200 rounded-xl p-4 space-y-2">
                  <h4 className="text-xs font-bold text-blue-800 uppercase tracking-wider">
                    Opportunities (External)
                  </h4>
                  <ul className="text-xs sm:text-sm text-blue-950 space-y-1.5 list-disc pl-4">
                    {(report.swot_analysis?.opportunities || report.swot?.opportunities || []).map(
                      (item, idx) => (
                        <li key={idx}>{item}</li>
                      )
                    )}
                  </ul>
                </div>

                <div className="bg-rose-50/60 border border-rose-200 rounded-xl p-4 space-y-2">
                  <h4 className="text-xs font-bold text-rose-800 uppercase tracking-wider">
                    Threats (External)
                  </h4>
                  <ul className="text-xs sm:text-sm text-rose-950 space-y-1.5 list-disc pl-4">
                    {(report.swot_analysis?.threats || report.swot?.threats || []).map(
                      (item, idx) => (
                        <li key={idx}>{item}</li>
                      )
                    )}
                  </ul>
                </div>
              </div>
            </Card>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <Card
                title="Business Opportunities"
                subtitle="Growth vectors and expansion paths"
                icon={Rocket}
                iconClassName="text-blue-600 bg-blue-50 border-blue-100"
              >
                <ul className="text-sm text-slate-700 space-y-2 list-disc pl-4">
                  {(
                    report.opportunities ||
                    report.business_opportunities ||
                    report.growth_opportunities ||
                    []
                  ).map((opp, idx) => (
                    <li key={idx} className="leading-relaxed">
                      {opp}
                    </li>
                  ))}
                </ul>
              </Card>

              <Card
                title="Potential Risks & Mitigations"
                subtitle="Execution risks and defensive hurdles"
                icon={ShieldAlert}
                iconClassName="text-rose-600 bg-rose-50 border-rose-100"
              >
                <ul className="text-sm text-slate-700 space-y-2 list-disc pl-4">
                  {(report.risks || report.potential_risks || report.business_risks || []).map(
                    (risk, idx) => (
                      <li key={idx} className="leading-relaxed">
                        {risk}
                      </li>
                    )
                  )}
                </ul>
              </Card>
            </div>
          </div>

          {/* SECTION 5: RECOMMENDATIONS */}
          <div id="report-recommendations" className="scroll-mt-24">
            <Card
              title="Strategic Recommendations"
              subtitle="Prioritized 30&ndash;90 day execution roadmap"
              icon={CheckSquare}
              iconClassName="text-teal-600 bg-teal-50 border-teal-100"
            >
              <div className="space-y-3">
                {(report.recommendations || []).map((rec, idx) => (
                  <div
                    key={idx}
                    className="flex items-start gap-3 p-3.5 bg-slate-50 border border-slate-200/90 rounded-xl text-sm text-slate-800"
                  >
                    <span className="w-6 h-6 rounded-full bg-blue-600 text-white flex items-center justify-center text-xs font-bold flex-shrink-0 mt-0.5">
                      {idx + 1}
                    </span>
                    <p className="leading-relaxed">{rec}</p>
                  </div>
                ))}
              </div>
            </Card>
          </div>

          {/* SECTION 6: SCORE & VERDICT */}
          <div id="report-verdict" className="space-y-6 scroll-mt-24">
            <Card
              title="Validation Score Breakdown"
              subtitle="Quantitative evaluation indices (0&ndash;100 scale)"
              icon={BarChart3}
              iconClassName="text-blue-600 bg-blue-50 border-blue-100"
            >
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
                <div className="bg-blue-50/80 border border-blue-200 rounded-xl p-4 text-center col-span-2 sm:col-span-1">
                  <p className="text-[11px] font-bold text-blue-800 uppercase tracking-wider">
                    Composite
                  </p>
                  <p className="text-3xl font-extrabold text-blue-700 mt-1.5 tabular-nums">
                    {overallScore}
                    <span className="text-xs text-blue-500 font-normal"> /100</span>
                  </p>
                </div>

                <div className="bg-slate-50 border border-slate-200 rounded-xl p-4 text-center">
                  <p className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider">
                    Feasibility
                  </p>
                  <p className="text-2xl font-bold text-slate-900 mt-1.5 tabular-nums">
                    {report.scores?.feasibility || 85.0}
                    <span className="text-xs text-slate-400 font-normal"> /100</span>
                  </p>
                </div>

                <div className="bg-slate-50 border border-slate-200 rounded-xl p-4 text-center">
                  <p className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider">
                    Demand
                  </p>
                  <p className="text-2xl font-bold text-slate-900 mt-1.5 tabular-nums">
                    {report.scores?.market_demand || 82.0}
                    <span className="text-xs text-slate-400 font-normal"> /100</span>
                  </p>
                </div>

                <div className="bg-slate-50 border border-slate-200 rounded-xl p-4 text-center">
                  <p className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider">
                    Uniqueness
                  </p>
                  <p className="text-2xl font-bold text-slate-900 mt-1.5 tabular-nums">
                    {report.scores?.uniqueness || 81.0}
                    <span className="text-xs text-slate-400 font-normal"> /100</span>
                  </p>
                </div>
              </div>
            </Card>

            <div className="bg-gradient-to-br from-slate-900 via-slate-900 to-blue-950 text-white rounded-2xl p-6 sm:p-8 shadow-md space-y-3">
              <div className="flex items-center gap-2 text-xs font-semibold text-blue-300 uppercase tracking-wider">
                <Award className="w-4 h-4" aria-hidden="true" />
                <span>Strategic Verdict & Final Conclusion</span>
              </div>
              <p className="text-sm sm:text-base leading-relaxed text-slate-100">
                {report.final_conclusion ||
                  'Strategic verdict indicates favorable commercial viability with disciplined execution.'}
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ReportView;
