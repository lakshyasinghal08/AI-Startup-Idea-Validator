import React, { useEffect, useState } from 'react';
import {
  Award,
  Calendar,
  Compass,
  FileText,
  Gauge,
  Grid,
  Layers,
  ListChecks,
  MessageSquare,
  Rocket,
  ShieldAlert,
  Sparkles,
  Swords,
  TrendingUp,
} from 'lucide-react';

export const REPORT_SECTIONS = [
  { id: 'report-exec-summary', label: '1. Executive Summary', icon: Compass },
  { id: 'report-overview', label: '2. Startup Overview', icon: FileText },
  { id: 'report-opportunity', label: '3. Opportunity Snapshot', icon: Sparkles },
  { id: 'report-market', label: '4. Market Analysis', icon: TrendingUp },
  { id: 'report-competitors', label: '5. Competitors', icon: Swords },
  { id: 'report-swot', label: '6. SWOT Analysis', icon: Grid },
  { id: 'report-scorecard', label: '7. Business Scorecard', icon: Gauge },
  { id: 'report-mvp', label: '8. MVP Roadmap', icon: Layers },
  { id: 'report-gtm', label: '9. Go-To-Market', icon: Rocket },
  { id: 'report-risks', label: '10. Risks & Assumptions', icon: ShieldAlert },
  { id: 'report-priority', label: '11. Priority Plan', icon: ListChecks },
  { id: 'report-roadmap', label: '12. 30-60-90 Roadmap', icon: Calendar },
  { id: 'report-advisor', label: '13. AI Advisor', icon: MessageSquare },
  { id: 'report-conclusion', label: '14. Final Verdict', icon: Award },
];

/**
 * Isolated sticky navigation component synchronizing scroll-spy and workspace tabs.
 */
export const ReportNavigation = ({ variant = 'desktop', activeSectionId, onSelectSection }) => {
  const [scrollSection, setScrollSection] = useState('report-exec-summary');
  const activeSection = activeSectionId || scrollSection;

  useEffect(() => {
    const observer = new IntersectionObserver(
      (entries) => {
        const visible = entries
          .filter((e) => e.isIntersecting)
          .sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top);
        if (visible.length > 0) {
          setScrollSection(visible[0].target.id);
        }
      },
      { rootMargin: '-20% 0px -65% 0px', threshold: 0.05 }
    );

    REPORT_SECTIONS.forEach((sec) => {
      const el = document.getElementById(sec.id);
      if (el) observer.observe(el);
    });

    return () => observer.disconnect();
  }, []);

  const scrollToSection = (id) => {
    setScrollSection(id);
    if (onSelectSection) {
      onSelectSection(id);
    } else {
      document.getElementById(id)?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  };

  if (variant === 'mobile') {
    return (
      <nav
        aria-label="Mobile Report Sections Navigation"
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
                aria-current={isActive ? 'location' : undefined}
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
    );
  }

  return (
    <aside className="hidden lg:block w-56 flex-shrink-0 sticky top-24 no-print">
      <nav
        aria-label="Report Table of Contents"
        className="bg-white border border-slate-200/90 rounded-xl p-3 shadow-sm space-y-0.5"
      >
        <p className="px-3 py-1.5 text-[11px] font-semibold text-slate-400 uppercase tracking-wider">
          Report Contents
        </p>
        {REPORT_SECTIONS.map((sec) => {
          const Icon = sec.icon;
          const isActive = activeSection === sec.id;
          return (
            <button
              key={sec.id}
              type="button"
              aria-current={isActive ? 'location' : undefined}
              onClick={() => scrollToSection(sec.id)}
              className={`w-full flex items-center gap-2 px-3 py-1.5 rounded-lg text-xs font-medium text-left transition focus:outline-none focus-visible:ring-2 focus-visible:ring-blue-600 ${
                isActive
                  ? 'bg-blue-50 text-blue-700 font-semibold'
                  : 'text-slate-600 hover:bg-slate-50 hover:text-slate-900'
              }`}
            >
              <Icon className="w-3.5 h-3.5 flex-shrink-0" aria-hidden="true" />
              <span className="truncate">{sec.label}</span>
            </button>
          );
        })}
      </nav>
    </aside>
  );
};

export default ReportNavigation;
