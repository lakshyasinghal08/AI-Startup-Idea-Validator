import React, { useCallback, useEffect, useRef, useState } from 'react';
import { useLocation } from 'react-router-dom';
import { AlertCircle, RotateCcw, X } from 'lucide-react';
import ideaApi from '@/api/ideaApi';
import Button from '@/components/common/Button';
import { PageHeader } from '@/components/common/WorkspacePatterns';
import IdeaInputCard from '@/components/validator/IdeaInputCard';
import ValidationLoadingState from '@/components/validator/ValidationLoadingState';
import ReportView from '@/components/validator/ReportView';
import WritingTipsCard from '@/components/validator/WritingTipsCard';
import { useApp } from '@/context/AppContext';

export const ValidatorPage = () => {
  const location = useLocation();
  const initialState = location.state || {};
  const { activeReport, setActiveReport, addRecentReport, setAdvisorDrawerOpen } = useApp();
  const [ideaText, setIdeaText] = useState(initialState.initialIdea || '');
  const [loading, setLoading] = useState(false);
  const [errorInfo, setErrorInfo] = useState(null);
  const autoSubmittedRef = useRef(false);
  const inFlightRef = useRef(false);

  const runValidation = useCallback(
    async (textToValidate) => {
      const cleaned = (textToValidate || '').trim();
      if (!cleaned || inFlightRef.current) return;

      inFlightRef.current = true;
      setLoading(true);
      setErrorInfo(null);
      setActiveReport(null);
      setAdvisorDrawerOpen(false);

      try {
        const response = await ideaApi.validateIdea({ idea: cleaned });
        if (response && response.data) {
          addRecentReport(response.data);
          window.scrollTo({ top: 0, behavior: 'smooth' });
        } else {
          throw new Error('Received invalid data structure from backend.');
        }
      } catch (err) {
        console.error('Validation Error:', err);
        const category = err?.category || 'server';
        const titleMap = {
          timeout: 'Analysis Request Timed Out',
          network: 'Connection to Backend Unavailable',
          rate_limit: 'AI Rate Limit Reached',
          validation: 'Please Refine Your Input',
          server: 'Validation Request Could Not Complete',
        };
        setErrorInfo({
          title: titleMap[category] || titleMap.server,
          message:
            err?.message || 'Validation request failed. Please check your input or backend connection.',
          category,
        });
      } finally {
        inFlightRef.current = false;
        setLoading(false);
      }
    },
    [addRecentReport, setActiveReport, setAdvisorDrawerOpen]
  );

  useEffect(() => {
    if (initialState.autoSubmit && initialState.initialIdea && !autoSubmittedRef.current) {
      autoSubmittedRef.current = true;
      runValidation(initialState.initialIdea);
    }
  }, [initialState.autoSubmit, initialState.initialIdea, runValidation]);

  const handleSubmit = (e) => {
    e.preventDefault();
    runValidation(ideaText);
  };

  const handleReset = () => {
    setActiveReport(null);
    setAdvisorDrawerOpen(false);
    setErrorInfo(null);
  };

  const report = activeReport;

  return (
    <div className={report ? 'max-w-7xl mx-auto py-1 space-y-6' : 'max-w-4xl mx-auto py-2 space-y-8'}>
      {/* Clean Workspace Input Header */}
      {!report && !loading && (
        <PageHeader
          badge="Strategy Workspace"
          title="Startup Idea Validator"
          description="Submit your concept to generate an evidence-grounded executive brief covering market sizing, real competitors, risks, MVP scope, and Go-To-Market plan."
        />
      )}

      {/* Recoverable Error Banner */}
      {errorInfo && (
        <div
          role="alert"
          className="p-4 sm:p-5 bg-danger-soft border border-danger-border text-danger-ink rounded-xl text-sm flex flex-col sm:flex-row sm:items-center justify-between gap-4 shadow-sm"
        >
          <div className="flex items-start gap-3">
            <AlertCircle className="w-5 h-5 flex-shrink-0 mt-0.5 text-danger" aria-hidden="true" />
            <div className="space-y-1">
              <p className="font-semibold">{errorInfo.title}</p>
              <p className="text-xs sm:text-sm leading-relaxed">{errorInfo.message}</p>
            </div>
          </div>
          <div className="flex items-center gap-2 flex-shrink-0">
            <Button
              variant="secondary"
              size="sm"
              onClick={() => runValidation(ideaText)}
              disabled={!ideaText.trim() || loading}
            >
              <RotateCcw className="w-3.5 h-3.5" aria-hidden="true" />
              <span>Retry</span>
            </Button>
            <Button
              variant="ghost"
              size="sm"
              onClick={() => setErrorInfo(null)}
              aria-label="Dismiss error message"
            >
              <X className="w-3.5 h-3.5" aria-hidden="true" />
            </Button>
          </div>
        </div>
      )}

      {/* Pipeline Loading Experience */}
      {loading && <ValidationLoadingState requestPhase="running" />}

      {/* Empty State: Idea Input + Writing Tips */}
      {!loading && !report && (
        <div className="space-y-8">
          <IdeaInputCard
            ideaText={ideaText}
            onChangeIdea={setIdeaText}
            onSubmit={handleSubmit}
            loading={loading}
          />
          <WritingTipsCard />
        </div>
      )}

      {/* Full Modular Dashboard Workspace */}
      {!loading && report && <ReportView report={report} onReset={handleReset} />}
    </div>
  );
};

export default ValidatorPage;
