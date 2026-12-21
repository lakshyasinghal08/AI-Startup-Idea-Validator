import React, { useCallback, useEffect, useRef, useState } from 'react';
import { useLocation } from 'react-router-dom';
import { AlertCircle, RotateCcw, Sparkles, X } from 'lucide-react';
import ideaApi from '@/api/ideaApi';
import Button from '@/components/common/Button';
import IdeaInputCard from '@/components/validator/IdeaInputCard';
import ValidationLoadingState from '@/components/validator/ValidationLoadingState';
import ReportView from '@/components/validator/ReportView';
import WritingTipsCard from '@/components/validator/WritingTipsCard';

export const ValidatorPage = () => {
  const location = useLocation();
  const initialState = location.state || {};
  const [ideaText, setIdeaText] = useState(initialState.initialIdea || '');
  const [loading, setLoading] = useState(false);
  const [report, setReport] = useState(null);
  const [error, setError] = useState(null);
  const autoSubmittedRef = useRef(false);

  const runValidation = useCallback(async (textToValidate) => {
    const cleaned = (textToValidate || '').trim();
    if (!cleaned) return;

    setLoading(true);
    setError(null);
    setReport(null);

    try {
      const response = await ideaApi.validateIdea({ idea: cleaned });
      if (response && response.data) {
        setReport(response.data);
        window.scrollTo({ top: 0, behavior: 'smooth' });
      } else {
        throw new Error('Received invalid data structure from backend.');
      }
    } catch (err) {
      console.error('Validation Error:', err);
      setError(err.message || 'Validation request failed. Please check the backend connection.');
    } finally {
      setLoading(false);
    }
  }, []);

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
    setReport(null);
    setError(null);
  };

  return (
    <div className={report ? 'max-w-7xl mx-auto py-2 space-y-6' : 'max-w-4xl mx-auto py-4 space-y-8'}>
      {/* Welcome / Empty State Header */}
      {!report && !loading && (
        <div className="space-y-3 text-center sm:text-left">
          <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-blue-50 border border-blue-100 text-blue-700 text-xs font-semibold">
            <Sparkles className="w-3.5 h-3.5" aria-hidden="true" />
            <span>Multi-Agent Validation Engine</span>
          </div>
          <h1 className="text-2xl sm:text-4xl font-bold text-slate-900 tracking-tight">
            Startup Idea Validator
          </h1>
          <p className="text-sm sm:text-base text-slate-600 max-w-2xl leading-relaxed">
            Submit your venture concept to trigger our 8-stage multi-agent pipeline: Idea, Tavily Search,
            Market Sizing, Competitor Benchmarking, SWOT &amp; Risk Analysis, MVP Feature Roadmap,
            Go-To-Market Strategy, and interactive Conversational Advisor Q&amp;A.
          </p>
        </div>
      )}

      {/* Recoverable Error Banner */}
      {error && (
        <div
          role="alert"
          className="p-4 sm:p-5 bg-red-50 border border-red-200 text-red-700 rounded-xl text-sm flex flex-col sm:flex-row sm:items-center justify-between gap-4 shadow-sm"
        >
          <div className="flex items-start gap-3">
            <AlertCircle className="w-5 h-5 flex-shrink-0 mt-0.5 text-red-600" aria-hidden="true" />
            <div className="space-y-1">
              <p className="font-semibold text-red-900">Validation Request Failed</p>
              <p className="text-xs sm:text-sm text-red-700 leading-relaxed">{error}</p>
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
              onClick={() => setError(null)}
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

      {/* Full Dashboard Report */}
      {!loading && report && <ReportView report={report} onReset={handleReset} />}
    </div>
  );
};

export default ValidatorPage;
