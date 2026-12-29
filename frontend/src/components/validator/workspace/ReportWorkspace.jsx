import React, { useEffect, useMemo, useRef, useState } from 'react';
import {
  AlertTriangle,
  ArrowLeft,
  Check,
  ChevronDown,
  Copy,
  Download,
  FileCode2,
  FileDown,
  LayoutGrid,
  MessageSquare,
  Presentation,
  Printer,
} from 'lucide-react';
import Button from '@/components/common/Button';
import ReportFeedbackBar from '@/components/validator/ReportFeedbackBar';
import AdvisorDrawer from '@/components/validator/workspace/AdvisorDrawer';
import EvidenceSourceView from '@/components/validator/workspace/EvidenceSourceView';
import ExecutiveBrief from '@/components/validator/workspace/ExecutiveBrief';
import ExecutionPlanView from '@/components/validator/workspace/ExecutionPlanView';
import InvestorSnapshotView from '@/components/validator/workspace/InvestorSnapshotView';
import MarketCompetitionView from '@/components/validator/workspace/MarketCompetitionView';
import StrategyRiskView from '@/components/validator/workspace/StrategyRiskView';
import { useApp } from '@/context/AppContext';
import {
  copyReportToClipboard,
  downloadJsonFile,
  downloadMarkdownFile,
  printOrSaveAsPdf,
} from '@/utils/exportReport';

export const WORKSPACE_VIEWS = [
  { id: 'brief', label: '1. Executive Brief' },
  { id: 'market', label: '2. Market & Competition' },
  { id: 'strategy', label: '3. Strategy & Risks' },
  { id: 'execution', label: '4. Execution Plan' },
  { id: 'evidence', label: '5. Evidence & Sources' },
  { id: 'all', label: 'All Sections' },
];

/**
 * Investor-Grade Evaluation Workspace featuring Full Intelligence (5 unified tabs),
 * condensed Investor Snapshot mode toggle, Export Dropdown, and Advisor Co-pilot Drawer.
 */
export const ReportWorkspace = ({ report, onReset }) => {
  const { advisorDrawerOpen, setAdvisorDrawerOpen } = useApp();
  const [reportMode, setReportMode] = useState('full'); // 'full' | 'snapshot'
  const [activeView, setActiveView] = useState('brief');
  const [exportMenuOpen, setExportMenuOpen] = useState(false);
  const [exportingType, setExportingType] = useState('');
  const [exportStatus, setExportStatus] = useState(null);
  const tabRefs = useRef([]);
  const exportMenuRef = useRef(null);

  useEffect(() => {
    const handleOutside = (e) => {
      if (exportMenuRef.current && !exportMenuRef.current.contains(e.target)) {
        setExportMenuOpen(false);
      }
    };
    document.addEventListener('mousedown', handleOutside);
    return () => document.removeEventListener('mousedown', handleOutside);
  }, []);

  const handleTabKeyDown = (event, index) => {
    const count = WORKSPACE_VIEWS.length;
    let nextIndex = null;
    if (event.key === 'ArrowRight') nextIndex = (index + 1) % count;
    else if (event.key === 'ArrowLeft') nextIndex = (index - 1 + count) % count;
    else if (event.key === 'Home') nextIndex = 0;
    else if (event.key === 'End') nextIndex = count - 1;

    if (nextIndex !== null) {
      event.preventDefault();
      const nextTab = WORKSPACE_VIEWS[nextIndex];
      setActiveView(nextTab.id);
      tabRefs.current[nextIndex]?.focus();
    }
  };

  const isVisible = (viewId) => activeView === 'all' || activeView === viewId;

  const showTimedStatus = (statusObj) => {
    setExportStatus(statusObj);
    if (statusObj?.type === 'success') {
      setTimeout(() => {
        setExportStatus((curr) => (curr === statusObj ? null : curr));
      }, 3500);
    }
  };

  const runExport = async (type) => {
    if (exportingType) return;
    setExportMenuOpen(false);
    setExportingType(type);
    try {
      if (type === 'copy') {
        await copyReportToClipboard(report);
        showTimedStatus({ type: 'success', text: 'Report copied to clipboard in Markdown format.' });
      } else if (type === 'markdown') {
        const { filename } = downloadMarkdownFile(report);
        showTimedStatus({ type: 'success', text: `Markdown export completed (${filename}).` });
      } else if (type === 'json') {
        const { filename } = downloadJsonFile(report);
        showTimedStatus({ type: 'success', text: `JSON export completed (${filename}).` });
      } else if (type === 'pdf') {
        printOrSaveAsPdf(report);
        showTimedStatus({
          type: 'success',
          text: 'Print / Save as PDF view opened. Choose "Save as PDF" to download.',
        });
      }
    } catch {
      showTimedStatus({
        type: 'error',
        text: `Unable to complete ${type.toUpperCase()} export. Retry.`,
        action: type,
      });
    } finally {
      setExportingType('');
    }
  };

  const overallScore = report.overall_validation_score || report.scores?.overall || 82.0;
  const verdictLabel =
    report.strategic_decision?.executive_decision?.verdict ||
    (overallScore >= 80 ? 'Proceed' : 'Proceed with Caution');
  const confidenceLabel =
    report.strategic_decision?.executive_decision?.verdict_confidence ||
    report.market_analysis?.evidence_confidence ||
    'Moderate';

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
      {/* Consulting Cover Header (Print / Save as PDF only) */}
      <div className="hidden print:block border-b-2 border-slate-900 pb-5 mb-6 space-y-2" aria-hidden="true">
        <p className="text-[11px] font-bold uppercase tracking-widest text-primary">
          AI Startup Idea Validator &bull; Executive Evaluation Brief
        </p>
        <p className="text-3xl font-bold text-slate-900">{report.title || 'Startup Validation Report'}</p>
        <div className="flex flex-wrap gap-x-5 gap-y-1.5 text-xs text-slate-700 pt-1">
          <span><strong>Date:</strong> {printDate}</span>
          <span><strong>Sector:</strong> {report.industry || 'Technology & Services'}</span>
          <span><strong>Model:</strong> {report.business_model || 'SaaS'}</span>
          <span><strong>Verdict:</strong> {verdictLabel}</span>
          <span><strong>Confidence:</strong> {confidenceLabel}</span>
          <span><strong>Score:</strong> {overallScore}/100</span>
          <span><strong>ID:</strong> #{report.id}</span>
        </div>
      </div>

      {/* Top Report Header + Mode Toggle + Consolidated Actions */}
      <div className="bg-surface border border-slate-200 rounded-2xl p-5 sm:p-6 shadow-sm space-y-4 no-print">
        <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
          <div className="space-y-1.5 min-w-0">
            <div className="flex flex-wrap items-center gap-2 text-xs font-semibold uppercase tracking-wider">
              <span className="text-primary bg-primary-soft border border-blue-100 px-2.5 py-0.5 rounded-full">
                Venture Strategy Brief
              </span>
              <span className="text-muted font-mono lowercase">#{report.id}</span>
            </div>
            <h1 className="text-2xl sm:text-3xl font-bold text-slate-900 tracking-tight break-words">
              {report.title || 'Startup Validation Report'}
            </h1>
            <p className="text-xs sm:text-sm text-muted">
              {report.industry} &bull; {report.business_model}
              {activeView !== 'brief' && (
                <span>
                  {' '}
                  &bull; <strong className="text-slate-700">{verdictLabel}</strong> ({overallScore}/100 &bull; {confidenceLabel} Confidence)
                </span>
              )}
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            {/* Investor Summary Mode Toggle */}
            <div
              className="inline-flex rounded-lg bg-muted-soft p-0.5 border border-muted-border"
              role="group"
              aria-label="Report Reading Mode"
            >
              <button
                type="button"
                aria-pressed={reportMode === 'full'}
                onClick={() => setReportMode('full')}
                className={`inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-md text-xs font-semibold transition ${
                  reportMode === 'full'
                    ? 'bg-surface text-slate-900 shadow-sm'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                <LayoutGrid className="w-3.5 h-3.5" aria-hidden="true" />
                <span>Full Dossier</span>
              </button>
              <button
                type="button"
                aria-pressed={reportMode === 'snapshot'}
                onClick={() => setReportMode('snapshot')}
                className={`inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-md text-xs font-semibold transition ${
                  reportMode === 'snapshot'
                    ? 'bg-surface text-slate-900 shadow-sm'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                <Presentation className="w-3.5 h-3.5 text-primary" aria-hidden="true" />
                <span>Investor Snapshot</span>
              </button>
            </div>

            {/* Single Export Dropdown Menu */}
            <div className="relative" ref={exportMenuRef}>
              <Button
                variant="secondary"
                size="sm"
                disabled={Boolean(exportingType)}
                aria-haspopup="menu"
                aria-expanded={exportMenuOpen}
                onClick={() => setExportMenuOpen((prev) => !prev)}
                aria-label="Export validation report"
              >
                <Download className="w-3.5 h-3.5" aria-hidden="true" />
                <span>{exportingType ? 'Exporting...' : 'Export'}</span>
                <ChevronDown className="w-3.5 h-3.5 text-muted" aria-hidden="true" />
              </Button>

              {exportMenuOpen && (
                <div
                  role="menu"
                  aria-label="Report export formats"
                  className="absolute right-0 mt-2 w-56 rounded-xl bg-surface border border-slate-200 shadow-lg py-1.5 z-40"
                >
                  <button
                    type="button"
                    role="menuitem"
                    onClick={() => runExport('pdf')}
                    className="w-full px-3.5 py-2 text-left text-xs font-medium text-slate-700 hover:bg-slate-50 flex items-center gap-2.5"
                  >
                    <Printer className="w-3.5 h-3.5 text-muted" aria-hidden="true" />
                    <span>Save as PDF / Print</span>
                  </button>
                  <button
                    type="button"
                    role="menuitem"
                    onClick={() => runExport('markdown')}
                    className="w-full px-3.5 py-2 text-left text-xs font-medium text-slate-700 hover:bg-slate-50 flex items-center gap-2.5"
                  >
                    <FileDown className="w-3.5 h-3.5 text-muted" aria-hidden="true" />
                    <span>Download Markdown (.md)</span>
                  </button>
                  <button
                    type="button"
                    role="menuitem"
                    onClick={() => runExport('copy')}
                    className="w-full px-3.5 py-2 text-left text-xs font-medium text-slate-700 hover:bg-slate-50 flex items-center gap-2.5"
                  >
                    <Copy className="w-3.5 h-3.5 text-muted" aria-hidden="true" />
                    <span>Copy Report (Markdown)</span>
                  </button>
                  <button
                    type="button"
                    role="menuitem"
                    onClick={() => runExport('json')}
                    className="w-full px-3.5 py-2 text-left text-xs font-medium text-slate-700 hover:bg-slate-50 flex items-center gap-2.5"
                  >
                    <FileCode2 className="w-3.5 h-3.5 text-muted" aria-hidden="true" />
                    <span>Download Raw JSON (.json)</span>
                  </button>
                </div>
              )}
            </div>

            <Button
              variant="secondary"
              size="sm"
              onClick={() => setAdvisorDrawerOpen(true)}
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
                ? 'bg-danger-soft border-danger-border text-danger-ink'
                : 'bg-success-soft border-success-border text-success-ink'
            }`}
          >
            <div className="flex items-center gap-2">
              {exportStatus.type === 'error' ? (
                <AlertTriangle className="w-3.5 h-3.5 text-danger flex-shrink-0" aria-hidden="true" />
              ) : (
                <Check className="w-3.5 h-3.5 text-success flex-shrink-0" aria-hidden="true" />
              )}
              <span>{exportStatus.text}</span>
            </div>
            {exportStatus.type === 'error' && exportStatus.action && (
              <button
                type="button"
                onClick={() => runExport(exportStatus.action)}
                className="font-semibold underline hover:no-underline"
              >
                Retry
              </button>
            )}
          </div>
        )}
      </div>

      {/* Mode 1: Condensed Investor Snapshot */}
      {reportMode === 'snapshot' ? (
        <InvestorSnapshotView
          report={report}
          onSwitchToFull={() => {
            setReportMode('full');
            setActiveView('brief');
          }}
        />
      ) : (
        <>
          {/* Sparse Evidence / Fallback Notice */}
          {(report.market_analysis?.evidence_confidence === 'Limited' ||
            !report.mvp_recommendations ||
            !report.gtm_strategy) && (
            <div
              role="note"
              className="rounded-xl border border-warning-border bg-warning-soft/70 px-4 py-3 text-xs sm:text-sm text-warning-ink flex items-start gap-2.5 no-print"
            >
              <AlertTriangle className="w-4 h-4 text-warning flex-shrink-0 mt-0.5" aria-hidden="true" />
              <p className="leading-relaxed">
                {report.market_analysis?.evidence_confidence === 'Limited'
                  ? 'Live web search returned limited distinct sources for this niche; market sizing and pricing figures are directional and should be validated directly with target buyers.'
                  : 'Some optional downstream strategy blocks could not be completed during this run; core Market, Competitor, and SWOT findings remain grounded above.'}
              </p>
            </div>
          )}

          {/* SINGLE Unified Navigation System */}
          <nav
            aria-label="Report Sections"
            className="sticky top-16 z-30 bg-surface/95 backdrop-blur-md border border-slate-200 rounded-2xl p-2.5 sm:px-4 sm:py-3 shadow-sm flex flex-col lg:flex-row lg:items-center lg:justify-between gap-2 no-print"
          >
            <div
              className="flex items-center gap-1.5 overflow-x-auto pb-0.5 lg:pb-0"
              role="tablist"
              aria-label="Report Sections"
            >
              {WORKSPACE_VIEWS.map((tab, index) => {
                const isSelected = activeView === tab.id;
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
                    onClick={() => setActiveView(tab.id)}
                    onKeyDown={(e) => handleTabKeyDown(e, index)}
                    className={`px-3 py-1.5 rounded-lg text-xs font-semibold whitespace-nowrap focus:outline-none focus-visible:ring-2 focus-visible:ring-primary flex-shrink-0 ${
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
          </nav>

          {/* Active Workspace View Content (Logical Consulting Storyline) */}
          <div
            id="report-tabpanel-content"
            role="tabpanel"
            aria-labelledby={`tab-${activeView}`}
            className="space-y-6"
          >
            <div id="view-brief" className={isVisible('brief') ? 'block animate-panel-in' : 'hidden print:block'}>
              <ExecutiveBrief report={report} />
            </div>

            <div id="view-market" className={isVisible('market') ? 'block animate-panel-in' : 'hidden print:block'}>
              <MarketCompetitionView report={report} />
            </div>

            <div id="view-strategy" className={isVisible('strategy') ? 'block animate-panel-in' : 'hidden print:block'}>
              <StrategyRiskView report={report} />
            </div>

            <div id="view-execution" className={isVisible('execution') ? 'block animate-panel-in' : 'hidden print:block'}>
              <ExecutionPlanView report={report} />
            </div>

            <div id="view-evidence" className={isVisible('evidence') ? 'block animate-panel-in' : 'hidden print:block'}>
              <EvidenceSourceView report={report} />
            </div>
          </div>
        </>
      )}

      {/* Report Feedback Bar */}
      <ReportFeedbackBar reportId={report.id} reportTitle={report.title} />

      {/* Slide-over Advisor Co-pilot Drawer */}
      <AdvisorDrawer
        open={advisorDrawerOpen}
        onClose={() => setAdvisorDrawerOpen(false)}
        report={report}
      />
    </div>
  );
};

export default ReportWorkspace;
