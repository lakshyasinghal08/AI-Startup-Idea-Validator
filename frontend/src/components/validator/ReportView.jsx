import React from 'react';
import ReportWorkspace from '@/components/validator/workspace/ReportWorkspace';

/**
 * Compatibility wrapper delegating to the decomposed ReportWorkspace architecture.
 */
export const ReportView = ({ report, onReset }) => {
  return <ReportWorkspace report={report} onReset={onReset} />;
};

export default ReportView;
