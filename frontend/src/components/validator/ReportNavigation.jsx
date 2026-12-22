import React, { useEffect, useState } from 'react';
import { Award, CheckSquare, Compass, Grid, Layers, MessageSquare, Rocket, ShieldAlert, Swords, TrendingUp } from 'lucide-react';

export const REPORT_SECTIONS = [
  { id: 'report-overview', label: 'Overview', icon: Compass },
  { id: 'report-market', label: 'Market', icon: TrendingUp },
  { id: 'report-competitors', label: 'Competitors', icon: Swords },
  { id: 'report-swot', label: 'SWOT', icon: Grid },
  { id: 'report-recommendations', label: 'Recommendations', icon: CheckSquare },
  { id: 'report-risks', label: 'Risks', icon: ShieldAlert },
  { id: 'report-mvp', label: 'MVP Roadmap', icon: Layers },
  { id: 'report-gtm', label: 'Go-To-Market', icon: Rocket },
  { id: 'report-conclusion', label: 'Conclusion', icon: Award },
  { id: 'report-advisor', label: 'Advisor', icon: MessageSquare },
];

/**
 * Isolated sticky navigation component managing scroll-spy state locally
 * so scroll events do not trigger re-renders of the entire report body.
 */
export const ReportNavigation = ({ variant = 'desktop', activeSectionId, onSelectSection }) => {
  const [scrollSection, setScrollSection] = useState('report-overview');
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
      const el = document.getElementById(id);
      if (el) {
        el.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }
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
              aria-current={isActive ? 'location' : undefined}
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
  );
};

export default ReportNavigation;
