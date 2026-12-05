import React, { useCallback, useEffect, useRef, useState } from 'react';
import { useLocation } from 'react-router-dom';
import { AlertCircle, CheckCircle2, Lightbulb, Sparkles } from 'lucide-react';
import ideaApi from '@/api/ideaApi';
import Card from '@/components/common/Card';
import IdeaInputCard from '@/components/validator/IdeaInputCard';
import ValidationLoadingState from '@/components/validator/ValidationLoadingState';
import ReportView from '@/components/validator/ReportView';

const WRITING_TIPS = [
  {
    title: 'Target Audience',
    description: 'Specify who experiences the pain (e.g., college seniors, regional logistics fleets, indie clinics).',
  },
  {
    title: 'Core Pain Point',
    description: 'Explain why existing tools or manual workflows fall short today.',
  },
  {
    title: 'Product Mechanism',
    description: 'Mention how your product solves it (e.g., AI mock voice coaching, automated route scoring).',
  },
  {
    title: 'Business Model',
    description: 'Include how you plan to monetize (freemium B2C, per-seat B2B SaaS, or university licensing).',
  },
];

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
      {/* Empty / Welcome State Header */}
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
            Submit your venture concept to trigger our sequential multi-agent pipeline. It analyzes market
            opportunity via live Tavily search, profiles real competitors, evaluates SWOT, and generates an
            exportable executive dashboard.
          </p>
        </div>
      )}

      {/* Error Banner */}
      {error && (
        <div
          role="alert"
          className="p-4 bg-red-50 border border-red-200 text-red-700 rounded-xl text-sm flex items-start gap-3 shadow-sm"
        >
          <AlertCircle className="w-5 h-5 flex-shrink-0 mt-0.5 text-red-600" aria-hidden="true" />
          <div className="space-y-1">
            <p className="font-semibold text-red-900">Validation Request Failed</p>
            <p className="text-xs sm:text-sm text-red-700 leading-relaxed">{error}</p>
          </div>
        </div>
      )}

      {/* Visual Pipeline Loading Experience */}
      {loading && <ValidationLoadingState requestPhase="running" />}

      {/* Input Form & Empty-State Writing Guide */}
      {!loading && !report && (
        <div className="space-y-8">
          <IdeaInputCard
            ideaText={ideaText}
            onChangeIdea={setIdeaText}
            onSubmit={handleSubmit}
            loading={loading}
          />

          <Card
            title="Tips for a High-Precision Analysis"
            subtitle="Include these four dimensions to get sharper TAM sizing and competitor matches"
            icon={Lightbulb}
            iconClassName="text-amber-600 bg-amber-50 border-amber-100"
          >
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              {WRITING_TIPS.map((tip) => (
                <div
                  key={tip.title}
                  className="bg-slate-50/70 border border-slate-200/80 rounded-xl p-4 flex items-start gap-3"
                >
                  <CheckCircle2
                    className="w-4 h-4 text-emerald-600 flex-shrink-0 mt-0.5"
                    aria-hidden="true"
                  />
                  <div className="space-y-1">
                    <h4 className="text-sm font-semibold text-slate-900">{tip.title}</h4>
                    <p className="text-xs text-slate-600 leading-relaxed">{tip.description}</p>
                  </div>
                </div>
              ))}
            </div>
          </Card>
        </div>
      )}

      {/* Full Dashboard Report */}
      {!loading && report && <ReportView report={report} onReset={handleReset} />}
    </div>
  );
};

export default ValidatorPage;
