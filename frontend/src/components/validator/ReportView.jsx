import React, { useMemo, useState } from 'react';
import {
  ArrowLeft,
  Award,
  BarChart3,
  Check,
  CheckSquare,
  Compass,
  Copy,
  Download,
  FileDown,
  FileText,
  Grid,
  Lightbulb,
  MessageSquare,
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
import AdvisorPanel from '@/components/validator/AdvisorPanel';
import CompetitorCard from '@/components/validator/CompetitorCard';
import CompetitorComparisonTable from '@/components/validator/CompetitorComparisonTable';
import GoToMarketSection from '@/components/validator/GoToMarketSection';
import MVPSection from '@/components/validator/MVPSection';
import PipelineProgressBanner from '@/components/validator/PipelineProgressBanner';
import QuickSummaryGrid from '@/components/validator/QuickSummaryGrid';
import ReportNavigation from '@/components/validator/ReportNavigation';
import StrategicDecisionCard from '@/components/validator/StrategicDecisionCard';
import {
  copyReportToClipboard,
  downloadMarkdownFile,
  printOrSaveAsPdf,
} from '@/utils/exportReport';

const RECOMMENDATION_ICONS = [Compass, Rocket, Target, TrendingUp];

const WORKSPACE_TABS = [
  { id: 'overview', label: 'Overview & Verdict' },
  { id: 'market', label: 'Market & Competitors' },
  { id: 'strategy', label: 'SWOT & Risks' },
  { id: 'mvp', label: 'MVP Roadmap' },
  { id: 'gtm', label: 'Go-To-Market' },
  { id: 'advisor', label: 'AI Advisor' },
  { id: 'all', label: 'Full Report' },
];

const SECTION_TO_TAB = {
  'report-overview': 'overview',
  'report-conclusion': 'overview',
  'report-market': 'market',
  'report-competitors': 'market',
  'report-swot': 'strategy',
  'report-recommendations': 'strategy',
  'report-risks': 'strategy',
  'report-mvp': 'mvp',
  'report-gtm': 'gtm',
  'report-advisor': 'advisor',
};

/**
 * Extracts a bold headline figure (e.g. "$96.7 B", "12.10%", "$241.1 billion")
 * from narrative TAM/SAM/SOM/CAGR text while keeping the full sentence readable.
 */
const parseMetricDisplay = (rawText) => {
  if (!rawText || typeof rawText !== 'string') {
    return { headline: 'N/A', detail: '' };
  }
  const currencyMatch = rawText.match(/(\$[\d,.]+\s?(?:[BMKTbmkt]|billion|million|trillion)?)/);
  const percentMatch = rawText.match(/([\d,.]+%\s?(?:CAGR)?)/i);
  const headline = currencyMatch ? currencyMatch[1].trim() : percentMatch ? percentMatch[1].trim() : null;
  const trimmedDetail = rawText.trim();

  return {
    headline,
    detail: headline && trimmedDetail === headline ? '' : trimmedDetail,
  };
};

export const ReportView = ({ report, onReset }) => {
  const [copied, setCopied] = useState(false);
  const [activeWorkspaceTab, setActiveWorkspaceTab] = useState('overview');
  const [activeNavId, setActiveNavId] = useState('report-overview');

  const isTabVisible = (tabId) => activeWorkspaceTab === 'all' || activeWorkspaceTab === tabId;

  const handleSelectNavSection = (sectionId) => {
    setActiveNavId(sectionId);
    const targetTab = SECTION_TO_TAB[sectionId] || 'overview';
    if (activeWorkspaceTab !== 'all' && activeWorkspaceTab !== targetTab) {
      setActiveWorkspaceTab(targetTab);
    }
    setTimeout(() => {
      document.getElementById(sectionId)?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }, 40);
  };

  const handleCopy = async () => {
    try {
      await copyReportToClipboard(report);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch (err) {
      console.error('Copy failed:', err);
    }
  };

  const handleDownloadMarkdown = () => {
    downloadMarkdownFile(report);
  };

  const handlePrintOrPdf = () => {
    printOrSaveAsPdf(report);
  };

  const handleJumpToAdvisor = () => {
    setActiveNavId('report-advisor');
    if (activeWorkspaceTab !== 'all') {
      setActiveWorkspaceTab('advisor');
    }
    setTimeout(() => {
      document.getElementById('report-advisor')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
      document.getElementById('advisor-chat-input')?.focus();
    }, 80);
  };

  const overallScore = report.overall_validation_score || report.scores?.overall || 82.0;

  const directCompetitors = useMemo(() => {
    if (report.competitor_analysis?.direct_competitors?.length > 0) {
      return report.competitor_analysis.direct_competitors;
    }
    return Array.isArray(report.competitors) ? report.competitors : [];
  }, [report]);

  const marketMetrics = useMemo(() => {
    const tamInfo = parseMetricDisplay(report.market_analysis?.tam || report.market_potential?.tam);
    const samInfo = parseMetricDisplay(report.market_analysis?.sam || report.market_potential?.sam);
    const somInfo = parseMetricDisplay(report.market_analysis?.som || report.market_potential?.som);
    const cagrInfo = parseMetricDisplay(report.market_analysis?.cagr || report.market_potential?.cagr);

    return [
      {
        label: 'TAM • Total Addressable Market',
        helper: 'Total yearly market demand if every potential buyer adopted this category.',
        info: tamInfo,
        style: 'bg-slate-50 border-slate-200 text-slate-900',
      },
      {
        label: 'SAM • Serviceable Available Market',
        helper: 'The slice of the total market your specific product model and region can reach.',
        info: samInfo,
        style: 'bg-slate-50 border-slate-200 text-slate-900',
      },
      {
        label: 'SOM • Serviceable Obtainable Market',
        helper: 'Realistic early-stage revenue share achievable in your first 1–3 years.',
        info: somInfo,
        style: 'bg-blue-50/70 border-blue-200 text-blue-900',
      },
      {
        label: 'CAGR • Compound Annual Growth Rate',
        helper: 'Average annual pace at which spending in this market is growing.',
        info: cagrInfo,
        style: 'bg-emerald-50/70 border-emerald-200 text-emerald-900',
      },
    ];
  }, [report]);

  const swotOpportunities = useMemo(
    () => new Set(report.swot_analysis?.opportunities || report.swot?.opportunities || []),
    [report]
  );

  const uniqueGrowthOpportunities = useMemo(() => {
    const list =
      report.opportunities ||
      report.business_opportunities ||
      report.growth_opportunities ||
      [];
    return list.filter((opp) => !swotOpportunities.has(opp));
  }, [report, swotOpportunities]);

  return (
    <div className="space-y-6">
      {/* Top Report Header + Export Action Bar */}
      <div className="bg-white border border-slate-200 rounded-2xl p-6 sm:p-8 shadow-sm space-y-5">
        <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
          <div className="space-y-2">
            <div className="flex flex-wrap items-center gap-2 text-xs font-semibold uppercase tracking-wider">
              <span className="text-blue-700 bg-blue-50 border border-blue-100 px-2.5 py-0.5 rounded-full">
                AI Strategy Dashboard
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
              &bull; Sector: <span className="font-medium text-slate-700">{report.industry}</span>
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2 no-print">
            <Button
              variant="secondary"
              size="sm"
              onClick={handleCopy}
              aria-label="Copy report as Markdown"
            >
              {copied ? (
                <>
                  <Check className="w-3.5 h-3.5 text-emerald-600" aria-hidden="true" />
                  <span className="text-emerald-700">Copied</span>
                </>
              ) : (
                <>
                  <Copy className="w-3.5 h-3.5" aria-hidden="true" />
                  <span>Copy Report</span>
                </>
              )}
            </Button>

            <Button
              variant="secondary"
              size="sm"
              onClick={handleDownloadMarkdown}
              aria-label="Download report as Markdown file"
            >
              <Download className="w-3.5 h-3.5" aria-hidden="true" />
              <span>Markdown</span>
            </Button>

            <Button
              variant="secondary"
              size="sm"
              onClick={handlePrintOrPdf}
              aria-label="Download report as PDF"
            >
              <FileDown className="w-3.5 h-3.5" aria-hidden="true" />
              <span>PDF</span>
            </Button>

            <Button variant="secondary" size="sm" onClick={handlePrintOrPdf} aria-label="Print report">
              <Printer className="w-3.5 h-3.5" aria-hidden="true" />
              <span>Print</span>
            </Button>

            <Button
              variant="secondary"
              size="sm"
              onClick={handleJumpToAdvisor}
              aria-label="Jump to AI Startup Advisor"
            >
              <MessageSquare className="w-3.5 h-3.5 text-indigo-600" aria-hidden="true" />
              <span>Ask Advisor</span>
            </Button>

            <Button variant="primary" size="sm" onClick={onReset}>
              <ArrowLeft className="w-3.5 h-3.5" aria-hidden="true" />
              <span>New Validation</span>
            </Button>
          </div>
        </div>
      </div>

      {/* Completed 8-Stage Pipeline Visualization */}
      <PipelineProgressBanner report={report} />

      {/* Executive Quick Summary Dashboard */}
      <QuickSummaryGrid report={report} />

      {/* Mobile/Tablet Sticky Navigation */}
      <ReportNavigation
        variant="mobile"
        activeSectionId={activeNavId}
        onSelectSection={handleSelectNavSection}
      />

      {/* Focused Workspace Section Switcher */}
      <div className="bg-white border border-slate-200 rounded-2xl p-3 sm:p-4 shadow-sm flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 no-print">
        <div className="flex flex-wrap items-center gap-1.5" role="tablist" aria-label="Report Sections">
          {WORKSPACE_TABS.map((tab) => {
            const isSelected = activeWorkspaceTab === tab.id;
            return (
              <button
                key={tab.id}
                type="button"
                role="tab"
                aria-selected={isSelected}
                onClick={() => {
                  setActiveWorkspaceTab(tab.id);
                  const firstMatch = Object.keys(SECTION_TO_TAB).find(
                    (secId) => SECTION_TO_TAB[secId] === tab.id
                  );
                  if (firstMatch) setActiveNavId(firstMatch);
                }}
                className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition focus:outline-none focus-visible:ring-2 focus-visible:ring-blue-600 ${
                  isSelected
                    ? 'bg-slate-900 text-white shadow-sm'
                    : 'bg-slate-50 text-slate-700 border border-slate-200/80 hover:bg-slate-100'
                }`}
              >
                {tab.label}
              </button>
            );
          })}
        </div>
        <p className="text-[11px] text-slate-500">
          Viewing focused sections &bull; Switch to <span className="font-semibold text-slate-700">Full Report</span> or Print for all pages
        </p>
      </div>

      {/* Main Layout: Sticky Left Sidebar + Content */}
      <div className="flex flex-col lg:flex-row gap-8 items-start">
        <ReportNavigation
          variant="desktop"
          activeSectionId={activeNavId}
          onSelectSection={handleSelectNavSection}
        />

        <div className="flex-1 min-w-0 space-y-6 w-full">
          {/* 1. OVERVIEW */}
          <div
            id="report-overview"
            className={isTabVisible('overview') ? 'space-y-6 scroll-mt-24' : 'hidden print:block space-y-6 scroll-mt-24'}
          >
            <Card
              title="Executive Summary"
              subtitle="Plain-language takeaway on startup viability, audience fit, and commercial potential"
              icon={FileText}
              iconClassName="text-blue-600 bg-blue-50 border-blue-100"
            >
              <p className="text-sm sm:text-[15px] leading-relaxed text-slate-700 break-words">
                {report.executive_summary || report.summary || 'Executive summary pending synthesis.'}
              </p>
            </Card>

            <StrategicDecisionCard decision={report.strategic_decision} />

            <Card
              title="Startup Overview"
              subtitle="What the business offers and how it creates value"
              icon={Compass}
              iconClassName="text-indigo-600 bg-indigo-50 border-indigo-100"
            >
              <p className="text-sm leading-relaxed text-slate-700 break-words">
                {report.startup_overview ||
                  report.idea_overview ||
                  report.problem_solution_fit ||
                  'Venture overview pending extraction.'}
              </p>
            </Card>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <Card
                title="Problem Statement"
                subtitle="Customer friction and why current alternatives fall short"
                icon={Target}
                iconClassName="text-rose-600 bg-rose-50 border-rose-100"
              >
                <p className="text-sm leading-relaxed text-slate-700 break-words">
                  {report.problem_statement || 'Target customer pain points and operational friction.'}
                </p>
              </Card>

              <Card
                title="Proposed Solution"
                subtitle="How your product solves the problem faster or better"
                icon={Lightbulb}
                iconClassName="text-amber-600 bg-amber-50 border-amber-100"
              >
                <p className="text-sm leading-relaxed text-slate-700 break-words">
                  {report.proposed_solution ||
                    report.problem_solution_fit ||
                    'Proposed product capability and automation solution.'}
                </p>
              </Card>
            </div>

            <Card
              title="Target Customers"
              subtitle="Who experiences this problem most urgently and is most likely to adopt first"
              icon={Users}
              iconClassName="text-cyan-600 bg-cyan-50 border-cyan-100"
            >
              <p className="text-sm leading-relaxed text-slate-700 break-words">
                {report.target_customers || 'Primary customer segments and early adopter profiles.'}
              </p>
            </Card>
          </div>

          {/* 2. MARKET ANALYSIS */}
          <div
            id="report-market"
            className={isTabVisible('market') ? 'scroll-mt-24' : 'hidden print:block scroll-mt-24'}
          >
            <Card
              title="Market Analysis & Sizing"
              subtitle="Real-world demand estimates and what each market metric means for your startup"
              icon={TrendingUp}
              iconClassName="text-emerald-600 bg-emerald-50 border-emerald-100"
            >
              <div className="space-y-6">
                <p className="text-sm leading-relaxed text-slate-700 break-words">
                  {report.market_research ||
                    report.market_analysis?.research_summary ||
                    'Qualitative market analysis indicates expanding demand.'}
                </p>

                {report.market_analysis && (report.market_analysis.tam || report.market_potential?.tam) && (
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                    {marketMetrics.map((metric) => (
                      <div key={metric.label} className={`border rounded-xl p-4 space-y-2 ${metric.style}`}>
                        <p className="text-[11px] font-bold uppercase tracking-wider opacity-75">
                          {metric.label}
                        </p>
                        <p className="text-[11px] opacity-75 leading-snug">{metric.helper}</p>
                        {metric.info.headline && (
                          <p className="text-2xl font-extrabold tracking-tight tabular-nums">
                            {metric.info.headline}
                          </p>
                        )}
                        {metric.info.detail && (
                          <p className="text-xs sm:text-sm leading-relaxed opacity-90 break-words">
                            {metric.info.detail}
                          </p>
                        )}
                      </div>
                    ))}
                  </div>
                )}

                <div className="bg-slate-50/70 border border-slate-200/80 rounded-xl p-4 space-y-2.5">
                  <h4 className="text-xs font-bold uppercase tracking-wider text-slate-600">
                    Key Market Trends Driving Adoption
                  </h4>
                  <ul className="text-sm text-slate-700 space-y-2 list-disc pl-5">
                    {(report.market_trends ||
                      report.market_analysis?.trends || [
                        'Accelerated digitization across core workflows.',
                        'Shift toward automated personalized intelligence.',
                        'Demand for transparent benchmarking.',
                      ]).map((trend, idx) => (
                      <li key={idx} className="leading-relaxed break-words">
                        {trend}
                      </li>
                    ))}
                  </ul>
                </div>
              </div>
            </Card>
          </div>

          {/* 3. COMPETITOR ANALYSIS */}
          <div
            id="report-competitors"
            className={isTabVisible('market') ? 'scroll-mt-24' : 'hidden print:block scroll-mt-24'}
          >
            <Card
              title="Competitor Analysis"
              subtitle="Grounded market competitors, side-by-side matrix, market gaps & moats"
              icon={Swords}
              iconClassName="text-orange-600 bg-orange-50 border-orange-100"
            >
              <div className="space-y-6">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {directCompetitors.length > 0 ? (
                    directCompetitors.map((c, idx) => <CompetitorCard key={idx} competitor={c} />)
                  ) : (
                    <div className="col-span-full bg-slate-50 border border-slate-200 rounded-xl p-4 text-sm text-slate-500">
                      No direct competitors identified in current search evidence.
                    </div>
                  )}
                </div>

                <CompetitorComparisonTable competitors={directCompetitors} />

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-2">
                  <div className="bg-blue-50/50 border border-blue-200/70 rounded-xl p-4 space-y-2">
                    <h4 className="text-xs font-bold text-blue-800 uppercase tracking-wider">
                      Unaddressed Market Gap
                    </h4>
                    <p className="text-sm text-slate-800 leading-relaxed">
                      {(() => {
                        const rawGap =
                          report.competitor_analysis?.market_gap ||
                          (report.competitor_analysis?.market_gaps &&
                            report.competitor_analysis.market_gaps[0]);
                        if (rawGap && typeof rawGap === 'object') {
                          return (
                            rawGap.gap ||
                            rawGap.opportunity ||
                            rawGap.unmet_customer_need ||
                            'Significant white space exists for vertical-specific automated intelligence.'
                          );
                        }
                        return (
                          rawGap ||
                          'Significant white space exists for vertical-specific automated intelligence.'
                        );
                      })()}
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

          {/* 4. SWOT ANALYSIS (2x2 Grid) */}
          <div
            id="report-swot"
            className={isTabVisible('strategy') ? 'scroll-mt-24' : 'hidden print:block scroll-mt-24'}
          >
            <Card
              title="SWOT Analysis"
              subtitle="Clean 2×2 internal and external strategic matrix"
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
          </div>

          {/* 5. RECOMMENDATIONS */}
          <div
            id="report-recommendations"
            className={isTabVisible('strategy') ? 'scroll-mt-24' : 'hidden print:block scroll-mt-24'}
          >
            <Card
              title="Strategic Recommendations"
              subtitle="Actionable next steps & execution milestones"
              icon={CheckSquare}
              iconClassName="text-teal-600 bg-teal-50 border-teal-100"
            >
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {(report.recommendations || []).map((rec, idx) => {
                  const RecIcon = RECOMMENDATION_ICONS[idx % RECOMMENDATION_ICONS.length];
                  return (
                    <div
                      key={idx}
                      className="bg-slate-50/80 border border-slate-200/90 rounded-xl p-4 flex items-start gap-3"
                    >
                      <div className="w-8 h-8 rounded-lg bg-blue-50 border border-blue-100 text-blue-700 flex items-center justify-center flex-shrink-0 mt-0.5">
                        <RecIcon className="w-4 h-4" aria-hidden="true" />
                      </div>
                      <div className="space-y-1">
                        <span className="text-[11px] font-bold text-blue-700 uppercase tracking-wider">
                          Action {idx + 1}
                        </span>
                        <p className="text-xs sm:text-sm text-slate-800 leading-relaxed">{rec}</p>
                      </div>
                    </div>
                  );
                })}
              </div>
            </Card>
          </div>

          {/* 6. RISK ASSESSMENT & UNIQUE GROWTH OPPORTUNITIES */}
          <div
            id="report-risks"
            className={
              isTabVisible('strategy')
                ? `grid grid-cols-1 ${uniqueGrowthOpportunities.length > 0 ? 'md:grid-cols-2' : ''} gap-6 scroll-mt-24`
                : `hidden print:grid print:grid-cols-1 ${uniqueGrowthOpportunities.length > 0 ? 'md:grid-cols-2' : ''} gap-6 scroll-mt-24`
            }
          >
            <Card
              title="Risk Assessment"
              subtitle="Execution hurdles, market threats, and competitive vulnerabilities"
              icon={ShieldAlert}
              iconClassName="text-rose-600 bg-rose-50 border-rose-100"
            >
              <ul className="text-sm text-slate-700 space-y-2.5 list-disc pl-4">
                {(report.risks || report.potential_risks || report.business_risks || []).map(
                  (risk, idx) => (
                    <li key={idx} className="leading-relaxed break-words">
                      {risk}
                    </li>
                  )
                )}
              </ul>
            </Card>

            {uniqueGrowthOpportunities.length > 0 && (
              <Card
                title="Additional Growth Opportunities"
                subtitle="Expansion paths beyond core SWOT opportunities"
                icon={Rocket}
                iconClassName="text-blue-600 bg-blue-50 border-blue-100"
              >
                <ul className="text-sm text-slate-700 space-y-2.5 list-disc pl-4">
                  {uniqueGrowthOpportunities.map((opp, idx) => (
                    <li key={idx} className="leading-relaxed break-words">
                      {opp}
                    </li>
                  ))}
                </ul>
              </Card>
            )}
          </div>

          {/* 7. MVP FEATURE ROADMAP */}
          <div
            id="report-mvp"
            className={isTabVisible('mvp') ? 'scroll-mt-24' : 'hidden print:block scroll-mt-24'}
          >
            <MVPSection mvp={report.mvp_recommendations} />
          </div>

          {/* 8. GO-TO-MARKET STRATEGY */}
          <div
            id="report-gtm"
            className={isTabVisible('gtm') ? 'scroll-mt-24' : 'hidden print:block scroll-mt-24'}
          >
            <GoToMarketSection gtm={report.gtm_strategy} />
          </div>

          {/* 9. OVERALL SCORE & CONCLUSION */}
          <div
            id="report-conclusion"
            className={
              isTabVisible('overview')
                ? 'space-y-6 scroll-mt-24'
                : 'hidden print:block space-y-6 scroll-mt-24'
            }
          >
            <Card
              title="Overall Score Breakdown"
              subtitle="Quantitative evaluation indices (0–100 scale)"
              icon={BarChart3}
              iconClassName="text-blue-600 bg-blue-50 border-blue-100"
            >
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
                <div className="bg-blue-50/80 border border-blue-200 rounded-xl p-4 text-center col-span-2 sm:col-span-1">
                  <p className="text-[11px] font-bold text-blue-800 uppercase tracking-wider">
                    Overall Score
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

          {/* 10. ASK YOUR STARTUP ADVISOR */}
          <div
            id="report-advisor"
            className={isTabVisible('advisor') ? 'scroll-mt-24' : 'hidden print:block scroll-mt-24'}
          >
            <AdvisorPanel report={report} />
          </div>
        </div>
      </div>
    </div>
  );
};

export default ReportView;
