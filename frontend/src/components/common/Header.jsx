import React, { useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import {
  ChevronDown,
  FileText,
  History,
  Menu,
  MessageSquare,
  Plus,
  Sparkles,
  X,
} from 'lucide-react';
import { useApp } from '@/context/AppContext';
import { APP_NAME } from '@/utils/constants';

export const Header = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [historyOpen, setHistoryOpen] = useState(false);
  const { activeReport, recentReports, setActiveReport, selectRecentReport, setAdvisorDrawerOpen } = useApp();

  const navLinks = [
    { to: '/', label: 'Overview' },
    { to: '/validator', label: 'Workspace' },
    { to: '/about', label: 'Methodology' },
  ];

  const handleOpenAdvisor = () => {
    setMobileMenuOpen(false);
    if (location.pathname !== '/validator') {
      navigate('/validator');
    }
    setAdvisorDrawerOpen(true);
  };

  const handleSelectHistoryItem = (entry) => {
    setHistoryOpen(false);
    setMobileMenuOpen(false);
    if (entry?.report) {
      selectRecentReport(entry.report);
      navigate('/validator');
    }
  };

  return (
    <header className="sticky top-0 z-50 bg-white/90 backdrop-blur-md border-b border-slate-200/80 no-print">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between gap-4">
        {/* Brand Identity */}
        <Link
          to="/"
          className="flex items-center space-x-3 text-slate-900 hover:opacity-90 rounded-lg focus:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2"
        >
          <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-slate-900 to-blue-700 flex items-center justify-center text-white shadow-sm">
            <Sparkles className="w-4 h-4" aria-hidden="true" />
          </div>
          <div>
            <span className="font-semibold text-sm sm:text-base text-slate-900 block leading-tight tracking-tight">
              {APP_NAME}
            </span>
            <span className="text-[11px] text-slate-500 block leading-none mt-0.5">
              Venture Intelligence Workspace
            </span>
          </div>
        </Link>

        {/* Desktop Navigation */}
        <nav className="hidden md:flex items-center gap-1.5" aria-label="Primary Navigation">
          {navLinks.map((link) => {
            const isActive = location.pathname === link.to;
            return (
              <Link
                key={link.to}
                to={link.to}
                className={`px-3 py-1.5 rounded-lg text-sm font-medium transition focus:outline-none focus-visible:ring-2 focus-visible:ring-primary ${
                  isActive
                    ? 'text-slate-900 bg-slate-100 font-semibold'
                    : 'text-slate-600 hover:text-slate-900 hover:bg-slate-50'
                }`}
              >
                {link.label}
              </Link>
            );
          })}

          {activeReport && (
            <>
              <div className="h-4 w-px bg-slate-200 mx-1" aria-hidden="true" />
              <Link
                to="/validator"
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold text-primary bg-primary-soft border border-blue-200/80 hover:bg-blue-100/70 transition max-w-[170px]"
              >
                <FileText className="w-3.5 h-3.5 flex-shrink-0" aria-hidden="true" />
                <span className="truncate">{activeReport.title || 'Active Brief'}</span>
              </Link>

              <button
                type="button"
                onClick={handleOpenAdvisor}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold text-indigo-700 bg-indigo-50 border border-indigo-200/80 hover:bg-indigo-100/70 transition focus:outline-none focus-visible:ring-2 focus-visible:ring-primary"
              >
                <MessageSquare className="w-3.5 h-3.5" aria-hidden="true" />
                <span>Advisor</span>
              </button>
            </>
          )}

          {recentReports.length > 0 && (
            <div className="relative">
              <button
                type="button"
                aria-expanded={historyOpen}
                onClick={() => setHistoryOpen((prev) => !prev)}
                className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg text-xs font-medium text-slate-600 hover:text-slate-900 hover:bg-slate-100 transition"
              >
                <History className="w-3.5 h-3.5" aria-hidden="true" />
                <span>History</span>
                <ChevronDown className="w-3 h-3" aria-hidden="true" />
              </button>

              {historyOpen && (
                <div className="absolute right-0 mt-2 w-72 rounded-xl bg-white border border-slate-200 shadow-lg py-2 z-50">
                  <p className="px-3.5 py-1 text-[10px] font-bold uppercase tracking-wider text-slate-400">
                    Recent Validations
                  </p>
                  {recentReports.map((entry) => (
                    <button
                      key={entry.id}
                      type="button"
                      onClick={() => handleSelectHistoryItem(entry)}
                      className="w-full px-3.5 py-2 text-left hover:bg-slate-50 flex items-center justify-between gap-2 transition"
                    >
                      <div className="min-w-0">
                        <p className="text-xs font-semibold text-slate-900 truncate">{entry.title}</p>
                        <p className="text-[11px] text-slate-500 truncate">{entry.industry}</p>
                      </div>
                      {entry.score != null && (
                        <span className="text-[11px] font-bold px-2 py-0.5 rounded-full bg-slate-100 text-slate-700 tabular-nums">
                          {entry.score}
                        </span>
                      )}
                    </button>
                  ))}
                </div>
              )}
            </div>
          )}

          <div className="h-4 w-px bg-slate-200 mx-1" aria-hidden="true" />

          <Link
            to="/validator"
            onClick={() => {
              if (location.pathname === '/validator' && activeReport) {
                setActiveReport(null);
              }
            }}
            className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg text-sm font-medium bg-slate-900 text-white hover:bg-slate-800 shadow-sm transition focus:outline-none focus-visible:ring-2 focus-visible:ring-slate-900 focus-visible:ring-offset-2"
          >
            {activeReport && location.pathname === '/validator' ? (
              <>
                <Plus className="w-3.5 h-3.5" aria-hidden="true" />
                <span>New Analysis</span>
              </>
            ) : (
              <span>Validate Idea</span>
            )}
          </Link>
        </nav>

        {/* Mobile menu button */}
        <div className="md:hidden flex items-center gap-2">
          {activeReport && (
            <button
              type="button"
              onClick={handleOpenAdvisor}
              aria-label="Open AI Startup Advisor"
              className="p-2 rounded-lg text-indigo-700 bg-indigo-50 border border-indigo-200/80"
            >
              <MessageSquare className="w-4 h-4" aria-hidden="true" />
            </button>
          )}
          <button
            type="button"
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
            aria-expanded={mobileMenuOpen}
            aria-label="Toggle navigation menu"
            className="p-2 rounded-lg text-slate-600 hover:text-slate-900 hover:bg-slate-100 focus:outline-none focus-visible:ring-2 focus-visible:ring-primary"
          >
            {mobileMenuOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
          </button>
        </div>
      </div>

      {/* Mobile Menu Dropdown */}
      {mobileMenuOpen && (
        <nav
          aria-label="Mobile Navigation"
          className="md:hidden border-t border-slate-200 bg-white px-4 pt-2 pb-4 space-y-1 shadow-lg"
        >
          {navLinks.map((link) => {
            const isActive = location.pathname === link.to;
            return (
              <Link
                key={link.to}
                to={link.to}
                onClick={() => setMobileMenuOpen(false)}
                className={`block px-3.5 py-2.5 rounded-lg text-sm font-medium ${
                  isActive
                    ? 'text-slate-900 bg-slate-100 font-semibold'
                    : 'text-slate-700 hover:bg-slate-50'
                }`}
              >
                {link.label}
              </Link>
            );
          })}
          {recentReports.length > 0 && (
            <div className="pt-2 mt-2 border-t border-slate-100 space-y-1">
              <p className="px-3.5 py-1 text-[10px] font-bold uppercase tracking-wider text-slate-400">
                Recent Briefs
              </p>
              {recentReports.slice(0, 3).map((entry) => (
                <button
                  key={entry.id}
                  type="button"
                  onClick={() => handleSelectHistoryItem(entry)}
                  className="w-full text-left px-3.5 py-2 rounded-lg text-xs font-medium text-slate-700 hover:bg-slate-50 flex items-center justify-between"
                >
                  <span className="truncate">{entry.title}</span>
                  {entry.score != null && <span className="font-bold text-slate-500">{entry.score}/100</span>}
                </button>
              ))}
            </div>
          )}
        </nav>
      )}
    </header>
  );
};

export default Header;
