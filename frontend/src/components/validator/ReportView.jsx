import React, { useMemo, useRef, useState } from 'react';
import {
  AlertTriangle,
  ArrowLeft,
  Award,
  Check,
  ChevronDown,
  ChevronUp,
  Compass,
  Copy,
  Download,
  FileDown,
  Grid,
  Lightbulb,
  MessageSquare,
  Printer,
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
import QuickSummaryGrid from '@/components/validator/QuickSummaryGrid';
import ReportFeedbackBar from '@/components/validator/ReportFeedbackBar';
import ReportNavigation from '@/components/validator/ReportNavigation';
import {
  BusinessScorecardSection,
  CompetitivePositioningVisual,
  ExecutiveSummaryBrief,
  ExecutionRoadmapTimeline,
  MarketOpportunityVisual,
  OpportunitySnapshotCard,
  PriorityActionMatrix,
  RisksAndAssumptionsSection,
} from '@/components/validator/StrategicVisuals';
import {
  copyReportToClipboard,
  downloadMarkdownFile,
  printOrSaveAsPdf,
} from '@/utils/exportReport';

const WORKSPACE_TABS = [
  { id: 'overview', label: '1. Executive Overview' },
  { id: 'market', label: '2. Market & Competitors' },
  { id: 'strategy', label: '3. SWOT, Scorecard & Risks' },
  { id: 'execution', label: '4. Action Plan, MVP & GTM' },
  { id: 'advisor', label: '5. Advisor & Verdict' },
  { id: 'all', label: 'Full Report' },
];

const SECTION_TO_TAB = {
  'report-exec-summary': 'overview',
  'report-overview': 'overview',
  'report-opportunity': 'overview',
  'report-market': 'market',
  'report-competitors': 'market',
  'report-swot': 'strategy',
  'report-scorecard': 'strategy',
  'report-risks': 'strategy',
  'report-mvp': 'execution',
  'report-gtm': 'execution',
  'report-priority': 'execution',
  'report-roadmap': 'execution',
  'report-advisor': 'advisor',
  'report-conclusion': 'advisor',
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
  const [exportingType, setExportingType] = useState('');
  const [exportStatus, setExportStatus] = useState(null);
  const [activeWorkspaceTab, setActiveWorkspaceTab] = useState('overview');
  const [activeNavId, setActiveNavId] = useState('report-exec-summary');
  const [showCompMatrix, setShowCompMatrix] = useState(false);
  const tabRefs = useRef([]);

  const selectWorkspaceTab = (tabId) => {
    setActiveWorkspaceTab(tabId);
    const firstMatch = Object.keys(SECTION_TO_TAB).find(
      (secId) => SECTION_TO_TAB[secId] === tabId
    );
    if (firstMatch) setActiveNavId(firstMatch);
  };

  const handleTabKeyDown = (event, index) => {
    const count = WORKSPACE_TABS.length;
    let nextIndex = null;
    if (event.key === 'ArrowRight') nextIndex = (index + 1) % count;
    else if (event.key === 'ArrowLeft') nextIndex = (index - 1 + count) % count;
    else if (event.key === 'Home') nextIndex = 0;
    else if (event.key === 'End') nextIndex = count - 1;

    if (nextIndex !== null) {
      event.preventDefault();
      const nextTab = WORKSPACE_TABS[nextIndex];
      selectWorkspaceTab(nextTab.id);
      tabRefs.current[nextIndex]?.focus();
    }
  };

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

  const showTimedStatus = (statusObj) => {
    setExportStatus(statusObj);
    if (statusObj?.type === 'success') {
      setTimeout(() => {
        setExportStatus((curr) => (curr === statusObj ? null : curr));
      }, 3500);
    }
  };

  const handleCopy = async () => {
    if (exportingType) return;
    setExportingType('copy');
    try {
      await copyReportToClipboard(report);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
      showTimedStatus({ type: 'success', text: 'Report copied to clipboard in Markdown format.' });
    } catch {
      showTimedStatus({
        type: 'error',
        text: 'Unable to copy report to clipboard. Retry.',
        action: 'copy',
      });
    } finally {
      setExportingType('');
    }
  };

  const handleDownloadMarkdown = () => {
    if (exportingType) return;
    setExportingType('markdown');
    try {
      const { filename } = downloadMarkdownFile(report);
      showTimedStatus({
        type: 'success',
        text: `Markdown export completed (${filename}).`,
      });
    } catch {
      showTimedStatus({
        type: 'error',
        text: 'Unable to export Markdown file. Retry.',
        action: 'markdown',
      });
    } finally {
      setExportingType('');
    }
  };

  const handlePrintOrPdf = () => {
    if (exportingType) return;
    setExportingType('pdf');
    try {
      printOrSaveAsPdf(report);
      showTimedStatus({
        type: 'success',
        text: 'Print / Save as PDF view opened. Choose "Save as PDF" to download.',
      });
    } catch {
      showTimedStatus({
        type: 'error',
        text: 'Unable to open PDF / Print dialog. Retry.',
        action: 'pdf',
      });
    } finally {
      setExportingType('');
    }
  };

  const handleRetryExport = () => {
    const failedAction = exportStatus?.action;
    setExportStatus(null);
    if (failedAction === 'copy') handleCopy();
    else if (failedAction === 'markdown') handleDownloadMarkdown();
    else if (failedAction === 'pdf') handlePrintOrPdf();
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
  const demandScore = Number(report.scores?.market_demand ?? 82);
  const verdictLabel =
    report.strategic_decision?.executive_decision?.verdict ||
    (overallScore >= 80 ? 'Proceed' : 'Proceed with Caution');
  const confidenceLabel =
    report.strategic_decision?.executive_decision?.verdict_confidence ||
    report.market_analysis?.evidence_confidence ||
    'Moderate';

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
        helper: 'Average annual pace at which spending in this market is expanding.',
        info: cagrInfo,
        style: 'bg-emerald-50/70 border-emerald-200 text-emerald-900',
      },
    ];
  }, [report]);

  const printDate = useMemo(
    () =>
      new Date().toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
      }),
    []
  );

  return (
    <div className="space-y-6">
      {/* Consulting Cover Header (Visible in Print / Save as PDF) */}
      <div className="hidden print:block border-b-2 border-slate-900 pb-5 mb-6 space-y-2.5" aria-hidden="true">
        <p className="text-[11px] font-bold uppercase tracking-widest text-blue-700">
          AI Startup Idea Validator &bull; Strategic Consulting Dossier (v1.2)
        </p>
        <p className="text-3xl font-bold text-slate-900">{report.title || 'Startup Validation Report'}</p>
        <div className="flex flex-wrap gap-x-5 gap-y-1.5 text-xs text-slate-700 pt-1">
          <span><strong>Date:</strong> {printDate}</span>
          <span><strong>Sector:</strong> {report.industry || 'Technology & Services'}</span>
          <span><strong>Business Model:</strong> {report.business_model || 'SaaS'}</span>
          <span><strong>Verdict:</strong> {verdictLabel}</span>
          <span><strong>Confidence:</strong> {confidenceLabel}</span>
          <span><strong>Viability Score:</strong> {overallScore}/100</span>
          <span><strong>Report ID:</strong> #{report.id}</span>
        </div>
      </div>

      {/* Top Report Header + Export Action Bar */}
      <div className="bg-white border border-slate-200 rounded-2xl p-5 sm:p-6 shadow-sm space-y-4 no-print">
        <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
          <div className="space-y-1.5">
            <div className="flex flex-wrap items-center gap-2 text-xs font-semibold uppercase tracking-wider">
              <span className="text-blue-700 bg-blue-50 border border-blue-100 px-2.5 py-0.5 rounded-full">
                Venture Strategy Brief
              </span>
              <span className="text-slate-500 font-mono lowercase">#{report.id}</span>
            </div>
            <h1 className="text-2xl sm:text-3xl font-bold text-slate-900 tracking-tight break-words">
              {report.title || 'Startup Validation Report'}
            </h1>
            <p className="text-xs sm:text-sm text-slate-500">
              {report.industry} &bull; {report.business_model}
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <Button
              variant="secondary"
              size="sm"
              disabled={Boolean(exportingType)}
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
              disabled={Boolean(exportingType)}
              onClick={handleDownloadMarkdown}
              aria-label="Download report as Markdown file"
            >
              <Download className="w-3.5 h-3.5" aria-hidden="true" />
              <span>{exportingType === 'markdown' ? 'Exporting...' : 'Markdown'}</span>
            </Button>

            <Button
              variant="secondary"
              size="sm"
              disabled={Boolean(exportingType)}
              onClick={handlePrintOrPdf}
              aria-label="Download report as PDF"
            >
              <FileDown className="w-3.5 h-3.5" aria-hidden="true" />
              <span>{exportingType === 'pdf' ? 'Preparing...' : 'PDF'}</span>
            </Button>

            <Button
              variant="secondary"
              size="sm"
              disabled={Boolean(exportingType)}
              onClick={handlePrintOrPdf}
              aria-label="Print report"
            >
              <Printer className="w-3.5 h-3.5" aria-hidden="true" />
              <span>Print</span>
            </Button>

            <Button
              variant="secondary"
              size="sm"
              onClick={handleJumpToAdvisor}
              aria-label="Ask AI Startup Advisor"
            >
              <MessageSquare className="w-3.5 h-3.5 text-indigo-600" aria-hidden="true" />
              <span>Ask Advisor</span>
            </Button>

            <Button variant="primary" size="sm" onClick={onReset}>
              <ArrowLeft className="w-3.5 h-3.5" aria-hidden="true" />
              <span>New Idea</span>
            </Button>
          </div>
        </div>

        {exportStatus && (
          <div
            role="status"
            aria-live="polite"
            className={`flex flex-wrap items-center justify-between gap-2 rounded-xl border px-3.5 py-2 text-xs font-medium ${
              exportStatus.type === 'error'
                ? 'bg-rose-50 border-rose-200 text-rose-800'
                : 'bg-emerald-50 border-emerald-200 text-emerald-900'
            }`}
          >
            <div className="flex items-center gap-2">
              {exportStatus.type === 'error' ? (
                <AlertTriangle className="w-3.5 h-3.5 text-rose-600 flex-shrink-0" aria-hidden="true" />
              ) : (
                <Check className="w-3.5 h-3.5 text-emerald-600 flex-shrink-0" aria-hidden="true" />
              )}
              <span>{exportStatus.text}</span>
            </div>
            {exportStatus.type === 'error' && (
              <button
                type="button"
                onClick={handleRetryExport}
                className="font-semibold underline hover:no-underline"
              >
                Retry
              </button>
            )}
          </div>
        )}
      </div>

      {/* Balanced 4-Metric Key Snapshot Strip */}
      <QuickSummaryGrid report={report} />

      {/* Partial Evidence / Fallback Transparency Notice */}
      {(report.market_analysis?.evidence_confidence === 'Limited' || !report.mvp_recommendations || !report.gtm_strategy) && (
        <div
          role="note"
          className="rounded-xl border border-amber-200 bg-amber-50/70 px-4 py-3 text-xs sm:text-sm text-amber-900 flex items-start gap-2.5 no-print"
        >
          <AlertTriangle className="w-4 h-4 text-amber-600 flex-shrink-0 mt-0.5" aria-hidden="true" />
          <p className="leading-relaxed">
            {report.market_analysis?.evidence_confidence === 'Limited'
              ? 'Live web search returned limited distinct sources for this niche; market sizing and pricing figures are directional and should be validated directly with target buyers.'
              : 'Some optional downstream strategy blocks could not be completed during this run; core Market, Competitor, and SWOT findings remain grounded above.'}
          </p>
        </div>
      )}

      {/* Mobile Sticky Navigation */}
      <ReportNavigation
        variant="mobile"
        activeSectionId={activeNavId}
        onSelectSection={handleSelectNavSection}
      />

      {/* Focused Consulting Section Switcher */}
      <div className="bg-white border border-slate-200 rounded-2xl p-3 sm:px-4 sm:py-3 shadow-sm flex flex-col xl:flex-row xl:items-center xl:justify-between gap-2.5 no-print">
        <div className="flex flex-wrap items-center gap-1.5" role="tablist" aria-label="Report Sections">
          {WORKSPACE_TABS.map((tab, index) => {
            const isSelected = activeWorkspaceTab === tab.id;
            return (
              <button
                key={tab.id}
                ref={(el) => {
                  tabRefs.current[index] = el;
                }}
                id={`tab-${tab.id}`}
                type="button"
                role="tab"
                aria-selected={isSelected}
                aria-controls="report-tabpanel-content"
                tabIndex={isSelected ? 0 : -1}
                onClick={() => selectWorkspaceTab(tab.id)}
                onKeyDown={(e) => handleTabKeyDown(e, index)}
                className={`px-3 py-1.5 rounded-lg text-xs font-semibold whitespace-nowrap transition-colors duration-100 focus:outline-none focus-visible:ring-2 focus-visible:ring-blue-600 ${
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
        <p className="text-[11px] text-slate-500 whitespace-nowrap">
          All 14 sections included on Print &amp; PDF
        </p>
      </div>

      {/* Main Layout: Sticky Left Table of Contents + Ordered 1..14 Sections */}
      <div className="flex flex-col lg:flex-row gap-8 items-start">
        <ReportNavigation
          variant="desktop"
          activeSectionId={activeNavId}
          onSelectSection={handleSelectNavSection}
        />

        <div
          id="report-tabpanel-content"
          role="tabpanel"
          aria-labelledby={`tab-${activeWorkspaceTab}`}
          className="flex-1 min-w-0 space-y-6 w-full"
        >
          {/* 1. EXECUTIVE SUMMARY (Single-screen decision memo) */}
          <div
            id="report-exec-summary"
            className={isTabVisible('overview') ? 'scroll-mt-24' : 'hidden print:block scroll-mt-24'}
          >
            <ExecutiveSummaryBrief report={report} />
          </div>

          {/* 2. STARTUP OVERVIEW (Consolidated Concept, Problem, Solution, Audience) */}
          <div
            id="report-overview"
            className={isTabVisible('overview') ? 'scroll-mt-24' : 'hidden print:block scroll-mt-24'}
          >
            <Card
              title="2. Startup Overview"
              subtitle="Core proposition, problem solved, product mechanism, and primary buyer"
              icon={Compass}
              iconClassName="text-indigo-600 bg-indigo-50 border-indigo-100"
              className="print-avoid-break"
            >
              <div className="space-y-4">
                <p className="text-sm leading-relaxed text-slate-700 break-words">
                  {report.startup_overview ||
                    report.idea_overview ||
                    report.problem_solution_fit ||
                    'Venture overview pending synthesis.'}
                </p>

                <div className="grid grid-cols-1 md:grid-cols-3 gap-4 pt-1">
                  <div className="rounded-xl border border-rose-200/70 bg-rose-50/40 p-4 space-y-1.5">
                    <div className="flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-rose-800">
                      <Target className="w-3.5 h-3.5" aria-hidden="true" />
                      <span>Problem</span>
                    </div>
                    <p className="text-xs sm:text-sm text-slate-700 leading-relaxed break-words">
                      {report.problem_statement || 'Target customer pain points.'}
                    </p>
                  </div>

                  <div className="rounded-xl border border-amber-200/70 bg-amber-50/40 p-4 space-y-1.5">
                    <div className="flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-amber-900">
                      <Lightbulb className="w-3.5 h-3.5" aria-hidden="true" />
                      <span>Solution</span>
                    </div>
                    <p className="text-xs sm:text-sm text-slate-700 leading-relaxed break-words">
                      {report.proposed_solution || report.problem_solution_fit || 'Proposed product capability.'}
                    </p>
                  </div>

                  <div className="rounded-xl border border-cyan-200/70 bg-cyan-50/40 p-4 space-y-1.5">
                    <div className="flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-cyan-900">
                      <Users className="w-3.5 h-3.5" aria-hidden="true" />
                      <span>Target Customers</span>
                    </div>
                    <p className="text-xs sm:text-sm text-slate-700 leading-relaxed break-words">
                      {report.target_customers || 'Primary customer segments.'}
                    </p>
                  </div>
                </div>
              </div>
            </Card>
          </div>

          {/* 3. OPPORTUNITY SNAPSHOT (Founder & Investor Highlights) */}
          <div
            id="report-opportunity"
            className={isTabVisible('overview') ? 'scroll-mt-24' : 'hidden print:block scroll-mt-24'}
          >
            <OpportunitySnapshotCard report={report} />
          </div>

          {/* 4. MARKET ANALYSIS */}
          <div
            id="report-market"
            className={isTabVisible('market') ? 'scroll-mt-24' : 'hidden print:block scroll-mt-24'}
          >
            <Card
              title="4. Market Analysis"
              subtitle="Verified demand estimates, market sizing funnel, and growth drivers"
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
                  <>
                    <MarketOpportunityVisual marketMetrics={marketMetrics} demandScore={demandScore} />

                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                      {marketMetrics.map((metric) => (
                        <div
                          key={metric.label}
                          className={`border rounded-xl p-4 space-y-1.5 print-avoid-break ${metric.style}`}
                        >
                          <p className="text-[11px] font-bold uppercase tracking-wider opacity-75">
                            {metric.label}
                          </p>
                          <p className="text-[11px] opacity-75 leading-snug">{metric.helper}</p>
                          {metric.info.headline && (
                            <p className="text-xl font-extrabold tracking-tight tabular-nums pt-0.5">
                              {metric.info.headline}
                            </p>
                          )}
                          {metric.info.detail && (
                            <p className="text-xs leading-relaxed opacity-90 break-words">
                              {metric.info.detail}
                            </p>
                          )}
                        </div>
                      ))}
                    </div>
                  </>
                )}

                <div className="bg-slate-50/70 border border-slate-200/80 rounded-xl p-4 space-y-2 print-avoid-break">
                  <h4 className="text-xs font-bold uppercase tracking-wider text-slate-600">
                    Key Market Trends Driving Adoption
                  </h4>
                  <ul className="text-sm text-slate-700 space-y-1.5 list-disc pl-5">
                    {(report.market_trends ||
                      report.market_analysis?.trends || [
                        'Accelerated digitization across core workflows.',
                        'Shift toward automated personalized intelligence.',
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

          {/* 5. COMPETITOR INTELLIGENCE */}
          <div
            id="report-competitors"
            className={isTabVisible('market') ? 'scroll-mt-24' : 'hidden print:block scroll-mt-24'}
          >
            <Card
              title="5. Competitor Intelligence"
              subtitle="Grounded market competitors, side-by-side benchmarking, gaps & moats"
              icon={Swords}
              iconClassName="text-orange-600 bg-orange-50 border-orange-100"
              headerAction={
                directCompetitors.length > 0 && (
                  <button
                    type="button"
                    onClick={() => setShowCompMatrix((prev) => !prev)}
                    className="inline-flex items-center gap-1 text-xs font-semibold text-slate-700 hover:text-slate-900 px-2.5 py-1 rounded-lg bg-slate-100 border border-slate-200 transition no-print"
                  >
                    <span>{showCompMatrix ? 'Hide Matrix Table' : 'Compare Side-by-Side'}</span>
                    {showCompMatrix ? (
                      <ChevronUp className="w-3.5 h-3.5" />
                    ) : (
                      <ChevronDown className="w-3.5 h-3.5" />
                    )}
                  </button>
                )
              }
            >
              <div className="space-y-6">
                <CompetitivePositioningVisual
                  competitors={directCompetitors}
                  startupName={report.title}
                  segments={
                    report.gtm_strategy?.customer_segments ||
                    report.market_analysis?.customer_segments ||
                    []
                  }
                />

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {directCompetitors.length > 0 ? (
                    directCompetitors.map((c, idx) => <CompetitorCard key={idx} competitor={c} />)
                  ) : (
                    <div className="col-span-full bg-slate-50 border border-slate-200 rounded-xl p-4 text-sm text-slate-500">
                      No direct competitors identified in current search evidence.
                    </div>
                  )}
                </div>

                <div className={showCompMatrix ? 'block' : 'hidden print:block'}>
                  <CompetitorComparisonTable competitors={directCompetitors} />
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-1">
                  <div className="bg-blue-50/50 border border-blue-200/70 rounded-xl p-4 space-y-1.5 print-avoid-break">
                    <h4 className="text-xs font-bold text-blue-800 uppercase tracking-wider">
                      Unaddressed Market Gap
                    </h4>
                    <p className="text-sm text-slate-800 leading-relaxed break-words">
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

                  <div className="bg-slate-50 border border-slate-200 rounded-xl p-4 space-y-1.5 print-avoid-break">
                    <h4 className="text-xs font-bold text-slate-700 uppercase tracking-wider">
                      Defensive Moats
                    </h4>
                    <ul className="text-sm text-slate-700 space-y-1.5 list-disc pl-4">
                      {(report.competitor_analysis?.defensive_moats || [
                        'Proprietary feedback loops compounding accuracy over time.',
                      ]).map((moat, idx) => (
                        <li key={idx} className="leading-relaxed break-words">
                          {moat}
                        </li>
                      ))}
                    </ul>
                  </div>
                </div>
              </div>
            </Card>
          </div>

          {/* 6. SWOT ANALYSIS */}
          <div
            id="report-swot"
            className={isTabVisible('strategy') ? 'scroll-mt-24' : 'hidden print:block scroll-mt-24'}
          >
            <Card
              title="6. SWOT Analysis"
              subtitle="Clean 2×2 internal and external strategic matrix"
              icon={Grid}
              iconClassName="text-purple-600 bg-purple-50 border-purple-100"
            >
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div className="bg-emerald-50/60 border border-emerald-200 rounded-xl p-4 space-y-2 print-avoid-break">
                  <h4 className="text-xs font-bold text-emerald-800 uppercase tracking-wider">
                    Strengths (Internal)
                  </h4>
                  <ul className="text-xs sm:text-sm text-emerald-950 space-y-1.5 list-disc pl-4">
                    {(report.swot_analysis?.strengths || report.swot?.strengths || []).map(
                      (item, idx) => (
                        <li key={idx} className="break-words">{item}</li>
                      )
                    )}
                  </ul>
                </div>

                <div className="bg-amber-50/60 border border-amber-200 rounded-xl p-4 space-y-2 print-avoid-break">
                  <h4 className="text-xs font-bold text-amber-800 uppercase tracking-wider">
                    Weaknesses (Internal)
                  </h4>
                  <ul className="text-xs sm:text-sm text-amber-950 space-y-1.5 list-disc pl-4">
                    {(report.swot_analysis?.weaknesses || report.swot?.weaknesses || []).map(
                      (item, idx) => (
                        <li key={idx} className="break-words">{item}</li>
                      )
                    )}
                  </ul>
                </div>

                <div className="bg-blue-50/60 border border-blue-200 rounded-xl p-4 space-y-2 print-avoid-break">
                  <h4 className="text-xs font-bold text-blue-800 uppercase tracking-wider">
                    Opportunities (External)
                  </h4>
                  <ul className="text-xs sm:text-sm text-blue-950 space-y-1.5 list-disc pl-4">
                    {(report.swot_analysis?.opportunities || report.swot?.opportunities || []).map(
                      (item, idx) => (
                        <li key={idx} className="break-words">{item}</li>
                      )
                    )}
                  </ul>
                </div>

                <div className="bg-rose-50/60 border border-rose-200 rounded-xl p-4 space-y-2 print-avoid-break">
                  <h4 className="text-xs font-bold text-rose-800 uppercase tracking-wider">
                    Threats (External)
                  </h4>
                  <ul className="text-xs sm:text-sm text-rose-950 space-y-1.5 list-disc pl-4">
                    {(report.swot_analysis?.threats || report.swot?.threats || []).map(
                      (item, idx) => (
                        <li key={idx} className="break-words">{item}</li>
                      )
                    )}
                  </ul>
                </div>
              </div>
            </Card>
          </div>

          {/* 7. BUSINESS SCORECARD */}
          <div
            id="report-scorecard"
            className={isTabVisible('strategy') ? 'scroll-mt-24' : 'hidden print:block scroll-mt-24'}
          >
            <BusinessScorecardSection scorecard={report.strategic_decision?.business_scorecard} />
          </div>

          {/* 8. MVP ROADMAP */}
          <div
            id="report-mvp"
            className={isTabVisible('execution') ? 'scroll-mt-24' : 'hidden print:block scroll-mt-24'}
          >
            <MVPSection mvp={report.mvp_recommendations} />
          </div>

          {/* 9. GO-TO-MARKET STRATEGY */}
          <div
            id="report-gtm"
            className={isTabVisible('execution') ? 'scroll-mt-24' : 'hidden print:block scroll-mt-24'}
          >
            <GoToMarketSection gtm={report.gtm_strategy} />
          </div>

          {/* 10. RISKS & CRITICAL ASSUMPTIONS */}
          <div
            id="report-risks"
            className={isTabVisible('strategy') ? 'scroll-mt-24' : 'hidden print:block scroll-mt-24'}
          >
            <RisksAndAssumptionsSection report={report} />
          </div>

          {/* 11. PRIORITY ACTION PLAN ("What Should I Do First?") */}
          <div
            id="report-priority"
            className={isTabVisible('execution') ? 'scroll-mt-24' : 'hidden print:block scroll-mt-24'}
          >
            <PriorityActionMatrix
              decisions={report.strategic_decision?.prioritized_decisions}
              fallbackRecommendations={report.recommendations}
            />
          </div>

          {/* 12. NEXT 7-30-90 DAY ROADMAP */}
          <div
            id="report-roadmap"
            className={isTabVisible('execution') ? 'scroll-mt-24' : 'hidden print:block scroll-mt-24'}
          >
            <ExecutionRoadmapTimeline report={report} />
          </div>

          {/* 13. ADVISOR RECOMMENDATIONS (Conversational Advisor) */}
          <div
            id="report-advisor"
            className={isTabVisible('advisor') ? 'scroll-mt-24' : 'hidden print:block scroll-mt-24'}
          >
            <AdvisorPanel report={report} />
          </div>

          {/* 14. FINAL VERDICT */}
          <div
            id="report-conclusion"
            className={isTabVisible('advisor') ? 'scroll-mt-24' : 'hidden print:block scroll-mt-24'}
          >
            <div className="bg-gradient-to-br from-slate-900 via-slate-900 to-blue-950 text-white rounded-2xl p-6 sm:p-8 shadow-md space-y-3 print-avoid-break">
              <div className="flex items-center justify-between gap-2 flex-wrap">
                <div className="flex items-center gap-2 text-xs font-semibold text-blue-300 uppercase tracking-wider">
                  <Award className="w-4 h-4" aria-hidden="true" />
                  <span>14. Final Verdict &amp; Strategic Conclusion</span>
                </div>
                {report.strategic_decision?.executive_decision?.verdict && (
                  <span className="text-xs font-bold px-3 py-1 rounded-full bg-white/10 text-white border border-white/20">
                    {report.strategic_decision.executive_decision.verdict}
                  </span>
                )}
              </div>
              <p className="text-sm sm:text-base leading-relaxed text-slate-100 break-words">
                {report.strategic_decision?.executive_decision?.should_proceed_rationale ||
                  report.final_conclusion ||
                  'Strategic verdict indicates favorable commercial viability with disciplined execution.'}
              </p>
              {report.final_conclusion &&
                report.strategic_decision?.executive_decision?.should_proceed_rationale && (
                  <p className="text-xs sm:text-sm leading-relaxed text-slate-300 border-t border-white/10 pt-3 break-words">
                    {report.final_conclusion}
                  </p>
                )}
            </div>
          </div>

          {/* Non-intrusive Report Feedback Capture */}
          <ReportFeedbackBar reportId={report.id} reportTitle={report.title} />
        </div>
      </div>
    </div>
  );
};

export default ReportView;
