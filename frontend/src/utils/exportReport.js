/**
 * Client-side report serialization & export utilities.
 * Formats the structured validation dossier into clean Markdown for clipboard
 * copying or direct `.md` file download using only native browser APIs.
 */

const formatList = (items, prefix = '-') => {
  if (!Array.isArray(items) || items.length === 0) return `${prefix} Not specified`;
  return items.map((item) => `${prefix} ${typeof item === 'string' ? item : JSON.stringify(item)}`).join('\n');
};

export const generateMarkdownReport = (report) => {
  if (!report) return '';

  const title = report.title || 'Startup Validation Report';
  const overall = report.overall_validation_score ?? report.scores?.overall ?? 'N/A';
  const feasibility = report.scores?.feasibility ?? 'N/A';
  const demand = report.scores?.market_demand ?? 'N/A';
  const uniqueness = report.scores?.uniqueness ?? 'N/A';

  const market = report.market_analysis || report.market_potential || {};
  const comps = report.competitor_analysis?.direct_competitors || [];
  const swot = report.swot_analysis || report.swot || {};
  const recs = report.recommendations || [];
  const risks = report.risks || report.potential_risks || [];
  const opps = report.opportunities || report.business_opportunities || [];

  const compSection =
    comps.length > 0
      ? comps
          .map((c) => {
            if (typeof c === 'string') return `### ${c}`;
            const strengths = Array.isArray(c.strengths) ? c.strengths.join('; ') : 'N/A';
            const weaknesses = Array.isArray(c.weaknesses)
              ? c.weaknesses.join('; ')
              : c.vulnerability || 'N/A';
            return [
              `### ${c.name || 'Competitor'}`,
              `- **Position:** ${c.market_position || 'Market Player'}`,
              `- **Offering:** ${c.offering || 'N/A'}`,
              `- **Target Market:** ${c.target_market || 'N/A'}`,
              `- **Pricing:** ${c.pricing || 'Not available from current search results.'}`,
              `- **Strengths:** ${strengths}`,
              `- **Weaknesses:** ${weaknesses}`,
              `- **Source:** ${c.source || 'N/A'}`,
            ].join('\n');
          })
          .join('\n\n')
      : '- No direct competitors identified in current search evidence.';

  return [
    `# ${title} — Startup Validation Report`,
    '',
    `**Report ID:** \`${report.id || 'N/A'}\` | **Industry:** ${report.industry || 'N/A'} | **Business Model:** ${report.business_model || 'N/A'}`,
    '',
    '## Validation Scores',
    `- **Overall Score:** ${overall} / 100`,
    `- **Feasibility:** ${feasibility} / 100`,
    `- **Market Demand:** ${demand} / 100`,
    `- **Uniqueness:** ${uniqueness} / 100`,
    '',
    '## Executive Summary',
    report.executive_summary || report.summary || '',
    '',
    '## Overview & Problem-Solution Fit',
    `- **Startup Overview:** ${report.startup_overview || report.idea_overview || ''}`,
    `- **Problem Statement:** ${report.problem_statement || ''}`,
    `- **Proposed Solution:** ${report.proposed_solution || ''}`,
    `- **Target Customers:** ${report.target_customers || ''}`,
    '',
    '## Market Analysis',
    report.market_research || '',
    '',
    `- **TAM:** ${market.tam || 'N/A'}`,
    `- **SAM:** ${market.sam || 'N/A'}`,
    `- **SOM:** ${market.som || 'N/A'}`,
    `- **CAGR:** ${market.cagr || 'N/A'}`,
    '',
    '### Key Market Trends',
    formatList(report.market_trends || market.trends || []),
    '',
    '## Competitor Analysis',
    compSection,
    '',
    `**Market Gap:** ${report.competitor_analysis?.market_gap || 'N/A'}`,
    '',
    '### Defensive Moats',
    formatList(report.competitor_analysis?.defensive_moats || []),
    '',
    '## SWOT Analysis',
    '### Strengths',
    formatList(swot.strengths || []),
    '',
    '### Weaknesses',
    formatList(swot.weaknesses || []),
    '',
    '### Opportunities',
    formatList(swot.opportunities || []),
    '',
    '### Threats',
    formatList(swot.threats || []),
    '',
    '## Business Opportunities',
    formatList(opps),
    '',
    '## Risk Assessment',
    formatList(risks),
    '',
    '## Strategic Recommendations',
    formatList(recs, '1.'),
    '',
    '## Strategic Verdict & Final Conclusion',
    report.final_conclusion || '',
    '',
  ].join('\n');
};

export const downloadMarkdownFile = (report) => {
  const markdown = generateMarkdownReport(report);
  const slug = (report?.title || 'startup-validation')
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/(^-|-$)/g, '');

  const blob = new Blob([markdown], { type: 'text/markdown;charset=utf-8' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = `${slug || 'startup-validation'}-report.md`;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
};

export const copyReportToClipboard = async (report) => {
  const markdown = generateMarkdownReport(report);
  if (navigator.clipboard && navigator.clipboard.writeText) {
    await navigator.clipboard.writeText(markdown);
    return true;
  }
  // Fallback textarea copy for older browser contexts
  const textarea = document.createElement('textarea');
  textarea.value = markdown;
  textarea.style.position = 'fixed';
  textarea.style.opacity = '0';
  document.body.appendChild(textarea);
  textarea.select();
  const ok = document.execCommand('copy');
  document.body.removeChild(textarea);
  return ok;
};

export const printOrSaveAsPdf = (report) => {
  const prevTitle = document.title;
  const cleanName = (report?.title || 'Startup-Validation').replace(/[^\w\s-]/g, '').trim();
  document.title = `${cleanName || 'Startup-Validation'} - Validation Dossier`;
  window.print();
  setTimeout(() => {
    document.title = prevTitle;
  }, 500);
};
