import React, { createContext, useCallback, useContext, useEffect, useState } from 'react';

const STORAGE_KEY = 'startup_validator_recent_reports_v1';
const MAX_RECENT = 5;

const AppContext = createContext(null);

export const AppProvider = ({ children }) => {
  const [recentReports, setRecentReports] = useState(() => {
    try {
      const saved = window.localStorage.getItem(STORAGE_KEY);
      const parsed = saved ? JSON.parse(saved) : [];
      return Array.isArray(parsed) ? parsed : [];
    } catch {
      return [];
    }
  });
  const [activeReport, setActiveReport] = useState(null);
  const [advisorDrawerOpen, setAdvisorDrawerOpen] = useState(false);

  useEffect(() => {
    try {
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify(recentReports.slice(0, MAX_RECENT)));
    } catch {
      // Ignore quota / privacy mode storage restrictions
    }
  }, [recentReports]);

  const addRecentReport = useCallback((report) => {
    if (!report || !report.id) return;
    setActiveReport(report);
    setRecentReports((prev) => {
      const filtered = prev.filter((item) => item?.id !== report.id);
      return [
        {
          id: report.id,
          title: report.title || 'Untitled Venture',
          industry: report.industry || 'Technology',
          score: report.overall_validation_score || report.scores?.overall || null,
          verdict: report.strategic_decision?.executive_decision?.verdict || null,
          savedAt: new Date().toISOString(),
          report,
        },
        ...filtered,
      ].slice(0, MAX_RECENT);
    });
  }, []);

  const selectRecentReport = useCallback((reportObj) => {
    if (!reportObj) return;
    setActiveReport(reportObj);
  }, []);

  const clearRecentReports = useCallback(() => {
    setRecentReports([]);
    try {
      window.localStorage.removeItem(STORAGE_KEY);
    } catch {
      // Ignore storage errors
    }
  }, []);

  return (
    <AppContext.Provider
      value={{
        recentReports,
        activeReport,
        setActiveReport,
        addRecentReport,
        selectRecentReport,
        clearRecentReports,
        advisorDrawerOpen,
        setAdvisorDrawerOpen,
      }}
    >
      {children}
    </AppContext.Provider>
  );
};

export const useApp = () => {
  const context = useContext(AppContext);
  if (!context) {
    throw new Error('useApp must be used within an AppProvider');
  }
  return context;
};

export default AppContext;
