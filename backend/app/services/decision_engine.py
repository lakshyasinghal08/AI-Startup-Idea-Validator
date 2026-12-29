"""
Strategic Decision Support & Consistency Engine
===============================================
Purpose:
    Synthesizes upstream multi-agent findings inside PipelineContext into:
      1. Executive Decision Summary (Go / Caution / Pivot memo)
      2. Ranked Decision Engine Recommendations (Evidence -> Reasoning -> Impact -> Risk -> Confidence -> Priority)
      3. 11-Dimension Qualitative Business Scorecard
      4. Investor Intelligence (VC diligence lens)
      5. Founder Execution Intelligence (pragmatic playbook & trade-offs)
      6. Cross-Agent Consistency Audit (contradiction detection & calibration)

Runs deterministically in <5ms with zero additional LLM or web search calls.
"""

import re
from typing import Any

from pydantic import BaseModel

from app.core.logging import logger
from app.schemas.idea_schema import (
    BusinessScorecardItem,
    ConsistencyIssue,
    ConsistencyReport,
    ExecutiveDecisionSummary,
    FounderPlaybookBrief,
    InvestorIntelligence,
    PrioritizedDecisionItem,
    StrategicDecisionBrief,
)
from app.utils.helpers import serialize_model
from app.utils.validation import assess_evidence_quality


def _extract_first_weeks(text: str) -> int | None:
    """Extract upper week count from timeline text like '6-8 weeks', 'Weeks 1-4', or '90 days'."""
    raw = str(text or "").lower()
    if "week" in raw:
        nums = [int(n) for n in re.findall(r"\d+", raw)]
        if nums:
            return max(nums)
    day_matches = re.findall(r"(\d+)\s*day", raw)
    if day_matches:
        try:
            return max(1, round(int(day_matches[-1]) / 7))
        except ValueError:
            return None
    return None


def _rating_label(tier: int) -> str:
    """Map 1..5 tier integer to qualitative rating label without false precision."""
    clamped = max(1, min(5, tier))
    return {
        5: "High",
        4: "Moderate-High",
        3: "Moderate",
        2: "Low-Moderate",
        1: "Low",
    }[clamped]


def _classify_buyer_tier(text: str) -> str:
    """Coarse buyer classification for cross-agent audience consistency checks."""
    low = str(text or "").lower()
    has_enterprise = any(
        kw in low
        for kw in ("enterprise", "ciso", "hospital", "fortune", "procurement", "soc2", "saml", "sso", "erp")
    )
    has_consumer = any(
        kw in low
        for kw in ("student", "college", "consumer", "creator", "individual", "freelancer", "household", "farmer")
    )
    if has_enterprise and not has_consumer:
        return "enterprise"
    if has_consumer and not has_enterprise:
        return "consumer"
    return "smb_mixed"


class StrategicDecisionEngine:
    """
    Deterministic strategic synthesizer turning multi-agent PipelineContext outputs
    into prioritized decisions, consistency audits, scorecards, and investor/founder memos.
    """

    @staticmethod
    def _run_consistency_checks(
        idea: dict[str, Any],
        market: dict[str, Any],
        competitor: dict[str, Any],
        swot: dict[str, Any],
        mvp_dict: dict[str, Any],
        gtm_dict: dict[str, Any],
        evidence_info: dict[str, Any],
    ) -> ConsistencyReport:
        """Detect and resolve cross-agent contradictions across Market, Competitor, SWOT, MVP, and GTM."""
        issues: list[ConsistencyIssue] = []

        # 1. Market Demand vs SWOT Opportunity Check
        try:
            demand_score = float(market.get("market_demand_score") or 75.0)
        except (TypeError, ValueError):
            demand_score = 75.0
        swot_opps = [o for o in (swot.get("opportunities") or []) if isinstance(o, str) and o.strip()]
        if demand_score >= 82.0 and not swot_opps:
            issues.append(
                ConsistencyIssue(
                    area="Market vs SWOT Opportunities",
                    severity="Moderate",
                    conflict_description=(
                        f"Market Analysis indicates strong demand ({demand_score:.0f}/100), "
                        "but SWOT Analysis returned no explicit external opportunities."
                    ),
                    resolution="Use top MarketAgent opportunities as primary strategic tailwinds until validated with buyers.",
                )
            )

        # 2. Intense Competition vs Differentiation / Moat Check
        comp_level = str(market.get("competition_level") or "Moderate").strip()
        moats = [m for m in (competitor.get("defensive_moats") or []) if isinstance(m, str) and m.strip()]
        direct_comps = competitor.get("direct_competitors") or []
        if comp_level.lower() in ("high", "intense") and len(moats) == 0:
            issues.append(
                ConsistencyIssue(
                    area="Competition Intensity vs Moats",
                    severity="High",
                    conflict_description=(
                        f"Market competition is rated '{comp_level}' with {len(direct_comps)} incumbent(s), "
                        "yet no concrete defensive moat was defined."
                    ),
                    resolution="Narrow MVP launch to a defensible vertical workflow wedge with proprietary feedback data before scaling acquisition.",
                )
            )

        # 3. MVP Scope vs GTM Target Buyer Alignment
        icp = gtm_dict.get("ideal_customer_profile") or {}
        icp_text = " ".join(
            str(x)
            for x in (
                icp.get("persona_name", ""),
                icp.get("demographics_and_role", ""),
                (gtm_dict.get("beachhead_market") or {}).get("statement", "")
                if isinstance(gtm_dict.get("beachhead_market"), dict)
                else gtm_dict.get("beachhead_market", ""),
            )
        )
        mvp_must_text = " ".join(
            f"{f.get('name', '')} {f.get('description', '')}"
            for f in (mvp_dict.get("must_have_features") or [])
            if isinstance(f, dict)
        )
        gtm_buyer = _classify_buyer_tier(icp_text)
        mvp_buyer = _classify_buyer_tier(mvp_must_text)
        if gtm_buyer != "smb_mixed" and mvp_buyer != "smb_mixed" and gtm_buyer != mvp_buyer:
            issues.append(
                ConsistencyIssue(
                    area="MVP Scope vs GTM Buyer Alignment",
                    severity="High",
                    conflict_description=(
                        f"MVP must-have scope skews '{mvp_buyer}' while Go-To-Market targets '{gtm_buyer}' buyers."
                    ),
                    resolution=(
                        "Re-align v1 feature complexity with the GTM beachhead buyer before writing code so sales motion and product onboarding match."
                    ),
                )
            )

        # 4. MVP Timeline vs GTM Launch Synchronization
        mvp_weeks = _extract_first_weeks(str(mvp_dict.get("estimated_mvp_timeline") or ""))
        launch_phases = gtm_dict.get("launch_plan") or []
        public_weeks: int | None = None
        if isinstance(launch_phases, list) and launch_phases:
            last_phase = launch_phases[-1] if isinstance(launch_phases[-1], dict) else {}
            public_weeks = _extract_first_weeks(str(last_phase.get("phase") or ""))
        if mvp_weeks and public_weeks and public_weeks < max(1, mvp_weeks - 2):
            issues.append(
                ConsistencyIssue(
                    area="MVP Build vs GTM Launch Timing",
                    severity="Moderate",
                    conflict_description=(
                        f"MVP timeline estimates ~{mvp_weeks} weeks while GTM launch plan targets completion in ~{public_weeks} weeks."
                    ),
                    resolution=f"Anchor GTM public rollout cleanly after Week {mvp_weeks} and use Weeks 1-{max(2, mvp_weeks // 2)} for waitlist & design-partner discovery.",
                )
            )

        # 5. Pricing Coherence Check (Idea Business Model vs GTM Pricing)
        idea_model = str(idea.get("business_model") or "").lower()
        pricing_block = gtm_dict.get("pricing_strategy") or {}
        gtm_model = str(pricing_block.get("model") or "").lower()
        if "b2b" in idea_model and "freemium" in gtm_model and "b2b" not in gtm_model and "pilot" not in gtm_model:
            issues.append(
                ConsistencyIssue(
                    area="Business Model vs Pricing Motion",
                    severity="Low",
                    conflict_description=(
                        f"Core concept specifies '{idea.get('business_model')}' whereas GTM emphasizes '{pricing_block.get('model')}'."
                    ),
                    resolution="Time-box free usage to a 14-day B2B team trial or paid pilot instead of perpetual individual free tiers.",
                )
            )

        # 6. High Market Opportunity vs Execution Feasibility / Elevated Risk Check
        must_haves = mvp_dict.get("must_have_features") or []
        high_effort_count = sum(
            1 for f in must_haves if isinstance(f, dict) and str(f.get("implementation_effort", "")).lower() == "high"
        )
        tech_risks = [r for r in (swot.get("technical_risks") or []) if isinstance(r, str) and r.strip()]
        reg_risks = [r for r in (swot.get("regulatory_risks") or []) if isinstance(r, str) and r.strip()]
        if demand_score >= 80.0 and (high_effort_count >= 2 or len(tech_risks) >= 2 or len(reg_risks) >= 2):
            issues.append(
                ConsistencyIssue(
                    area="Market Opportunity vs Execution Feasibility",
                    severity="Moderate",
                    conflict_description=(
                        f"Market opportunity scores high ({demand_score:.0f}/100), "
                        "but v1 execution faces elevated technical complexity or regulatory friction."
                    ),
                    resolution="De-risk feasibility first using a narrow concierge/smoke-test pilot before building complex integrations or regulated workflows.",
                )
            )

        # 7. Evidence Coverage Calibration
        if evidence_info.get("confidence_level") == "Limited":
            issues.append(
                ConsistencyIssue(
                    area="Evidence Coverage Calibration",
                    severity="Moderate",
                    conflict_description=(
                        f"Live web search returned limited distinct sources ({evidence_info.get('unique_domain_count', 0)} domain(s))."
                    ),
                    resolution="Treat market sizing and competitor pricing assumptions as directional and run 10-15 customer interviews before scaling build spend.",
                )
            )

        summary = (
            "All agent outputs align consistently across market demand, competitor positioning, MVP scope, and GTM rollout."
            if not issues
            else f"Detected {len(issues)} cross-stage alignment note(s) and calibrated recommendations accordingly."
        )
        return ConsistencyReport(
            is_consistent=len(issues) == 0,
            conflicts_detected=len(issues),
            issues=issues,
            summary=summary,
        )

    @staticmethod
    def _build_scorecard(
        idea: dict[str, Any],
        market: dict[str, Any],
        competitor: dict[str, Any],
        swot: dict[str, Any],
        mvp_dict: dict[str, Any],
        gtm_dict: dict[str, Any],
        evidence_info: dict[str, Any],
    ) -> list[BusinessScorecardItem]:
        """Generate 11 qualitative strategic scorecard ratings grounded in evidence."""
        try:
            demand_val = float(market.get("market_demand_score") or 78.0)
        except (TypeError, ValueError):
            demand_val = 78.0

        comp_level = str(market.get("competition_level") or "Moderate").strip().lower()
        maturity = str(market.get("market_maturity") or "Growing").strip().lower()
        direct_comps = competitor.get("direct_competitors") or []
        moats = competitor.get("defensive_moats") or []
        has_gap = bool(competitor.get("market_gap") or competitor.get("market_gaps"))
        must_haves = mvp_dict.get("must_have_features") or []
        tech_risks = swot.get("technical_risks") or []
        reg_risks = swot.get("regulatory_risks") or []
        barriers = market.get("entry_barriers") or []

        # Tier helper calculations (strictly qualitative 1..5 tiers)
        opp_tier = 5 if demand_val >= 84 and has_gap else 4 if demand_val >= 72 else 3
        mkt_tier = 5 if demand_val >= 85 and "growing" in maturity else 4 if demand_val >= 72 else 3
        comp_intensity_tier = (
            5 if comp_level == "intense"
            else 4 if comp_level == "high" or len(direct_comps) >= 4
            else 3 if comp_level == "moderate" or len(direct_comps) >= 2
            else 2
        )
        high_effort_count = sum(
            1 for f in must_haves if isinstance(f, dict) and str(f.get("implementation_effort", "")).lower() == "high"
        )
        exec_complexity_tier = 4 if (high_effort_count >= 2 or len(reg_risks) >= 2 or len(tech_risks) >= 3) else 3 if (high_effort_count == 1 or tech_risks) else 2
        diff_tier = 4 if (has_gap and len(moats) >= 2) else 3 if (has_gap or moats) else 2
        innovation_tier = 4 if ("ai" in str(idea.get("proposed_solution", "")).lower() and has_gap) else 3

        biz_model = str(idea.get("business_model") or "").lower()
        scale_tier = 5 if ("saas" in biz_model or "subscription" in biz_model or "marketplace" in biz_model) and exec_complexity_tier <= 3 else 4 if ("saas" in biz_model or "api" in biz_model) else 3
        gtm_ready_tier = 4 if (gtm_dict.get("first_100_customers_strategy") and gtm_dict.get("customer_acquisition_channels")) else 3 if gtm_dict else 2
        mvp_ready_tier = 4 if (must_haves and mvp_dict.get("success_criteria")) else 3 if mvp_dict else 2
        invest_tier = 4 if (opp_tier >= 4 and diff_tier >= 4 and scale_tier >= 4 and evidence_info["confidence_level"] != "Limited") else 3 if opp_tier >= 3 and diff_tier >= 3 else 2
        risk_tier = 4 if (exec_complexity_tier >= 4 or comp_intensity_tier >= 4 or evidence_info["confidence_level"] == "Limited") else 3

        industry = str(idea.get("industry") or "the target sector")
        market_gap = str(competitor.get("market_gap") or "identified incumbent blind spots")
        pricing_info = str((gtm_dict.get("pricing_strategy") or {}).get("model") or idea.get("business_model") or "subscription model")

        return [
            BusinessScorecardItem(
                dimension="Opportunity Score",
                rating=_rating_label(opp_tier),
                tier_level=opp_tier,
                explanation=f"Anchored by {industry} demand signals and an open competitive wedge ({market_gap[:110]}).",
            ),
            BusinessScorecardItem(
                dimension="Market Attractiveness",
                rating=_rating_label(mkt_tier),
                tier_level=mkt_tier,
                explanation=f"Category maturity is '{maturity.title()}' with growth signals ({market.get('cagr') or market.get('growth_rate') or 'qualitative expansion'}).",
            ),
            BusinessScorecardItem(
                dimension="Competition Intensity",
                rating=_rating_label(comp_intensity_tier),
                tier_level=comp_intensity_tier,
                explanation=f"{len(direct_comps)} verified direct competitor(s) tracked; market rivalry assesses as '{comp_level.title()}'.",
            ),
            BusinessScorecardItem(
                dimension="Execution Complexity",
                rating=_rating_label(exec_complexity_tier),
                tier_level=exec_complexity_tier,
                explanation=f"Reflects {len(must_haves)} v1 core feature(s), {len(tech_risks)} technical risk(s), and {len(reg_risks)} compliance constraint(s).",
            ),
            BusinessScorecardItem(
                dimension="Innovation",
                rating=_rating_label(innovation_tier),
                tier_level=innovation_tier,
                explanation="Evaluates workflow automation depth relative to legacy manual processes and horizontal tools.",
            ),
            BusinessScorecardItem(
                dimension="Differentiation",
                rating=_rating_label(diff_tier),
                tier_level=diff_tier,
                explanation=f"Built around {len(moats)} venture-specific moat(s) contrasting directly against incumbent trade-offs.",
            ),
            BusinessScorecardItem(
                dimension="Scalability",
                rating=_rating_label(scale_tier),
                tier_level=scale_tier,
                explanation=f"Leverages {pricing_info} delivery dynamics with repeatable software/workflow margin leverage.",
            ),
            BusinessScorecardItem(
                dimension="Investment Readiness",
                rating=_rating_label(invest_tier),
                tier_level=invest_tier,
                explanation=f"Combines '{evidence_info['confidence_level']}' external evidence depth with moat defensibility and pilot economics.",
            ),
            BusinessScorecardItem(
                dimension="Go-To-Market Readiness",
                rating=_rating_label(gtm_ready_tier),
                tier_level=gtm_ready_tier,
                explanation="Evaluates clarity of beachhead buyer, capital-efficient channels, and first-100-customers playbook.",
            ),
            BusinessScorecardItem(
                dimension="Launch Readiness",
                rating=_rating_label(mvp_ready_tier),
                tier_level=mvp_ready_tier,
                explanation=f"Backed by scoped MVP v1 loop ({mvp_dict.get('estimated_mvp_timeline') or '6-8 weeks'}) and empirical go/no-go metrics.",
            ),
            BusinessScorecardItem(
                dimension="Risk Level",
                rating=_rating_label(risk_tier),
                tier_level=risk_tier,
                explanation=f"Driven by {len(barriers)} entry barrier(s), incumbent bundling threats, and early validation uncertainty.",
            ),
        ]

    @staticmethod
    def _build_prioritized_decisions(
        idea: dict[str, Any],
        market: dict[str, Any],
        competitor: dict[str, Any],
        swot: dict[str, Any],
        mvp_dict: dict[str, Any],
        gtm_dict: dict[str, Any],
        evidence_info: dict[str, Any],
    ) -> list[PrioritizedDecisionItem]:
        """Construct ranked decisions carrying explicit Evidence -> Reasoning -> Recommendation -> Impact -> Risk -> Confidence -> Priority."""
        decisions: list[PrioritizedDecisionItem] = []
        conf = evidence_info.get("confidence_level", "Moderate")
        top_threat = (swot.get("threats") or ["Incumbent feature bundling or pricing pressure"])[0]
        top_mitigation = (swot.get("risk_mitigation_recommendations") or ["Validate core workflow ROI via narrow cohort pilots"])[0]
        market_gap = str(competitor.get("market_gap") or idea.get("value_proposition") or "Underserved buyer workflow gap")
        mvp_timeline = str(mvp_dict.get("estimated_mvp_timeline") or "4-6 weeks")
        must_haves = mvp_dict.get("must_have_features") or []
        first_feat = must_haves[0] if must_haves and isinstance(must_haves[0], dict) else {}

        # Rank 1 (P0): Core MVP Loop Validation
        decisions.append(
            PrioritizedDecisionItem(
                rank=1,
                priority="P0 Critical",
                recommendation=f"Ship lean v1 centered on '{first_feat.get('name') or 'Core Problem Workflow'}' and validate retention before building secondary modules.",
                evidence=str(first_feat.get("reasoning") or f"Root pain ({idea.get('problem_statement', '')[:120]}) paired with gap: {market_gap[:120]}"),
                reasoning="Sequencing the highest-impact core loop first proves willingness-to-use and eliminates premature engineering waste.",
                business_impact="Accelerates time-to-first-feedback by avoiding multi-quarter feature bloat.",
                risk="Users may reject workflow output if quality or onboarding calibration falls short in v1.",
                confidence=conf,
                implementation_order=1,
                technical_complexity=str(first_feat.get("implementation_effort") or "Medium"),
                expected_roi="High (fastest validation per engineering hour)",
                time_to_build=mvp_timeline,
            )
        )

        # Rank 2 (P0): Beachhead Acquisition Wedge
        beachhead = (gtm_dict.get("beachhead_market") or {}).get("statement") if isinstance(gtm_dict.get("beachhead_market"), dict) else ""
        channels = gtm_dict.get("customer_acquisition_channels") or []
        ch_first = channels[0] if channels and isinstance(channels[0], dict) else {}
        decisions.append(
            PrioritizedDecisionItem(
                rank=2,
                priority="P0 Critical",
                recommendation=f"Focus first 100 customer onboarding exclusively on {beachhead or idea.get('target_customers', 'beachhead buyers')} via {ch_first.get('channel') or 'direct founder-led outreach'}.",
                evidence=str(ch_first.get("reasoning") or f"Targets high-urgency buyers ({idea.get('target_customers', '')[:100]}) with low paid-ad dependency."),
                reasoning="Narrow beachhead concentration maximizes word-of-mouth referrals and protects pre-seed runway against paid CAC inflation.",
                business_impact="Generates verifiable pilot case studies and fast conversion feedback without ad burn.",
                risk="Over-narrow segment could saturate quickly if expansion tier is not queued after pilot milestone.",
                confidence="High" if beachhead and ch_first else conf,
                implementation_order=2,
                technical_complexity="Low",
                expected_roi="High (low-CAC direct conversion)",
                time_to_build="Weeks 1-3 (parallel to build)",
            )
        )

        # Rank 3 (P1): Competitive Positioning & Pricing Anchor
        pricing_strat = gtm_dict.get("pricing_strategy") or {}
        tiers = pricing_strat.get("recommended_tiers") or []
        direct_comps = competitor.get("direct_competitors") or []
        comp_anchor = (
            f"{direct_comps[0].get('name', 'Incumbent')} ({direct_comps[0].get('pricing', 'premium tier')})"
            if direct_comps and isinstance(direct_comps[0], dict)
            else "incumbent pricing"
        )
        decisions.append(
            PrioritizedDecisionItem(
                rank=3,
                priority="P1 High",
                recommendation=f"Anchor initial monetization on '{pricing_strat.get('model') or idea.get('business_model', 'Tiered SaaS')}' ({tiers[0] if tiers else 'entry pilot tier'}) to undercut incumbent friction.",
                evidence=f"Competitor benchmark against {comp_anchor}; pricing rationale: {str(pricing_strat.get('reasoning') or market_gap)[:130]}.",
                reasoning="Explicit value-to-price contrast converts underserved buyers frustrated by incumbent complexity or cost.",
                business_impact="Validates real willingness-to-pay early and establishes gross-margin baseline.",
                risk="Early price floor too low could constrain CAC payback once scaling beyond organic channels.",
                confidence="Moderate" if direct_comps else "Low",
                implementation_order=3,
                technical_complexity="Low",
                expected_roi="High (direct revenue & payback clarity)",
                time_to_build="1-2 weeks",
            )
        )

        # Rank 4 (P1): Strategic Risk & Threat Mitigation
        decisions.append(
            PrioritizedDecisionItem(
                rank=4,
                priority="P1 High",
                recommendation=f"Execute top risk safeguard immediately: {top_mitigation}",
                evidence=f"Addresses upstream SWOT threat ('{top_threat[:110]}') and market hurdles ({'; '.join((market.get('challenges') or [])[:2])[:100]}).",
                reasoning="Resolving structural adoption or compliance hurdles before public launch avoids stalled enterprise/user pilots.",
                business_impact="Protects retention and builds early buyer trust against capitalized incumbents.",
                risk="Delaying this safeguard leaves the venture exposed once competitors react.",
                confidence="Moderate-High" if swot else conf,
                implementation_order=4,
                technical_complexity="Medium",
                expected_roi="Moderate-High (downside risk reduction)",
                time_to_build="2-4 weeks",
            )
        )

        return decisions

    @staticmethod
    def _build_investor_and_founder_briefs(
        idea: dict[str, Any],
        market: dict[str, Any],
        competitor: dict[str, Any],
        swot: dict[str, Any],
        mvp_dict: dict[str, Any],
        gtm_dict: dict[str, Any],
        consistency: ConsistencyReport,
        evidence_info: dict[str, Any],
    ) -> tuple[InvestorIntelligence, FounderPlaybookBrief]:
        """Construct dedicated VC diligence and pragmatic founder execution summaries."""
        industry = str(idea.get("industry") or "target market")
        customers = str(idea.get("target_customers") or "target customers")
        biz_model = str(idea.get("business_model") or "SaaS subscription")
        moats = competitor.get("defensive_moats") or []
        barriers = market.get("entry_barriers") or []
        comp_level = str(market.get("competition_level") or "Moderate")
        growth = str(market.get("cagr") or market.get("growth_rate") or "qualitative category expansion")
        must_haves = mvp_dict.get("must_have_features") or []
        wont_haves = mvp_dict.get("wont_have_features") or []
        first100 = gtm_dict.get("first_100_customers_strategy") or []
        pricing = gtm_dict.get("pricing_strategy") or {}

        investor = InvestorIntelligence(
            investment_readiness=(
                f"{'Seed-explorable concept' if evidence_info['confidence_level'] == 'High' else 'Pre-seed hypothesis requiring live customer validation'} "
                f"grounded across {evidence_info['unique_domain_count']} domain(s) with {consistency.conflicts_detected} consistency flag(s)."
            ),
            competitive_moat=(
                moats[0]
                if moats
                else f"No structural moat proven yet; defensibility must compound via longitudinal {industry} workflow data."
            ),
            scalability=f"{biz_model} economics support software margin expansion once onboarding automation is validated for {customers}.",
            defensibility=(
                f"Moderate defensibility dependent on workflow lock-in and overcoming entry barriers ({barriers[0] if barriers else 'incumbent distribution'})."
            ),
            market_timing=f"Market maturity is '{market.get('market_maturity', 'Growing')}' with demand trajectory: {growth}.",
            founder_execution_risk=(
                (swot.get("technical_risks") or swot.get("business_risks") or [f"Execution risk centers on distribution speed against {comp_level} competition."])[0]
            ),
            monetization_potential=(
                f"Anchored in {pricing.get('model') or biz_model}"
                + (f" ({'; '.join((pricing.get('recommended_tiers') or [])[:2])})" if pricing.get("recommended_tiers") else "")
                + "."
            ),
            capital_efficiency=(
                f"High capital efficiency when strictly deferring {len(wont_haves)} enterprise/heavy scope item(s) out of v1."
            ),
            growth_potential=(
                (swot.get("opportunities") or market.get("opportunities") or [f"Adjacent expansion across broader {industry} buyer segments after beachhead proof."])[0]
            ),
            funding_attractiveness=(
                f"Compelling to early-stage investors once initial pilot retention ({(mvp_dict.get('success_criteria') or [{}])[0].get('criterion', 'pilot conversion target') if isinstance((mvp_dict.get('success_criteria') or [None])[0], dict) else 'pilot conversion'}) proves real pull."
            ),
        )

        icp = gtm_dict.get("ideal_customer_profile") or {}
        first_cust = (
            f"{icp.get('persona_name', customers)}: {icp.get('demographics_and_role', 'early adopters experiencing acute workflow friction')}"
            if isinstance(icp, dict)
            else customers
        )
        first_step = first100[0] if first100 and isinstance(first100[0], dict) else {}
        channels = gtm_dict.get("customer_acquisition_channels") or []
        ch_name = channels[0].get("channel", "direct founder outreach") if channels and isinstance(channels[0], dict) else "direct founder outreach"
        top_must_names = [f.get("name", "") for f in must_haves[:3] if isinstance(f, dict) and f.get("name")]

        biggest_risks = [
            r
            for r in (
                (swot.get("business_risks") or [])[:1]
                + (swot.get("market_risks") or [])[:1]
                + (swot.get("technical_risks") or [])[:1]
            )
            if isinstance(r, str) and r.strip()
        ] or ["Unvalidated willingness to pay before product build."]

        leverage_actions = [
            f"Validate pain & price anchor via 10-15 problem interviews with {customers} before writing non-core code.",
            f"Build only the core MVP loop ({', '.join(top_must_names) or 'core feature'}) in {mvp_dict.get('estimated_mvp_timeline') or '4-6 weeks'}.",
            str(first_step.get("execution_tactic") or f"Onboard first 10 design partners manually through {ch_name}."),
        ]

        tradeoffs = [
            f"Speed vs Enterprise Depth: Defer '{wont_haves[0].get('name', 'heavy enterprise features')}' to ship weeks faster."
            if wont_haves and isinstance(wont_haves[0], dict)
            else "Speed vs Completeness: Ship narrow manual/concierge workflows before automating edge cases.",
            f"Direct Founder Sales vs Paid Ads: Prioritize low-CAC {ch_name} over paid acquisition until retention stabilizes.",
        ]

        founder = FounderPlaybookBrief(
            first_customer=first_cust,
            fastest_validation=(
                f"Run concierge/prototype sessions with 5-10 {customers} testing '{top_must_names[0] if top_must_names else 'the core workflow'}' against current alternatives."
            ),
            lowest_cost_mvp=(
                f"Focus strictly on {', '.join(top_must_names) or '1-2 Must Have features'} within {mvp_dict.get('estimated_mvp_timeline') or '6 weeks'}."
            ),
            early_traction=str(first_step.get("execution_tactic") or f"Acquire initial active cohort through {ch_name} using founder-led onboarding."),
            early_revenue=(
                f"Convert pilot users onto {pricing.get('model') or biz_model} once core time-saving/ROI threshold is demonstrated."
            ),
            execution_roadmap=" -> ".join(
                f"{p.get('phase', 'Phase')}: {p.get('focus', '')}"
                for p in (mvp_dict.get("recommended_development_priority") or [])[:3]
                if isinstance(p, dict)
            ) or f"Weeks 1-4: Build Core MVP -> Weeks 5-8: Beta Pilot & {pricing.get('model') or 'Paid'} Conversion.",
            biggest_startup_risks=biggest_risks[:3],
            highest_leverage_actions=leverage_actions,
            decision_tradeoffs=tradeoffs,
        )
        return investor, founder

    def synthesize(
        self,
        consolidated_idea: dict[str, Any],
        search_results: list[dict[str, Any]] | None = None,
        market_data: dict[str, Any] | None = None,
        competitor_data: dict[str, Any] | None = None,
        swot_data: dict[str, Any] | None = None,
        mvp_data: BaseModel | dict[str, Any] | None = None,
        gtm_data: BaseModel | dict[str, Any] | None = None,
    ) -> StrategicDecisionBrief:
        """
        Produce the unified Strategic Decision Brief across all completed agent outputs.
        """
        idea = consolidated_idea if isinstance(consolidated_idea, dict) else {}
        market = market_data if isinstance(market_data, dict) else {}
        competitor = competitor_data if isinstance(competitor_data, dict) else {}
        swot = swot_data if isinstance(swot_data, dict) else {}
        mvp_raw = serialize_model(mvp_data)
        mvp_dict = mvp_raw if isinstance(mvp_raw, dict) else {}
        gtm_raw = serialize_model(gtm_data)
        gtm_dict = gtm_raw if isinstance(gtm_raw, dict) else {}

        evidence_info = assess_evidence_quality(search_results, market, competitor)
        consistency = self._run_consistency_checks(
            idea, market, competitor, swot, mvp_dict, gtm_dict, evidence_info
        )
        scorecard = self._build_scorecard(
            idea, market, competitor, swot, mvp_dict, gtm_dict, evidence_info
        )
        prioritized = self._build_prioritized_decisions(
            idea, market, competitor, swot, mvp_dict, gtm_dict, evidence_info
        )
        investor, founder = self._build_investor_and_founder_briefs(
            idea, market, competitor, swot, mvp_dict, gtm_dict, consistency, evidence_info
        )

        # Calibrate strategic Verdict across ALL 7 factors:
        # Market attractiveness, Competition, Differentiation, Execution complexity,
        # MVP feasibility (Launch Readiness), Risk, and Evidence confidence.
        by_dim = {item.dimension: item.tier_level for item in scorecard}
        opp_tier = by_dim.get("Opportunity Score", 3)
        comp_tier = by_dim.get("Competition Intensity", 3)
        diff_tier = by_dim.get("Differentiation", 3)
        exec_complexity_tier = by_dim.get("Execution Complexity", 3)
        mvp_tier = by_dim.get("Launch Readiness", 3)
        risk_tier = by_dim.get("Risk Level", 3)
        high_conflicts = sum(1 for iss in consistency.issues if iss.severity == "High")

        severe_risk_squeeze = (
            exec_complexity_tier >= 4 and comp_tier >= 4 and diff_tier <= 3 and mvp_tier <= 3
        )
        name = str(idea.get("startup_name") or "This venture")
        industry = str(idea.get("industry") or "its target sector")
        ev_domains = evidence_info.get("unique_domain_count", 0)
        ev_conf = evidence_info.get("confidence_level", "Moderate")
        moat_hint = (competitor.get("defensive_moats") or ["defensible workflow wedge"])[0]
        gap_hint = str(competitor.get("market_gap") or "incumbent workflow friction")
        mvp_timeline = str(mvp_dict.get("estimated_mvp_timeline") or "6 weeks")

        if high_conflicts > 0 or (opp_tier <= 2 and diff_tier <= 2) or severe_risk_squeeze:
            verdict = "Pivot / Refine Scope"
            why_prefix = "Why Pivot"
            pivot_triggers = [
                f"{high_conflicts} high-severity cross-stage alignment conflict(s)" if high_conflicts > 0 else "",
                f"elevated execution complexity ({exec_complexity_tier}/5) against {comp_tier}/5 competition" if severe_risk_squeeze else "",
                f"limited differentiation/opportunity leverage ({diff_tier}/5)" if (opp_tier <= 2 and diff_tier <= 2) else "",
            ]
            reason_core = "; ".join(t for t in pivot_triggers if t) or "unresolved buyer-MVP-moat friction"
            squeeze_tag = " (Modify idea / high execution risk)" if severe_risk_squeeze else ""
            rationale = (
                f"{verdict} — {why_prefix}{squeeze_tag}: {name} faces {reason_core} in {industry} "
                f"({ev_conf} evidence across {ev_domains} domain(s)). "
                f"Narrow v1 strictly around '{gap_hint[:110]}' and validate buyer commitment before scaling engineering spend."
            )
        elif (
            opp_tier >= 4
            and diff_tier >= 4
            and mvp_tier >= 4
            and exec_complexity_tier <= 3
            and risk_tier <= 3
            and ev_conf == "High"
            and consistency.is_consistent
        ):
            verdict = "Proceed"
            why_prefix = "Why Proceed"
            rationale = (
                f"{verdict} — {why_prefix}: {name} pairs strong opportunity ({opp_tier}/5) and differentiation ({diff_tier}/5) "
                f"with a {mvp_timeline} lean MVP ({mvp_tier}/5 launch readiness) anchored by '{moat_hint[:100]}'. "
                f"Backed by {ev_conf} evidence across {ev_domains} independent domain(s) with zero cross-stage contradictions — proceed to pilot build."
            )
        else:
            verdict = "Proceed with Caution"
            why_prefix = "Why Caution"
            caution_factors = [
                f"{ev_conf} web evidence ({ev_domains} domain(s))" if ev_conf != "High" else "",
                f"{consistency.conflicts_detected} alignment note(s) to resolve" if consistency.conflicts_detected > 0 else "",
                f"execution complexity ({exec_complexity_tier}/5) or competition ({comp_tier}/5)" if (exec_complexity_tier >= 4 or comp_tier >= 4) else "",
            ]
            caution_text = "; ".join(c for c in caution_factors if c) or f"early validation assumptions in {industry}"
            rationale = (
                f"{verdict} — {why_prefix}: {name} targets a real pain wedge ('{gap_hint[:100]}'), "
                f"yet readiness is tempered by {caution_text}. "
                f"Run targeted willingness-to-pay validation on a {mvp_timeline} core loop before committing full build capital."
            )

        top_opps = [
            o for o in ((swot.get("opportunities") or [])[:2] + (market.get("opportunities") or [])[:2])
            if isinstance(o, str) and o.strip()
        ][:3] or [str(competitor.get("market_gap") or "Exploit incumbent workflow gaps")]

        top_risks = [
            r for r in ((swot.get("threats") or [])[:1] + founder.biggest_startup_risks[:2])
            if isinstance(r, str) and r.strip()
        ][:3]

        first_criteria = mvp_dict.get("success_criteria") or []
        first_milestone = (
            f"Complete MVP v1 ({mvp_timeline}) and validate: "
            f"{first_criteria[0].get('criterion') if first_criteria and isinstance(first_criteria[0], dict) else 'repeat pilot usage with first 10 target buyers'}."
        )

        critical_assumptions = [
            f"Buyers ({idea.get('target_customers', 'ICP')}) feel urgent enough pain to switch from existing alternatives.",
            f"Target segment accepts {((gtm_dict.get('pricing_strategy') or {}).get('model') or idea.get('business_model') or 'the proposed pricing model')} without long procurement cycles.",
            f"Core solution quality reliably outperforms '{(competitor.get('direct_competitors') or [{}])[0].get('name', 'current substitutes') if competitor.get('direct_competitors') and isinstance(competitor['direct_competitors'][0], dict) else 'manual workflows'}'.",
        ]

        executive_decision = ExecutiveDecisionSummary(
            verdict=verdict,
            verdict_confidence=evidence_info["confidence_level"],
            should_proceed_rationale=rationale,
            top_opportunities=top_opps,
            top_risks=top_risks,
            top_three_priorities=[d.recommendation for d in prioritized[:3]],
            immediate_next_actions=founder.highest_leverage_actions[:3],
            recommended_first_milestone=first_milestone,
            critical_assumptions_to_validate=critical_assumptions,
        )

        logger.info(
            "[DecisionEngine] Synthesized Strategic Decision Brief (verdict='%s', conflicts=%d)",
            verdict,
            consistency.conflicts_detected,
        )

        return StrategicDecisionBrief(
            executive_decision=executive_decision,
            prioritized_decisions=prioritized,
            business_scorecard=scorecard,
            investor_intelligence=investor,
            founder_intelligence=founder,
            consistency_report=consistency,
        )


decision_engine = StrategicDecisionEngine()
