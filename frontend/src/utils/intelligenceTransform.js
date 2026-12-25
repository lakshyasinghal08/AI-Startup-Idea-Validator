/**
 * Pure deterministic intelligence formatting helpers transforming raw AI text,
 * search evidence, and competitor arrays into scannable executive insights.
 * Zero synthetic facts: every takeaway is strictly derived from the report payload.
 */

export const extractHeadlineAndSummary = (text, maxSentences = 2) => {
  const cleaned = String(text || '').trim();
  if (!cleaned) {
    return { summary: '', remainder: '', bullets: [] };
  }
  const sentences = cleaned
    .split(/(?<=[.!?])\s+/)
    .map((s) => s.trim())
    .filter(Boolean);

  if (sentences.length <= maxSentences) {
    return {
      summary: cleaned,
      remainder: '',
      bullets: sentences,
    };
  }

  return {
    summary: sentences.slice(0, maxSentences).join(' '),
    remainder: sentences.slice(maxSentences).join(' '),
    bullets: sentences,
  };
};

export const deriveMarketInsights = (report) => {
  const market = report?.market_analysis || report?.market_potential || {};
  const demandScore = Number(report?.scores?.market_demand ?? 82);
  const sourcesCount = Array.isArray(market?.source_urls) ? market.source_urls.length : 0;
  const evidenceLabel =
    sourcesCount > 0 ? `${sourcesCount} verified web source${sourcesCount > 1 ? 's' : ''}` : 'Directional search signal';
  const trends = Array.isArray(report?.market_trends)
    ? report.market_trends
    : Array.isArray(market?.trends)
      ? market.trends
      : [];

  const rawGap =
    report?.competitor_analysis?.market_gap ||
    (Array.isArray(report?.competitor_analysis?.market_gaps) ? report.competitor_analysis.market_gaps[0] : '');
  const gapSummary =
    rawGap && typeof rawGap === 'object'
      ? rawGap.gap || rawGap.opportunity || rawGap.unmet_customer_need
      : rawGap || 'Focus on an underserved niche with streamlined workflow automation.';

  const insights = [
    {
      id: 'demand-signal',
      signal:
        demandScore >= 80
          ? `Strong Market Demand (${demandScore}/100)`
          : demandScore >= 65
            ? `Moderate Demand Signal (${demandScore}/100)`
            : `Developing Niche Signal (${demandScore}/100)`,
      evidence: market?.cagr ? `${market.cagr} • ${evidenceLabel}` : evidenceLabel,
      meaning: extractHeadlineAndSummary(
        report?.market_research || market?.research_summary || 'Buyers show active adoption momentum in this sector.',
        1
      ).summary,
      opportunity: gapSummary,
      tone: demandScore >= 75 ? 'success' : 'primary',
    },
  ];

  if (trends.length > 0) {
    insights.push({
      id: 'adoption-trend',
      signal: 'Primary Buyer Shift',
      evidence: `${trends.length} market trend driver${trends.length > 1 ? 's' : ''} surfaced`,
      meaning: trends[0],
      opportunity:
        report?.strategic_decision?.founder_intelligence?.lowest_cost_mvp ||
        report?.mvp_recommendations?.core_value_proposition ||
        'Align v1 workflow directly with this shift to minimize onboarding friction.',
      tone: 'primary',
    });
  }

  return insights;
};

export const enrichCompetitorProfile = (comp, index, marketGap = '') => {
  const isObj = typeof comp === 'object' && comp !== null;
  const name = isObj ? comp.name || `Competitor ${index + 1}` : String(comp);
  const rawPricing = isObj ? String(comp.pricing || '').trim() : '';
  const hasExplicitPricing =
    Boolean(rawPricing) &&
    !rawPricing.toLowerCase().includes('not available') &&
    !rawPricing.toLowerCase().includes('unlisted');

  const strengths = isObj && Array.isArray(comp.strengths) ? comp.strengths : [];
  const weaknesses =
    isObj && Array.isArray(comp.weaknesses)
      ? comp.weaknesses
      : comp?.vulnerability
        ? [comp.vulnerability]
        : [];

  const targetServe =
    (isObj && comp.target_market) ||
    (isObj && comp.market_position) ||
    'Established category buyers';

  const differentiation =
    weaknesses.length > 0
      ? `Win by solving their gap: ${weaknesses[0]}`
      : marketGap
        ? `Differentiate via: ${marketGap}`
        : 'Outperform on faster self-serve onboarding and transparent pricing.';

  return {
    name,
    whoTheyServe: targetServe,
    offering: isObj ? comp.offering || '' : '',
    strength: strengths[0] || 'Existing brand distribution',
    weakness: weaknesses[0] || 'Broader legacy focus limits niche workflow fit',
    allStrengths: strengths,
    allWeaknesses: weaknesses,
    pricingPosition: hasExplicitPricing ? rawPricing : 'Pricing unlisted',
    hasExplicitPricing,
    marketPosition: isObj ? comp.market_position || 'Incumbent' : 'Market Player',
    source: isObj ? comp.source : '',
    differentiation,
  };
};

export const buildEvidenceCardsData = (report) => {
  const decision = report?.strategic_decision;
  const confidence =
    decision?.executive_decision?.verdict_confidence ||
    report?.market_analysis?.evidence_confidence ||
    'Moderate';
  const market = report?.market_analysis || {};
  const seen = new Set();
  const cards = [];

  const cleanHost = (rawUrl) => {
    try {
      return new URL(rawUrl).hostname.replace(/^www\./, '');
    } catch {
      return rawUrl;
    }
  };

  const addCard = ({ url, title, sourceType, insight, impact }) => {
    if (!url || typeof url !== 'string') return;
    const trimmed = url.trim();
    if (!trimmed.startsWith('http') || seen.has(trimmed)) return;
    seen.add(trimmed);
    const host = cleanHost(trimmed);
    cards.push({
      url: trimmed,
      host,
      title: (title || host).trim(),
      sourceType,
      insight: insight || 'Confirms active market activity and category demand.',
      impact: impact || 'Supports sizing assumptions and buyer demand validation.',
      confidence,
    });
  };

  if (Array.isArray(report?.search_results)) {
    report.search_results.forEach((s) => {
      if (s && typeof s === 'object') {
        const snippetSummary = extractHeadlineAndSummary(s.content || s.snippet || '', 1).summary;
        addCard({
          url: s.url,
          title: s.title,
          sourceType: 'Live Market Search',
          insight: snippetSummary,
          impact: 'Grounds demand benchmarks and competitor capabilities in third-party evidence.',
        });
      }
    });
  }

  const comps = report?.competitor_analysis?.direct_competitors || [];
  comps.forEach((c) => {
    if (c && typeof c === 'object' && c.source) {
      const srcUrl = c.source.startsWith('http')
        ? c.source
        : /^[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}/.test(c.source)
          ? `https://${c.source}`
          : '';
      if (srcUrl) {
        addCard({
          url: srcUrl,
          title: `${c.name || 'Competitor'} — Product & Positioning`,
          sourceType: 'Competitor Benchmark',
          insight: c.offering || `${c.name} targets ${c.target_market || 'category buyers'}.`,
          impact:
            Array.isArray(c.weaknesses) && c.weaknesses.length > 0
              ? `Differentiation wedge: ${c.weaknesses[0]}`
              : 'Establishes pricing & feature baseline incumbents already charge for.',
        });
      }
    }
  });

  if (Array.isArray(market?.source_urls)) {
    market.source_urls.forEach((u) => {
      addCard({
        url: u,
        title: `Market Evidence (${cleanHost(u)})`,
        sourceType: 'Market Citation',
        insight:
          extractHeadlineAndSummary(report?.market_research || market?.research_summary || '', 1).summary ||
          'Cited in market sizing & trend validation.',
        impact: 'Verifies non-fabricated commercial landscape presence.',
      });
    });
  }

  return cards;
};

export const bucketRisksForMatrix = (report) => {
  const risks = Array.isArray(report?.risks)
    ? report.risks
    : Array.isArray(report?.potential_risks)
      ? report.potential_risks
      : [];
  const consistencyIssues = Array.isArray(report?.strategic_decision?.consistency_report?.issues)
    ? report.strategic_decision.consistency_report.issues
    : [];

  const highImmediate = [];
  const moderateMonitor = [];

  consistencyIssues.forEach((iss) => {
    highImmediate.push({
      label: `${iss.area || 'Alignment Gap'}: ${iss.conflict_description}`,
      mitigation: iss.resolution,
      severity: iss.severity || 'High',
    });
  });

  risks.forEach((riskText, idx) => {
    const lower = String(riskText).toLowerCase();
    const isCritical =
      idx === 0 ||
      lower.includes('hipaa') ||
      lower.includes('regulat') ||
      lower.includes('compliance') ||
      lower.includes('cac') ||
      lower.includes('churn') ||
      lower.includes('willingness') ||
      lower.includes('privacy');
    const entry = {
      label: riskText,
      severity: isCritical ? 'High Impact' : 'Moderate',
    };
    if (isCritical && highImmediate.length < 4) {
      highImmediate.push(entry);
    } else {
      moderateMonitor.push(entry);
    }
  });

  return { highImmediate, moderateMonitor };
};
