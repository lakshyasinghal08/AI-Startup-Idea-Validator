import React, { useEffect, useMemo, useRef, useState } from 'react';
import {
  Check,
  CheckCircle2,
  Copy,
  Loader2,
  MessageSquare,
  RotateCcw,
  Send,
  Sparkles,
} from 'lucide-react';
import Card from '@/components/common/Card';
import Button from '@/components/common/Button';
import ideaApi from '@/api/ideaApi';

/**
 * Lightweight, safe inline formatter supporting **bold** and `code` spans.
 */
const renderInlineFormatting = (text) => {
  const parts = String(text).split(/(\*\*[^*]+\*\*|`[^`]+`)/g);
  return parts.map((part, idx) => {
    if (part.startsWith('**') && part.endsWith('**') && part.length > 4) {
      return (
        <strong key={idx} className="font-semibold text-slate-900">
          {part.slice(2, -2)}
        </strong>
      );
    }
    if (part.startsWith('`') && part.endsWith('`') && part.length > 2) {
      return (
        <code
          key={idx}
          className="px-1.5 py-0.5 rounded bg-slate-100 text-slate-800 font-mono text-[12px]"
        >
          {part.slice(1, -1)}
        </code>
      );
    }
    return <React.Fragment key={idx}>{part}</React.Fragment>;
  });
};

/**
 * Zero-dependency Markdown block renderer for Advisor replies.
 */
const AdvisorMarkdown = ({ content }) => {
  const lines = String(content || '').split('\n');
  const elements = [];
  let listBuffer = [];
  let listType = null;

  const flushList = (keyPrefix) => {
    if (listBuffer.length === 0) return;
    const Tag = listType === 'ol' ? 'ol' : 'ul';
    const listClass =
      listType === 'ol'
        ? 'list-decimal pl-5 space-y-1 text-sm text-slate-700'
        : 'list-disc pl-5 space-y-1 text-sm text-slate-700';

    elements.push(
      <Tag key={`${keyPrefix}-list`} className={listClass}>
        {listBuffer.map((item, idx) => (
          <li key={idx} className="leading-relaxed break-words">
            {renderInlineFormatting(item)}
          </li>
        ))}
      </Tag>
    );
    listBuffer = [];
    listType = null;
  };

  lines.forEach((rawLine, index) => {
    const line = rawLine.trim();
    if (!line) {
      flushList(`empty-${index}`);
      return;
    }

    const headingMatch = line.match(/^#{1,4}\s+(.+)$/);
    if (headingMatch) {
      flushList(`h-${index}`);
      elements.push(
        <h5 key={`h-${index}`} className="text-sm font-bold text-slate-900 pt-1 break-words">
          {renderInlineFormatting(headingMatch[1])}
        </h5>
      );
      return;
    }

    const ulMatch = line.match(/^[-*•]\s+(.+)$/);
    if (ulMatch) {
      if (listType && listType !== 'ul') flushList(`switch-ul-${index}`);
      listType = 'ul';
      listBuffer.push(ulMatch[1]);
      return;
    }

    const olMatch = line.match(/^\d+[.)]\s+(.+)$/);
    if (olMatch) {
      if (listType && listType !== 'ol') flushList(`switch-ol-${index}`);
      listType = 'ol';
      listBuffer.push(olMatch[1]);
      return;
    }

    flushList(`p-${index}`);
    elements.push(
      <p key={`p-${index}`} className="text-sm text-slate-700 leading-relaxed break-words">
        {renderInlineFormatting(line)}
      </p>
    );
  });

  flushList('end');
  return <div className="space-y-2">{elements}</div>;
};

/**
 * Interactive "Ask Your Startup Advisor" panel anchored below the validation report.
 * Sends follow-up questions against the cached server-side PipelineContext without
 * re-running Tavily or any upstream validation agent.
 */
export const AdvisorPanel = ({ report }) => {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');
  const [failedQuestion, setFailedQuestion] = useState('');
  const [copiedId, setCopiedId] = useState(null);

  const messagesEndRef = useRef(null);
  const scrollContainerRef = useRef(null);

  const topCompetitorName = useMemo(() => {
    const first = report?.competitor_analysis?.direct_competitors?.[0];
    if (first && typeof first === 'object' && first.name) return first.name;
    if (typeof first === 'string' && first.trim()) return first.trim();
    return null;
  }, [report]);

  const loadedSections = useMemo(() => {
    const sections = ['Startup Idea'];
    if (report?.market_analysis?.tam || report?.market_research) sections.push('Market');
    if (report?.competitor_analysis?.direct_competitors?.length > 0 || report?.competitors?.length > 0) {
      sections.push('Competitors');
    }
    if (report?.swot_analysis?.strengths?.length > 0) sections.push('SWOT');
    if (report?.mvp_recommendations?.core_value_proposition) sections.push('MVP Roadmap');
    if (report?.gtm_strategy?.executive_gtm_summary?.statement) sections.push('Go-To-Market');
    return sections;
  }, [report]);

  const starterPrompts = useMemo(() => {
    const ventureName = report?.title || 'this startup';
    return [
      topCompetitorName
        ? `How can ${ventureName} differentiate against ${topCompetitorName}?`
        : 'Which competitor is strongest and how do we differentiate?',
      'Which MVP feature should I build first?',
      'Why did you recommend this pricing strategy?',
      'What is our biggest launch risk and how do we mitigate it?',
      'How should we acquire our first 100 customers?',
    ];
  }, [report?.title, topCompetitorName]);

  const activeSuggestions = useMemo(() => {
    for (let i = messages.length - 1; i >= 0; i -= 1) {
      if (
        messages[i].role === 'assistant' &&
        Array.isArray(messages[i].follow_up_prompts) &&
        messages[i].follow_up_prompts.length > 0
      ) {
        return messages[i].follow_up_prompts;
      }
    }
    return starterPrompts;
  }, [messages, starterPrompts]);

  // Reset and hydrate any existing server-side session history when report changes
  useEffect(() => {
    let active = true;
    setMessages([]);
    setInput('');
    setError('');
    setFailedQuestion('');

    if (!report?.id) {
      return () => {
        active = false;
      };
    }

    ideaApi
      .getAdvisorSession(report.id)
      .then((sessionData) => {
        if (!active) return;
        const history = Array.isArray(sessionData?.history) ? sessionData.history : [];
        if (history.length > 0) {
          setMessages(
            history.map((turn, idx) => ({
              id: `hydrated-${idx}-${turn.role}`,
              role: turn.role === 'user' ? 'user' : 'assistant',
              content: turn.content || '',
              referenced_sections: Array.isArray(turn.referenced_sections)
                ? turn.referenced_sections
                : [],
              actionable_next_steps: Array.isArray(turn.actionable_next_steps)
                ? turn.actionable_next_steps
                : [],
              follow_up_prompts:
                Array.isArray(turn.follow_up_questions) && turn.follow_up_questions.length > 0
                  ? turn.follow_up_questions
                  : Array.isArray(turn.follow_up_prompts)
                    ? turn.follow_up_prompts
                    : [],
            }))
          );
        }
      })
      .catch(() => {
        // Fresh report or unreachable session lookup starts cleanly with empty history
      });

    return () => {
      active = false;
    };
  }, [report?.id]);

  // Auto-scroll chat viewport smoothly when conversation updates
  useEffect(() => {
    if (scrollContainerRef.current) {
      scrollContainerRef.current.scrollTo({
        top: scrollContainerRef.current.scrollHeight,
        behavior: 'smooth',
      });
    }
  }, [messages, isLoading]);

  const sendQuestion = async (rawQuestion, { skipAppendUser = false } = {}) => {
    const question = (rawQuestion ?? input).trim();
    if (!question || isLoading) return;
    if (!report?.id) {
      setError('Validation report ID is missing. Please run startup validation first.');
      return;
    }

    setError('');
    setFailedQuestion('');
    if (!skipAppendUser) {
      const userMessage = {
        id: `user-${Date.now()}`,
        role: 'user',
        content: question,
      };
      setMessages((prev) => [...prev, userMessage]);
      setInput('');
    }
    setIsLoading(true);

    try {
      const response = await ideaApi.askAdvisor({
        session_id: report.id,
        message: question,
        report_context: report,
      });

      const payload = response?.data?.answer ? response.data : response;
      const followUps =
        Array.isArray(payload?.follow_up_questions) && payload.follow_up_questions.length > 0
          ? payload.follow_up_questions
          : Array.isArray(payload?.follow_up_prompts)
            ? payload.follow_up_prompts
            : [];
      const assistantMessage = {
        id: `assistant-${Date.now()}`,
        role: 'assistant',
        content: payload?.answer || 'No response available from cached report context.',
        referenced_sections: Array.isArray(payload?.referenced_sections)
          ? payload.referenced_sections
          : [],
        actionable_next_steps: Array.isArray(payload?.actionable_next_steps)
          ? payload.actionable_next_steps
          : [],
        follow_up_prompts: followUps,
      };
      setMessages((prev) => [...prev, assistantMessage]);
    } catch (err) {
      setFailedQuestion(question);
      setError(err?.message || 'Unable to get a response from Startup Advisor right now.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleClearConversation = async () => {
    setMessages([]);
    setError('');
    setFailedQuestion('');
    setCopiedId(null);
    if (report?.id) {
      try {
        await ideaApi.clearAdvisorSession(report.id);
      } catch {
        // Ignore network errors when clearing locally cached chat
      }
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    sendQuestion();
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && (!e.shiftKey || e.ctrlKey || e.metaKey)) {
      e.preventDefault();
      sendQuestion();
    }
  };

  const handleCopyMessage = async (msg) => {
    const sections =
      msg.referenced_sections?.length > 0
        ? `\n\nReferenced Sections: ${msg.referenced_sections.join(', ')}`
        : '';
    const steps =
      msg.actionable_next_steps?.length > 0
        ? `\n\nActionable Next Steps:\n${msg.actionable_next_steps.map((s) => `- ${s}`).join('\n')}`
        : '';
    const fullText = `${msg.content}${sections}${steps}`;

    try {
      if (navigator.clipboard?.writeText) {
        await navigator.clipboard.writeText(fullText);
      } else {
        const ta = document.createElement('textarea');
        ta.value = fullText;
        ta.style.position = 'fixed';
        ta.style.opacity = '0';
        document.body.appendChild(ta);
        ta.select();
        document.execCommand('copy');
        document.body.removeChild(ta);
      }
      setCopiedId(msg.id);
      setTimeout(() => setCopiedId((curr) => (curr === msg.id ? null : curr)), 2000);
    } catch (err) {
      console.error('Failed to copy advisor response:', err);
    }
  };

  return (
    <Card
      title="Ask Your AI Startup Advisor"
      subtitle="Interactive strategic Q&A grounded exclusively in your cached validation dossier"
      icon={MessageSquare}
      iconClassName="text-indigo-600 bg-indigo-50 border-indigo-100"
      headerAction={
        <div className="flex items-center gap-2 no-print">
          {messages.length > 0 && (
            <button
              type="button"
              onClick={handleClearConversation}
              disabled={isLoading}
              aria-label="Clear conversation history"
              className="inline-flex items-center gap-1.5 text-xs font-medium px-2.5 py-1 rounded-lg border border-slate-200 bg-white text-slate-600 hover:bg-slate-50 hover:text-slate-900 transition disabled:opacity-50 focus:outline-none focus-visible:ring-2 focus-visible:ring-blue-600"
            >
              <RotateCcw className="w-3.5 h-3.5" aria-hidden="true" />
              <span>Clear Conversation</span>
            </button>
          )}
          <span className="hidden sm:inline-flex items-center gap-1.5 text-[11px] font-medium px-2.5 py-1 rounded-full bg-indigo-50 text-indigo-700 border border-indigo-100">
            <Sparkles className="w-3 h-3" aria-hidden="true" />
            <span>Cached Context Active</span>
          </span>
        </div>
      }
    >
      <div className="space-y-4">
        {/* Scrollable Conversation History Viewport */}
        <div
          ref={scrollContainerRef}
          role="log"
          aria-live="polite"
          aria-label="Advisor conversation history"
          className="print-expand min-h-[210px] max-h-[460px] overflow-y-auto rounded-xl border border-slate-200/80 bg-slate-50/70 p-4 space-y-4"
        >
          {messages.length === 0 && !isLoading && (
            <div className="text-center py-5 space-y-3">
              <p className="text-sm font-medium text-slate-800">
                Ask any follow-up question about{' '}
                <span className="font-semibold text-slate-900">
                  {report?.title || 'your startup report'}
                </span>
                .
              </p>
              <p className="text-xs text-slate-500 max-w-lg mx-auto">
                Your Advisor answers directly from your cached dossier without re-running web searches.
              </p>
              <div className="flex flex-wrap items-center justify-center gap-1.5 pt-1">
                {loadedSections.map((sec) => (
                  <span
                    key={sec}
                    className="inline-flex items-center gap-1 text-[11px] font-medium px-2.5 py-0.5 rounded-full bg-white text-slate-600 border border-slate-200"
                  >
                    <CheckCircle2 className="w-3 h-3 text-emerald-600" aria-hidden="true" />
                    <span>{sec}</span>
                  </span>
                ))}
              </div>
            </div>
          )}

          {messages.map((msg) =>
            msg.role === 'user' ? (
              <div key={msg.id} className="flex justify-end">
                <div className="max-w-[85%] sm:max-w-[75%] rounded-2xl rounded-tr-sm bg-slate-900 text-white px-4 py-2.5 text-sm shadow-sm break-words">
                  {msg.content}
                </div>
              </div>
            ) : (
              <div
                key={msg.id}
                className="bg-white border border-slate-200 rounded-2xl rounded-tl-sm p-4 shadow-sm space-y-3"
              >
                <div className="flex items-center justify-between gap-2 border-b border-slate-100 pb-2">
                  <div className="flex items-center gap-2 text-xs font-semibold text-indigo-700">
                    <Sparkles className="w-3.5 h-3.5" aria-hidden="true" />
                    <span>AI Startup Advisor</span>
                  </div>
                  <button
                    type="button"
                    onClick={() => handleCopyMessage(msg)}
                    aria-label="Copy advisor response"
                    className="no-print inline-flex items-center gap-1 text-[11px] font-medium text-slate-500 hover:text-slate-900 px-2 py-1 rounded-md hover:bg-slate-100 transition focus:outline-none focus-visible:ring-2 focus-visible:ring-blue-600"
                  >
                    {copiedId === msg.id ? (
                      <>
                        <Check className="w-3 h-3 text-emerald-600" aria-hidden="true" />
                        <span className="text-emerald-700">Copied</span>
                      </>
                    ) : (
                      <>
                        <Copy className="w-3 h-3" aria-hidden="true" />
                        <span>Copy</span>
                      </>
                    )}
                  </button>
                </div>

                <AdvisorMarkdown content={msg.content} />

                {msg.actionable_next_steps?.length > 0 && (
                  <div className="bg-emerald-50/50 border border-emerald-200/70 rounded-xl p-3 space-y-1.5">
                    <p className="text-[11px] font-bold uppercase tracking-wider text-emerald-800">
                      Actionable Next Steps
                    </p>
                    <ul className="space-y-1">
                      {msg.actionable_next_steps.map((step, sIdx) => (
                        <li
                          key={sIdx}
                          className="flex items-start gap-2 text-xs text-slate-800 leading-relaxed"
                        >
                          <CheckCircle2
                            className="w-3.5 h-3.5 text-emerald-600 flex-shrink-0 mt-0.5"
                            aria-hidden="true"
                          />
                          <span className="break-words">{step}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}

                {msg.referenced_sections?.length > 0 && (
                  <div className="flex flex-wrap items-center gap-1.5 pt-1">
                    <span className="text-[11px] font-medium text-slate-400 mr-1">Sources:</span>
                    {msg.referenced_sections.map((sec, rIdx) => (
                      <span
                        key={rIdx}
                        className="text-[11px] font-medium px-2 py-0.5 rounded-full bg-slate-100 text-slate-600 border border-slate-200"
                      >
                        {sec}
                      </span>
                    ))}
                  </div>
                )}
              </div>
            )
          )}

          {isLoading && (
            <div className="flex items-center gap-2.5 bg-white border border-indigo-100 rounded-2xl rounded-tl-sm px-4 py-3 text-xs sm:text-sm text-indigo-800 shadow-sm w-fit">
              <Loader2 className="w-4 h-4 animate-spin text-indigo-600" aria-hidden="true" />
              <span>Advisor is analyzing your cached validation report...</span>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {/* Suggested Follow-Up Prompts */}
        {activeSuggestions.length > 0 && (
          <div className="space-y-1.5 no-print">
            <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-400">
              Suggested Questions
            </p>
            <div className="flex flex-wrap gap-2">
              {activeSuggestions.map((promptText, idx) => (
                <button
                  key={idx}
                  type="button"
                  disabled={isLoading}
                  onClick={() => sendQuestion(promptText)}
                  className="text-left text-xs px-3 py-1.5 rounded-full bg-white border border-slate-200 text-slate-700 hover:border-indigo-300 hover:bg-indigo-50/60 hover:text-indigo-800 transition disabled:opacity-50 focus:outline-none focus-visible:ring-2 focus-visible:ring-blue-600"
                >
                  {promptText}
                </button>
              ))}
            </div>
          </div>
        )}

        {error && (
          <div
            role="alert"
            className="flex flex-wrap items-center justify-between gap-2 text-xs text-rose-700 bg-rose-50 border border-rose-200 rounded-lg px-3.5 py-2.5"
          >
            <span>{error}</span>
            {failedQuestion && (
              <button
                type="button"
                disabled={isLoading}
                onClick={() => sendQuestion(failedQuestion, { skipAppendUser: true })}
                className="inline-flex items-center gap-1 font-semibold underline hover:no-underline text-rose-800 disabled:opacity-50"
              >
                <RotateCcw className="w-3 h-3" aria-hidden="true" />
                <span>Retry</span>
              </button>
            )}
          </div>
        )}

        {/* Chat Input Bar */}
        <form onSubmit={handleSubmit} className="space-y-2 no-print">
          <div className="flex flex-col sm:flex-row gap-2.5">
            <label htmlFor="advisor-chat-input" className="sr-only">
              Ask a follow-up question about your startup report
            </label>
            <textarea
              id="advisor-chat-input"
              rows={2}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              disabled={isLoading}
              placeholder="Ask about competitors, MVP trade-offs, pricing, risks, or your first 100 customers..."
              className="flex-1 resize-none rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm text-slate-900 placeholder:text-slate-400 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-500/20 disabled:bg-slate-100"
            />
            <Button
              type="submit"
              variant="primary"
              disabled={isLoading || !input.trim()}
              className="sm:self-end px-4 py-2.5"
              aria-label="Send question to Startup Advisor"
            >
              {isLoading ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin" aria-hidden="true" />
                  <span>Thinking...</span>
                </>
              ) : (
                <>
                  <Send className="w-4 h-4" aria-hidden="true" />
                  <span>Ask Advisor</span>
                </>
              )}
            </Button>
          </div>
          <p className="text-[11px] text-slate-400">
            Press <kbd className="px-1 py-0.5 rounded bg-slate-100 border border-slate-200 font-mono">Enter</kbd>{' '}
            or <kbd className="px-1 py-0.5 rounded bg-slate-100 border border-slate-200 font-mono">Ctrl+Enter</kbd>{' '}
            to send &bull; <kbd className="px-1 py-0.5 rounded bg-slate-100 border border-slate-200 font-mono">Shift+Enter</kbd>{' '}
            for new line
          </p>
        </form>
      </div>
    </Card>
  );
};

export default AdvisorPanel;
