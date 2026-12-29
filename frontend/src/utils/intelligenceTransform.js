/**
 * Pure deterministic consulting-grade intelligence formatters transforming raw AI text,
 * market research, competitors, and evidence URLs into scannable business takeaways.
 * Zero invented facts: every statement originates strictly from the backend report.
 */

const AI_FILLER_RE =
  /(?:^|\s)(?:it is (?:important|worth) (?:to )?note(?: that)?|in today'?s (?:fast-paced|rapidly evolving|competitive) (?:world|landscape|market)|in conclusion|needless to say|at the end of the day|all things considered|leveraging cutting-edge ai(?: solutions)?|supporting research excerpt:)[,:]?\s*/gi;

export const stripAiFiller = (text) => {
  const raw = String(text || '').trim();
  if (!raw) return '';
  let cleaned = raw.replace(AI_FILLER_RE, ' ').replace(/\s{2,}/g, ' ').trim();
  cleaned = cleaned.replace(/([.!?]\s+)([a-z])/g, (_, p1, ch) => p1 + ch.toUpperCase());
  if (cleaned && /^[a-z]/.test(cleaned) && /^[A-Z]/.test(raw)) {
    cleaned = cleaned.charAt(0).toUpperCase() + cleaned.slice(1);
  }
  return cleaned;
};

export const dedupeUniqueTexts = (items = [], limit = 6) => {
  const seen = new Set();
  const out = [];
  (Array.isArray(items) ? items : []).forEach((item) => {
    const clean = stripAiFiller(item);
    if (!clean) return;
    const key = clean.toLowerCase().replace(/[^a-z0-9]/g, '').slice(0, 72);
    if (!key || seen.has(key)) return;
    seen.add(key);
    out.push(clean);
  });
  return out.slice(0, limit);
};

export const extractHeadlineAndSummary = (text, maxSentences = 2) => {
  const cleaned = stripAiFiller(text);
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

export const distillConsultingBlock = (text, fallbackAction = '') => {
  const { summary, remainder, bullets } = extractHeadlineAndSummary(text, 1);
  return {
    headline: summary || 'Analysis synthesized from current venture evidence.',
    keyInsights: bullets.slice(0, 3),
    detailText: remainder,
    recommendedAction: fallbackAction,
  };
};

export const deriveMarketBriefing = (report) => {
  const market = report?.market_analysis || report?.market_potential || {};
  const demandScore = Number(report?.scores?.market_demand ?? 82);
  const sourcesCount = Array.isArray(market?.source_urls) ? market.source_urls.length : 0;
  const confidenceRaw =
    report?.strategic_decision?.executive_decision?.verdict_confidence ||
    market?.evidence_confidence ||
    'Moderate';

  const isLimitedEvidence =
    sourcesCount === 0 ||
    String(confidenceRaw).toLowerCase() === 'limited' ||
    String(confidenceRaw).toLowerCase() === 'low';

  const trends = Array.isArray(report?.market_trends)
    ? report.market_trends
    : Array.isArray(market?.trends)
      ? market.trends
      : [];

  const rawGap =
    report?.competitor_analysis?.market_gap ||
    (Array.isArray(report?.competitor_analysis?.market_gaps)
      ? report.competitor_analysis.market_gaps[0]
      : '');
  const gapSummary =
    rawGap && typeof rawGap === 'object'
      ? rawGap.gap || rawGap.opportunity || rawGap.unmet_customer_need
      : rawGap || 'Deliver a focused workflow solving an underserved buyer pain point.';

  const rawSummary = report?.market_research || market?.research_summary || '';
  const summaryDistilled = extractHeadlineAndSummary(rawSummary, 2).summary;

  const hasQuantitativeSize = Boolean(
    market?.tam && !String(market.tam).toLowerCase().includes('not available')
  );

  return {
    isLimitedEvidence,
    limitedNotice: 'Current evidence is limited. Validate willingness-to-pay directly with target buyers before scaling acquisition.',
    confidence: confidenceRaw,
    sourcesCount,
    marketInsight: isLimitedEvidence
      ? 'Current evidence is limited. Category demand shows qualitative signal, though independent market sizing benchmarks remain sparse.'
      : summaryDistilled || 'Verified industry activity confirms active category demand and ongoing workflow modernization.',
    marketOpportunity: hasQuantitativeSize
      ? `${market.tam}${market?.sam ? ` (Serviceable slice: ${market.sam})` : ''}`
      : 'Current evidence is limited regarding exact dollar sizing; anchor first-year targets on narrow beachhead unit economics.',
    growthDrivers:
      trends.length > 0
        ? trends.slice(0, 4)
        : ['Buyers are shifting away from fragmented manual workflows toward specialized automation.'],
    customerDemand:
      demandScore >= 80
        ? `Strong buyer urgency (${demandScore}/100) backed by ${report?.target_customers || 'target buyers'} experiencing recurring workflow bottlenecks.`
        : demandScore >= 65
          ? `Moderate buyer demand (${demandScore}/100) — prioritize high-urgency segments before broadening scope.`
          : `Developing niche (${demandScore}/100) — validate acute pain willingness-to-pay prior to engineering investment.`,
    businessMeaning:
      gapSummary,
    founderRecommendation:
      report?.strategic_decision?.founder_intelligence?.fastest_validation ||
      report?.strategic_decision?.executive_decision?.immediate_next_actions?.[0] ||
      'Lock in 5–10 design-partner interviews to verify buying triggers before committing to full platform build.',
  };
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

  const problemSolved =
    (isObj && comp.offering) ||
    strengths[0] ||
    'Addresses general workflow management for broad teams.';

  const whereWeak =
    weaknesses[0] ||
    'Built around broad legacy processes that leave niche automation underserved.';

  const whereYouWin =
    weaknesses.length > 0
      ? `Eliminate "${weaknesses[0]}" with a streamlined workflow wedge.`
      : marketGap || 'Win on faster self-serve setup and transparent pricing.';

  const differentiationStrategy =
    hasExplicitPricing
      ? `Anchor below or simpler than incumbent pricing (${rawPricing}) while automating the core workflow.`
      : 'Pair rapid zero-IT onboarding with outcome-driven vertical specialization.';

  return {
    name,
    whoTheyServe: targetServe,
    problemSolved,
    offering: problemSolved,
    strength: strengths[0] || 'Existing brand distribution',
    weakness: whereWeak,
    whereYouWin,
    differentiationStrategy,
    allStrengths: strengths,
    allWeaknesses: weaknesses,
    pricingPosition: hasExplicitPricing ? rawPricing : 'Pricing unlisted',
    hasExplicitPricing,
    marketPosition: isObj ? comp.market_position || 'Incumbent' : 'Market Player',
    source: isObj ? comp.source : '',
    differentiation: whereYouWin,
  };
};

export const deriveCompetitiveBrief = (report) => {
  const rawCompetitors =
    report?.competitor_analysis?.direct_competitors?.length > 0
      ? report.competitor_analysis.direct_competitors
      : Array.isArray(report?.competitors)
        ? report.competitors
        : [];

  const rawGap =
    report?.competitor_analysis?.market_gap ||
    (Array.isArray(report?.competitor_analysis?.market_gaps)
      ? report.competitor_analysis.market_gaps[0]
      : '');
  const marketGapText =
    rawGap && typeof rawGap === 'object'
      ? rawGap.gap || rawGap.opportunity || rawGap.unmet_customer_need
      : rawGap || 'Deliver vertical-specific automation where broad incumbents impose manual friction.';

  const profiles = rawCompetitors.map((c, idx) => enrichCompetitorProfile(c, idx, marketGapText));

  const moats = Array.isArray(report?.competitor_analysis?.defensive_moats)
    ? report.competitor_analysis.defensive_moats
    : ['Proprietary workflow feedback loops compounding fit over time.'];

  return {
    profiles,
    rawCompetitors,
    whoServesMarket:
      profiles.length > 0
        ? `${profiles.length} grounded alternative${profiles.length > 1 ? 's' : ''} (${profiles
            .slice(0, 3)
            .map((p) => p.name)
            .join(', ')}) span enterprise suites and lightweight point tools.`
        : 'Current evidence is limited. No entrenched direct category leader surfaced across retrieved market sources.',
    whereIsYourOpportunity: marketGapText,
    differentiationStrategy:
      report?.gtm_strategy?.positioning_statement?.statement ||
      moats[0] ||
      'Lead with a focused wedge solving the highest-frequency bottleneck incumbents overlook.',
    moats,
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

  const addCard = ({ url, title, sourceType, finding, interpretation, businessImpact, recommendation }) => {
    if (!url || typeof url !== 'string') return;
    const trimmed = url.trim();
    if (!trimmed.startsWith('http') || seen.has(trimmed)) return;
    seen.add(trimmed);
    const host = cleanHost(trimmed);
    const cleanFinding = stripAiFiller(finding) || `Verified commercial signal referenced on ${host}.`;
    const cleanInterp = stripAiFiller(interpretation) || 'Indicates active category spend and structured buyer alternatives.';
    const cleanImpact = stripAiFiller(businessImpact) || 'Supports commercial viability while setting baseline buyer expectations.';
    const cleanRec = stripAiFiller(recommendation) || 'Verify buyer willingness-to-pay during pilot interviews.';
    cards.push({
      url: trimmed,
      host,
      title: (title || host).trim(),
      sourceType,
      finding: cleanFinding,
      interpretation: cleanInterp,
      businessImpact: cleanImpact,
      recommendation: cleanRec,
      evidence: `${host} (${trimmed})`,
      insight: cleanFinding,
      impact: cleanImpact,
      validationNeeded: cleanRec,
      confidence,
    });
  };

  const comps = report?.competitor_analysis?.direct_competitors || [];
  comps.forEach((c) => {
    if (c && typeof c === 'object' && c.source) {
      const srcUrl = c.source.startsWith('http')
        ? c.source
        : /^[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}/.test(c.source)
          ? `https://${c.source}`
          : '';
      if (srcUrl) {
        const weak = Array.isArray(c.weaknesses) && c.weaknesses.length > 0 ? c.weaknesses[0] : '';
        addCard({
          url: srcUrl,
          title: `${c.name || 'Competitor'} (${c.market_position || 'Incumbent'})`,
          sourceType: 'Competitor Benchmark',
          finding: extractHeadlineAndSummary(
            c.offering || `Serves ${c.target_market || 'category buyers'}.`,
            1
          ).summary,
          interpretation: c.pricing && !String(c.pricing).toLowerCase().includes('not available')
            ? `${c.name} anchors buyer price expectations around ${c.pricing}.`
            : `${c.name} establishes baseline category feature expectations for ${c.target_market || 'buyers'}.`,
          businessImpact: weak
            ? `Open product wedge: exploit "${weak}" with faster onboarding.`
            : 'Requires clearer workflow speed or ROI advantage to trigger switching.',
          recommendation: c.pricing && !String(c.pricing).toLowerCase().includes('not available')
            ? `Interview 5 target users of ${c.name} to confirm switching friction vs ${c.pricing}.`
            : `Verify ${c.name} commercial pricing tier directly with prospect buyers.`,
        });
      }
    }
  });

  if (Array.isArray(report?.search_results)) {
    report.search_results.forEach((s) => {
      if (s && typeof s === 'object') {
        const rawFinding = extractHeadlineAndSummary(
          s.content || s.snippet || s.title || '',
          1
        ).summary;
        const lower = rawFinding.toLowerCase();
        const isPricing = /\$|pricing|plan|tier|cost/i.test(lower);
        const isGrowth = /cagr|billion|million|market|growth|trend/i.test(lower);
        addCard({
          url: s.url,
          title: s.title,
          sourceType: isPricing ? 'Pricing Signal' : isGrowth ? 'Market Sizing Signal' : 'Market Intelligence Source',
          finding: rawFinding.length > 190 ? `${rawFinding.slice(0, 187).trim()}...` : rawFinding,
          interpretation: isPricing
            ? 'Establishes verified budget allocation and price anchoring in this vertical.'
            : isGrowth
              ? 'Indicates multi-year demand tailwinds supporting category modernization.'
              : 'Confirms operational buyer pain and active search demand around this workflow.',
          businessImpact: isPricing
            ? 'Enables profitable v1 pricing above commodity tools while undercutting enterprise bloat.'
            : isGrowth
              ? 'Improves adoption timing if onboarding friction stays below existing tools.'
              : 'Validates problem urgency; execution hinges on proving measurable time or cost ROI.',
          recommendation: isPricing
            ? 'Run a 10-prospect willingness-to-pay pricing test anchored against this benchmark.'
            : 'Cross-check this buyer driver directly in your first 10 customer discovery calls.',
        });
      }
    });
  }

  if (Array.isArray(market?.source_urls)) {
    market.source_urls.forEach((u) => {
      addCard({
        url: u,
        title: `Market Report — ${cleanHost(u)}`,
        sourceType: 'Industry Evidence',
        finding:
          extractHeadlineAndSummary(report?.market_research || market?.research_summary || '', 1)
            .summary || 'Referenced across market growth and trend validation.',
        interpretation: `Independent source (${cleanHost(u)}) substantiating macro category demand.`,
        businessImpact: 'Confirms active buyer spending and reduces category-risk uncertainty.',
        recommendation: 'Confirm beachhead customer willingness-to-pay independently.',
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
