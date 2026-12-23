/**
 * Client-side report serialization & export utilities.
 * Formats the structured validation dossier into clean Markdown for clipboard
 * copying or direct `.md` file download using only native browser APIs.
 */

const formatList = (items, prefix = '-') => {
  if (!Array.isArray(items) || items.length === 0) return `${prefix} Not specified`;
  return items.map((item) => `${prefix} ${typeof item === 'string' ? item : JSON.stringify(item)}`).join('\n');
};

const formatMvpSection = (mvp) => {
  if (!mvp) return '';

  const lines = ['## MVP Feature Roadmap', ''];

  if (mvp.core_value_proposition) {
    lines.push(`**Core Value Proposition:** ${mvp.core_value_proposition}`);
  }
  if (mvp.estimated_mvp_timeline) {
    lines.push(`**Estimated Timeline:** ${mvp.estimated_mvp_timeline}`);
  }
  lines.push('');

  const buckets = [
    ['Must Have Features', mvp.must_have_features],
    ['Should Have Features', mvp.should_have_features],
    ['Could Have Features', mvp.could_have_features],
    ["Won't Have Features (Deferred)", mvp.wont_have_features],
  ];

  buckets.forEach(([label, list]) => {
    if (Array.isArray(list) && list.length > 0) {
      lines.push(`### ${label}`);
      list.forEach((f) => {
        lines.push(`- **${f.name}** (${f.implementation_effort || 'Medium'} effort): ${f.description || ''} — *${f.reasoning || ''}*`);
      });
      lines.push('');
    }
  });

  if (Array.isArray(mvp.recommended_development_priority) && mvp.recommended_development_priority.length > 0) {
    lines.push('### Recommended Build Order');
    mvp.recommended_development_priority.forEach((p) => {
      lines.push(`- **${p.phase}:** ${p.focus} — *${p.reasoning || ''}*`);
    });
    lines.push('');
  }

  if (Array.isArray(mvp.suggested_tech_stack) && mvp.suggested_tech_stack.length > 0) {
    lines.push('### Suggested Tech Stack');
    mvp.suggested_tech_stack.forEach((t) => {
      lines.push(`- **${t.layer}:** ${t.technology} — *${t.reasoning || ''}*`);
    });
    lines.push('');
  }

  if (Array.isArray(mvp.validation_metrics) && mvp.validation_metrics.length > 0) {
    lines.push('### Validation Metrics');
    mvp.validation_metrics.forEach((m) => {
      lines.push(`- **${m.metric}:** ${m.target} — *${m.reasoning || ''}*`);
    });
    lines.push('');
  }

  if (Array.isArray(mvp.success_criteria) && mvp.success_criteria.length > 0) {
    lines.push('### Success Criteria');
    mvp.success_criteria.forEach((c) => {
      lines.push(`- **${c.criterion}** — *${c.reasoning || ''}*`);
    });
    lines.push('');
  }

  return lines.join('\n');
};

const formatGtmSection = (gtm) => {
  if (!gtm) return '';

  const lines = ['## Go-To-Market Strategy', ''];

  if (gtm.executive_gtm_summary?.statement) {
    lines.push('### Executive GTM Summary');
    lines.push(gtm.executive_gtm_summary.statement);
    if (gtm.executive_gtm_summary.reasoning) {
      lines.push(`- **Reasoning:** ${gtm.executive_gtm_summary.reasoning}`);
    }
    lines.push('');
  }

  const icp = gtm.ideal_customer_profile;
  if (icp) {
    lines.push('### Ideal Customer Profile (ICP)');
    lines.push(`- **Persona:** ${icp.persona_name || 'N/A'}`);
    lines.push(`- **Demographics & Role:** ${icp.demographics_and_role || 'N/A'}`);
    if (Array.isArray(icp.core_pain_points) && icp.core_pain_points.length > 0) {
      lines.push(`- **Pain Points:** ${icp.core_pain_points.join('; ')}`);
    }
    if (Array.isArray(icp.buying_triggers) && icp.buying_triggers.length > 0) {
      lines.push(`- **Buying Triggers:** ${icp.buying_triggers.join('; ')}`);
    }
    if (icp.reasoning) lines.push(`- **Reasoning:** ${icp.reasoning}`);
    lines.push('');
  }

  if (gtm.beachhead_market?.statement) {
    lines.push(`### Beachhead Market`);
    lines.push(`${gtm.beachhead_market.statement} (${gtm.beachhead_market.reasoning || ''})`);
    lines.push('');
  }

  if (Array.isArray(gtm.customer_segments) && gtm.customer_segments.length > 0) {
    lines.push('### Customer Segments');
    gtm.customer_segments.forEach((seg) => {
      lines.push(`- **${seg.segment}** (${seg.priority || 'Primary'}): ${seg.reasoning || ''}`);
    });
    lines.push('');
  }

  if (gtm.positioning_statement?.statement) {
    lines.push('### Positioning Statement');
    lines.push(gtm.positioning_statement.statement);
    if (gtm.positioning_statement.reasoning) lines.push(`- **Reasoning:** ${gtm.positioning_statement.reasoning}`);
    lines.push('');
  }

  if (gtm.unique_selling_proposition?.statement) {
    lines.push('### Unique Selling Proposition (USP)');
    lines.push(gtm.unique_selling_proposition.statement);
    if (gtm.unique_selling_proposition.reasoning) lines.push(`- **Reasoning:** ${gtm.unique_selling_proposition.reasoning}`);
    lines.push('');
  }

  if (gtm.pricing_strategy) {
    lines.push('### Pricing Strategy');
    lines.push(`- **Model:** ${gtm.pricing_strategy.model || 'N/A'}`);
    if (Array.isArray(gtm.pricing_strategy.recommended_tiers) && gtm.pricing_strategy.recommended_tiers.length > 0) {
      lines.push(`- **Tiers:** ${gtm.pricing_strategy.recommended_tiers.join(' | ')}`);
    }
    if (gtm.pricing_strategy.reasoning) lines.push(`- **Reasoning:** ${gtm.pricing_strategy.reasoning}`);
    lines.push('');
  }

  if (Array.isArray(gtm.customer_acquisition_channels) && gtm.customer_acquisition_channels.length > 0) {
    lines.push('### Customer Acquisition Channels');
    gtm.customer_acquisition_channels.forEach((ch) => {
      lines.push(`- **${ch.channel}** (${ch.expected_cac_profile || 'Low CAC'}): ${ch.tactic} — *${ch.reasoning || ''}*`);
    });
    lines.push('');
  }

  if (Array.isArray(gtm.marketing_strategy) && gtm.marketing_strategy.length > 0) {
    lines.push('### Marketing Strategy');
    gtm.marketing_strategy.forEach((m) => {
      lines.push(`- **${m.pillar}:** ${m.description} — *${m.reasoning || ''}*`);
    });
    lines.push('');
  }

  if (Array.isArray(gtm.sales_strategy) && gtm.sales_strategy.length > 0) {
    lines.push('### Sales Strategy');
    gtm.sales_strategy.forEach((s) => {
      lines.push(`- **${s.pillar}:** ${s.description} — *${s.reasoning || ''}*`);
    });
    lines.push('');
  }

  if (Array.isArray(gtm.launch_plan) && gtm.launch_plan.length > 0) {
    lines.push('### Launch Roadmap');
    gtm.launch_plan.forEach((p) => {
      const objs = Array.isArray(p.objectives) ? p.objectives.join('; ') : '';
      const acts = Array.isArray(p.actions) ? p.actions.join('; ') : '';
      lines.push(`- **${p.phase}** | Objectives: ${objs} | Actions: ${acts} — *${p.reasoning || ''}*`);
    });
    lines.push('');
  }

  if (Array.isArray(gtm.first_100_customers_strategy) && gtm.first_100_customers_strategy.length > 0) {
    lines.push('### First 100 Customers Strategy');
    gtm.first_100_customers_strategy.forEach((step) => {
      lines.push(`- **${step.step}** (${step.target_channel}): ${step.execution_tactic} — *${step.reasoning || ''}*`);
    });
    lines.push('');
  }

  if (Array.isArray(gtm.growth_roadmap) && gtm.growth_roadmap.length > 0) {
    lines.push('### Growth Roadmap');
    gtm.growth_roadmap.forEach((g) => {
      lines.push(`- **${g.timeframe}:** ${g.milestone} — *${g.reasoning || ''}*`);
    });
    lines.push('');
  }

  if (Array.isArray(gtm.key_business_kpis) && gtm.key_business_kpis.length > 0) {
    lines.push('### Key Business KPIs');
    gtm.key_business_kpis.forEach((k) => {
      lines.push(`- **${k.kpi}:** ${k.target} — *${k.reasoning || ''}*`);
    });
    lines.push('');
  }

  if (Array.isArray(gtm.risks_during_launch) && gtm.risks_during_launch.length > 0) {
    lines.push('### Launch Risks & Mitigations');
    gtm.risks_during_launch.forEach((r) => {
      lines.push(`- **${r.risk}** | Mitigation: ${r.mitigation} — *${r.reasoning || ''}*`);
    });
    lines.push('');
  }

  if (Array.isArray(gtm.success_metrics) && gtm.success_metrics.length > 0) {
    lines.push('### Launch Success Metrics');
    gtm.success_metrics.forEach((m) => {
      lines.push(`- **${m.metric}:** ${m.threshold} — *${m.reasoning || ''}*`);
    });
    lines.push('');
  }

  return lines.join('\n');
};

const formatDecisionSection = (decision) => {
  if (!decision?.executive_decision) return '';
  const exec = decision.executive_decision;
  const lines = [
    '## Executive Decision Brief',
    `- **Verdict:** ${exec.verdict || 'N/A'} (${exec.verdict_confidence || 'Moderate'} Confidence)`,
    exec.should_proceed_rationale || '',
    '',
  ];

  if (Array.isArray(exec.top_three_priorities) && exec.top_three_priorities.length > 0) {
    lines.push('### Top 3 Priorities', formatList(exec.top_three_priorities, '1.'), '');
  }
  if (Array.isArray(exec.immediate_next_actions) && exec.immediate_next_actions.length > 0) {
    lines.push('### Immediate Next Actions', formatList(exec.immediate_next_actions), '');
  }
  if (exec.recommended_first_milestone) {
    lines.push(`**Recommended First Milestone:** ${exec.recommended_first_milestone}`, '');
  }
  if (Array.isArray(exec.critical_assumptions_to_validate) && exec.critical_assumptions_to_validate.length > 0) {
    lines.push('### Critical Assumptions to Validate', formatList(exec.critical_assumptions_to_validate), '');
  }
  if (Array.isArray(decision.business_scorecard) && decision.business_scorecard.length > 0) {
    lines.push('### Business Scorecard');
    decision.business_scorecard.forEach((s) => {
      lines.push(`- **${s.dimension}:** ${s.rating} — ${s.explanation}`);
    });
    lines.push('');
  }
  if (Array.isArray(decision.prioritized_decisions) && decision.prioritized_decisions.length > 0) {
    lines.push('### Prioritized Decision Matrix');
    decision.prioritized_decisions.forEach((d) => {
      lines.push(
        `- **#${d.rank} [${d.priority}] ${d.recommendation}** | Evidence: ${d.evidence} | Impact: ${d.business_impact} | Risk: ${d.risk} | Confidence: ${d.confidence}`
      );
    });
    lines.push('');
  }
  if (decision.consistency_report && Array.isArray(decision.consistency_report.issues) && decision.consistency_report.issues.length > 0) {
    lines.push('### Cross-Agent Consistency Notes');
    decision.consistency_report.issues.forEach((i) => {
      lines.push(`- **${i.area} (${i.severity}):** ${i.conflict_description} -> *Resolution:* ${i.resolution}`);
    });
    lines.push('');
  }
  return lines.join('\n');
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
  const rawGap =
    report.competitor_analysis?.market_gap ||
    (Array.isArray(report.competitor_analysis?.market_gaps) ? report.competitor_analysis.market_gaps[0] : '');
  const marketGapText =
    rawGap && typeof rawGap === 'object'
      ? rawGap.gap || rawGap.opportunity || rawGap.unmet_customer_need || 'N/A'
      : rawGap || 'N/A';
  const swot = report.swot_analysis || report.swot || {};
  const recs = report.recommendations || [];
  const risks = report.risks || report.potential_risks || [];
  const opps = report.opportunities || report.business_opportunities || [];
  const mvpSection = formatMvpSection(report.mvp_recommendations);
  const gtmSection = formatGtmSection(report.gtm_strategy);
  const advisorSection = report.advisor_context
    ? [
        '## Startup Advisor Session Context',
        `- **Session ID:** \`${report.id || 'N/A'}\``,
        `- **Grounded Sections Cached:** Startup Idea, Market Analysis, Competitor Analysis, SWOT Analysis${report.mvp_recommendations ? ', MVP Recommendations' : ''}${report.gtm_strategy ? ', Go-To-Market Strategy' : ''}`,
        report.advisor_context?.competitor_analysis?.market_gap
          ? `- **Primary Strategic Gap:** ${report.advisor_context.competitor_analysis.market_gap}`
          : null,
        '',
      ]
        .filter(Boolean)
        .join('\n')
    : '';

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

  const decision = report.strategic_decision;
  const execDecision = decision?.executive_decision;
  const verdict = execDecision?.verdict || (overall >= 80 ? 'Proceed' : 'Proceed with Caution');
  const confidence = execDecision?.verdict_confidence || market.evidence_confidence || 'Moderate';
  const generatedDate = new Date().toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  });

  const scorecardLines =
    Array.isArray(decision?.business_scorecard) && decision.business_scorecard.length > 0
      ? decision.business_scorecard.map((s) => `- **${s.dimension}:** ${s.rating} (${s.tier_level}/5) — ${s.explanation}`).join('\n')
      : `- **Overall Viability:** ${overall}/100 | Feasibility: ${feasibility}/100 | Demand: ${demand}/100 | Uniqueness: ${uniqueness}/100`;

  const priorityLines =
    Array.isArray(decision?.prioritized_decisions) && decision.prioritized_decisions.length > 0
      ? decision.prioritized_decisions
          .map(
            (d) =>
              `- **#${d.rank} [${d.priority}] ${d.recommendation}**\n  - Evidence: ${d.evidence}\n  - Business Impact: ${d.business_impact} | Difficulty: ${d.technical_complexity} | Time: ${d.time_to_build} | Risk: ${d.risk} | Confidence: ${d.confidence}`
          )
          .join('\n')
      : formatList(recs, '1.');

  const founder = decision?.founder_intelligence;
  const investor = decision?.investor_intelligence;
  const roadmapLines = [
    `- **Next 7 Days:** ${founder?.highest_leverage_actions?.[0] || execDecision?.immediate_next_actions?.[0] || 'Validate buyer pain and pricing sensitivity.'}`,
    `- **Next 30 Days:** ${founder?.fastest_validation || execDecision?.recommended_first_milestone || 'Build lean core loop and pilot with initial design partners.'}`,
    `- **Next 90 Days:** ${founder?.early_traction || 'Convert beta cohort to paid recurring customers and validate retention.'}`,
    `- **Future Growth:** ${investor?.growth_potential || opps[0] || 'Expand into adjacent buyer segments after unit economics hold.'}`,
  ].join('\n');

  const consistencyLines =
    Array.isArray(decision?.consistency_report?.issues) && decision.consistency_report.issues.length > 0
      ? [
          '### Cross-Agent Consistency Notes',
          ...decision.consistency_report.issues.map(
            (i) => `- **${i.area} (${i.severity}):** ${i.conflict_description} -> *Guidance:* ${i.resolution}`
          ),
          '',
        ].join('\n')
      : '';

  return [
    '# AI Startup Validator — Investor-Grade Strategy Dossier',
    '',
    '---',
    `### ${title}`,
    `- **Prepared By:** AI Startup Idea Validator (Multi-Agent Strategy Advisory)`,
    `- **Industry:** ${report.industry || 'N/A'} | **Business Model:** ${report.business_model || 'N/A'}`,
    `- **Report ID:** \`${report.id || 'N/A'}\` | **Date:** ${generatedDate} | **Version:** v1.0`,
    `- **Strategic Verdict:** **${verdict}** (${confidence} Confidence) | **Overall Index:** ${overall}/100`,
    '---',
    '',
    '## Table of Contents',
    '1. Executive Summary',
    '2. Startup Overview',
    '3. Opportunity Snapshot',
    '4. Market Analysis',
    '5. Competitor Intelligence',
    '6. SWOT Analysis',
    '7. Business Scorecard',
    '8. MVP Roadmap',
    '9. Go-To-Market Strategy',
    '10. Risks & Critical Assumptions',
    '11. Priority Action Plan',
    '12. Next 7-30-90 Day Roadmap',
    '13. Advisor Recommendations',
    '14. Final Verdict',
    '',
    '## 1. Executive Summary',
    execDecision?.should_proceed_rationale || report.executive_summary || report.summary || '',
    '',
    `- **Biggest Opportunity:** ${execDecision?.top_opportunities?.[0] || opps[0] || marketGapText}`,
    `- **Biggest Risk:** ${execDecision?.top_risks?.[0] || risks[0] || 'Execution risk'}`,
    `- **Market Attractiveness:** ${market.cagr || market.tam || `${demand}/100 demand signal`}`,
    `- **Recommended Next Action:** ${execDecision?.immediate_next_actions?.[0] || recs[0] || 'Validate with design partners'}`,
    '',
    '## 2. Startup Overview',
    `- **Venture Summary:** ${report.startup_overview || report.idea_overview || ''}`,
    `- **Problem Statement:** ${report.problem_statement || ''}`,
    `- **Proposed Solution:** ${report.proposed_solution || ''}`,
    `- **Target Customers:** ${report.target_customers || ''}`,
    '',
    '## 3. Opportunity Snapshot',
    investor?.investment_readiness ? `- **Investor Readiness:** ${investor.investment_readiness}` : `- **Viability:** ${overall}/100`,
    investor?.competitive_moat ? `- **Primary Moat:** ${investor.competitive_moat}` : null,
    founder?.first_customer ? `- **First Customer Target:** ${founder.first_customer}` : null,
    founder?.lowest_cost_mvp ? `- **Lowest-Cost MVP:** ${founder.lowest_cost_mvp}` : null,
    '',
    '## 4. Market Analysis',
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
    '## 5. Competitor Intelligence',
    compSection,
    '',
    `**Unaddressed Market Gap:** ${marketGapText}`,
    '',
    '### Defensive Moats',
    formatList(report.competitor_analysis?.defensive_moats || []),
    '',
    '## 6. SWOT Analysis',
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
    '## 7. Business Scorecard',
    scorecardLines,
    '',
    '## 8 & 9. Product MVP & Go-To-Market Strategy',
    ...(mvpSection ? [mvpSection] : ['*MVP Roadmap not generated.*']),
    ...(gtmSection ? [gtmSection] : ['*Go-To-Market Strategy not generated.*']),
    '## 10. Risks & Critical Assumptions',
    consistencyLines,
    '### Execution & Market Risks',
    formatList(risks),
    '',
    ...(execDecision?.critical_assumptions_to_validate?.length
      ? ['### Critical Assumptions to Validate First', formatList(execDecision.critical_assumptions_to_validate), '']
      : []),
    '## 11. Priority Action Plan',
    priorityLines,
    '',
    '## 12. Next 7-30-90 Day Roadmap',
    roadmapLines,
    '',
    '## 13. Advisor Recommendations',
    ...(advisorSection ? [advisorSection] : ['- Ask the Conversational Advisor interactive follow-up questions over this report.']),
    ...(report.strategic_decision ? [formatDecisionSection(report.strategic_decision)] : []),
    '## 14. Final Verdict',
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
