import React, { useState } from 'react';
import { CheckCircle2, MessageSquarePlus, ThumbsDown, ThumbsUp } from 'lucide-react';
import ideaApi from '@/api/ideaApi';
import Button from '@/components/common/Button';

const FEEDBACK_SECTIONS = [
  'Executive Summary',
  'Market Analysis',
  'Competitors',
  'SWOT & Scorecard',
  'MVP Roadmap',
  'Go-To-Market',
  'AI Advisor',
];

/**
 * Lightweight, non-intrusive post-report feedback widget capturing helpfulness,
 * inaccurate sections, and qualitative improvement notes.
 */
export const ReportFeedbackBar = ({ reportId }) => {
  const [helpful, setHelpful] = useState(null);
  const [flaggedSections, setFlaggedSections] = useState([]);
  const [comment, setComment] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [submitted, setSubmitted] = useState(false);

  const toggleSection = (sec) => {
    setFlaggedSections((prev) =>
      prev.includes(sec) ? prev.filter((item) => item !== sec) : [...prev, sec]
    );
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (helpful === null || submitting) return;
    setSubmitting(true);
    try {
      await ideaApi.submitFeedback({
        report_id: reportId || 'unknown',
        helpful,
        inaccurate_sections: flaggedSections,
        comment: comment.trim(),
      });
    } catch {
      // Gracefully acknowledge even if offline/stateless preview mode
    } finally {
      setSubmitting(false);
      setSubmitted(true);
    }
  };

  if (submitted) {
    return (
      <div
        role="status"
        className="bg-emerald-50/70 border border-emerald-200 rounded-2xl p-4 sm:p-5 flex items-center gap-3 text-sm text-emerald-900 no-print"
      >
        <CheckCircle2 className="w-5 h-5 text-emerald-600 flex-shrink-0" aria-hidden="true" />
        <p className="font-medium">
          Thank you! Your feedback has been recorded to help refine evidence grounding and report quality.
        </p>
      </div>
    );
  }

  return (
    <section
      aria-label="Report Quality Feedback"
      className="bg-white border border-slate-200 rounded-2xl p-5 shadow-sm space-y-4 no-print"
    >
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
        <div className="space-y-0.5">
          <div className="flex items-center gap-2 text-sm font-semibold text-slate-900">
            <MessageSquarePlus className="w-4 h-4 text-blue-600" aria-hidden="true" />
            <span>Was this strategy report helpful for your decision?</span>
          </div>
          <p className="text-xs text-slate-500">
            Optional feedback helps us catch weak evidence, pricing gaps, or unclear recommendations.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <button
            type="button"
            aria-pressed={helpful === true}
            onClick={() => setHelpful(true)}
            className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold border transition ${
              helpful === true
                ? 'bg-emerald-600 text-white border-emerald-600 shadow-sm'
                : 'bg-slate-50 text-slate-700 border-slate-200 hover:bg-emerald-50 hover:text-emerald-800'
            }`}
          >
            <ThumbsUp className="w-3.5 h-3.5" aria-hidden="true" />
            <span>Helpful</span>
          </button>

          <button
            type="button"
            aria-pressed={helpful === false}
            onClick={() => setHelpful(false)}
            className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold border transition ${
              helpful === false
                ? 'bg-rose-600 text-white border-rose-600 shadow-sm'
                : 'bg-slate-50 text-slate-700 border-slate-200 hover:bg-rose-50 hover:text-rose-800'
            }`}
          >
            <ThumbsDown className="w-3.5 h-3.5" aria-hidden="true" />
            <span>Needs Improvement</span>
          </button>
        </div>
      </div>

      {helpful !== null && (
        <form onSubmit={handleSubmit} className="space-y-3 pt-3 border-t border-slate-100">
          <div className="space-y-1.5">
            <p className="text-xs font-semibold text-slate-700">
              Which section felt inaccurate or unclear? (Optional)
            </p>
            <div className="flex flex-wrap gap-1.5">
              {FEEDBACK_SECTIONS.map((sec) => {
                const selected = flaggedSections.includes(sec);
                return (
                  <button
                    key={sec}
                    type="button"
                    aria-pressed={selected}
                    onClick={() => toggleSection(sec)}
                    className={`px-2.5 py-1 rounded-full text-[11px] font-medium border transition ${
                      selected
                        ? 'bg-slate-900 text-white border-slate-900'
                        : 'bg-slate-50 text-slate-600 border-slate-200 hover:bg-slate-100'
                    }`}
                  >
                    {sec}
                  </button>
                );
              })}
            </div>
          </div>

          <div className="space-y-1.5">
            <label htmlFor="reportFeedbackComment" className="text-xs font-semibold text-slate-700 block">
              What should improve? (Optional)
            </label>
            <textarea
              id="reportFeedbackComment"
              rows={2}
              maxLength={1500}
              value={comment}
              onChange={(e) => setComment(e.target.value)}
              placeholder="e.g., Add local competitor pricing, tighten MVP timeline, clarify B2B buyer assumptions..."
              className="w-full rounded-xl border border-slate-300 bg-slate-50/40 px-3 py-2 text-xs sm:text-sm text-slate-900 placeholder:text-slate-400 focus:bg-white focus:outline-none focus:border-blue-600"
            />
          </div>

          <div className="flex justify-end">
            <Button type="submit" variant="primary" size="sm" disabled={submitting}>
              {submitting ? 'Submitting...' : 'Submit Feedback'}
            </Button>
          </div>
        </form>
      )}
    </section>
  );
};

export default ReportFeedbackBar;
