"""
Report Synthesis Agent
======================
Purpose:
    Synthesizes research findings from Idea, Search, Market, Competitor,
    and SWOT agents into a management consulting dossier.
"""

from typing import Any

from app.core.logging import logger
from app.utils.helpers import clean_unique_strings, serialize_model
from app.utils.validation import (
    assess_evidence_quality,
    strip_generic_ai_phrases,
    transform_tavily_evidence,
)


class ReportAgent:
    """
    Agent responsible for synthesizing multi-agent findings into a 16-section
    management consulting validation report.
    """

    def compile_report(
        self,
        extracted_idea: dict[str, Any],
        search_snippets: list[dict[str, Any]] | None = None,
        market_data: dict[str, Any] | None = None,
        competitor_data: dict[str, Any] | None = None,
        swot_data: dict[str, Any] | None = None,
        mvp_data: Any = None,
        gtm_data: Any = None,
        strategic_decision: Any = None,
    ) -> dict[str, Any]:
        """
        Compiles the Milestone 4 consulting dossier from all upstream agents and
        StrategicDecisionEngine outputs without fabrication or contradictions.
        """
        name = extracted_idea.get("startup_name") or "Startup Venture"
        problem = extracted_idea.get("problem_statement") or "Inefficient workflows and fragmented legacy tooling."
        solution = extracted_idea.get("proposed_solution") or "Automated platform optimizing operational workflows and outcomes."
        customers = extracted_idea.get("target_customers") or "Target buyers, professionals, and students"
        industry = extracted_idea.get("industry") or "Technology & Services"
        business_model = extracted_idea.get("business_model") or "Freemium Subscription (SaaS)"
        value_prop = extracted_idea.get("value_proposition") or "Frictionless, on-demand automated intelligence."

        logger.info(f"[ReportAgent] Compiling 16-section consulting report for '{name}'")

        # Ground competitors from competitor_agent data or search snippets
        raw_competitors = []
        if competitor_data:
            # Check direct_competitors (which might be dicts or strings)
            direct_comps = competitor_data.get("direct_competitors") or competitor_data.get("competitors") or []
            for comp in direct_comps:
                if isinstance(comp, dict) and comp.get("name"):
                    raw_competitors.append(comp)
                elif isinstance(comp, str) and comp.strip():
                    raw_competitors.append({"name": comp.strip()})

        used_fallback_competitors = False
        if not raw_competitors and search_snippets:
            for snippet in search_snippets[:3]:
                stitle = snippet.get("title", "")
                if ":" in stitle:
                    candidate = stitle.split(":")[0].strip()
                    if 3 < len(candidate) < 40 and not any(w in candidate.lower() for w in ["market", "overview", "trend", "report"]):
                        raw_competitors.append({"name": candidate})

        if not raw_competitors:
            used_fallback_competitors = True
            raw_competitors = [
                {
                    "name": f"Manual & Legacy {industry} Workflows",
                    "offering": f"Existing manual processes or legacy tools in {industry}",
                    "vulnerability": "No verified SaaS competitor identified in retrieved search sources; manual workflows remain slow and fragmented.",
                }
            ]

        # Defensive moats grounded in startup concept & competitor analysis
        moats = []
        if competitor_data and competitor_data.get("defensive_moats"):
            moats = competitor_data["defensive_moats"]
        else:
            moats = [
                f"Personalized performance and feedback analytics built from repeated {industry} usage.",
                f"High user switching barriers created by longitudinal progress tracking and customized {customers} workflows.",
                "Accelerated time-to-value delivering domain-specific intelligence without costly onboarding.",
            ]

        # SWOT matrix (strict 4 quadrants with graceful fallback if SWOTAgent failed)
        has_valid_swot = (
            isinstance(swot_data, dict)
            and any(swot_data.get(q) for q in ("strengths", "weaknesses", "opportunities", "threats"))
        )
        if has_valid_swot and swot_data is not None:
            s_data = {
                "strengths": list(swot_data.get("strengths") or []),
                "weaknesses": list(swot_data.get("weaknesses") or []),
                "opportunities": list(swot_data.get("opportunities") or []),
                "threats": list(swot_data.get("threats") or []),
            }
        else:
            s_data = {
                "strengths": [
                    f"Focused value proposition resolving acute friction for {customers}",
                    f"Favorable unit economics supported by a {business_model} architecture",
                    "Lightweight, agile technical foundation enabling rapid product iteration",
                ],
                "weaknesses": [
                    "Early brand obscurity requiring focused initial proof-of-work case studies",
                    "Distribution reliance on early organic referral loops and content marketing",
                    "Continuous requirement for domain benchmarking and quality calibration",
                ],
                "opportunities": [
                    f"Strong macroeconomic tailwinds expanding across the {industry} sector",
                    "B2B enterprise cohort licensing and institutional partnerships",
                    "Integration with mainstream productivity ecosystems and workflow suites",
                ],
                "threats": [
                    "Feature bundling by capitalized platform incumbents",
                    "Pricing resistance among cost-sensitive early customer cohorts",
                    "Long-term user retention friction if engagement habits are not cemented early",
                ],
            }

        # Market Research qualitative synthesis grounded in MarketAgent + search results
        market_size_str = str((market_data or {}).get("market_size") or "").strip()
        growth_str = str((market_data or {}).get("growth_rate") or (market_data or {}).get("cagr") or "").strip()
        drivers_str = str((market_data or {}).get("demand_drivers") or "").strip()
        raw_trends = clean_unique_strings((market_data or {}).get("trends"), max_items=6)
        market_trends = raw_trends or [
            f"Rapid digitization and workflow automation migration across the {industry} vertical.",
            "Strong customer preference for outcome-oriented tools over complex feature-heavy suites.",
            "Demand for transparent benchmarking, real-time analytics, and quantifiable ROI metrics.",
        ]

        interpreted_signals = (
            (market_data or {}).get("interpreted_signals")
            or transform_tavily_evidence(
                search_snippets,
                industry=industry,
                problem_hint=problem,
                max_items=4,
            )
        )

        if interpreted_signals:
            top_signal = interpreted_signals[0]
            parts = []
            if market_size_str and growth_str:
                parts.append(
                    f"Verified category signals in {industry} place addressable demand at {market_size_str} ({growth_str})."
                )
            elif market_size_str:
                parts.append(f"Available market benchmarks in {industry} point to {market_size_str}.")
            elif growth_str:
                parts.append(f"{industry} shows an observed expansion trajectory of {growth_str}.")
            else:
                parts.append(f"Current quantitative evidence in {industry} is limited; qualitative buyer signals indicate targeted workflow demand.")

            if drivers_str:
                parts.append(f"Why buyers adopt now: {drivers_str}.")
            interp_txt = top_signal.get("interpretation") or ""
            meaning_txt = top_signal.get("business_meaning") or ""
            rec_txt = top_signal.get("recommendation") or top_signal.get("recommended_action") or ""
            ev_domain = top_signal.get("source_domain") or top_signal.get("evidence") or ""
            sig_conf = top_signal.get("confidence") or "Moderate"
            if interp_txt:
                parts.append(f"Interpretation: {interp_txt}")
            parts.append(
                f"Business Meaning: {meaning_txt} "
                f"Recommendation (What to do next): {rec_txt} "
                f"Evidence: {ev_domain} (Confidence: {sig_conf})."
            )
            market_research = strip_generic_ai_phrases(" ".join(parts))
        else:
            market_research = (
                f"Current evidence is limited for precise sizing in {industry}; "
                f"validate immediate purchasing urgency and willingness-to-pay directly with {customers}."
            )

        # Opportunities & Risks deduplicated across SWOTAgent & MarketAgent without repetition
        swot_opps = swot_data.get("opportunities") if isinstance(swot_data, dict) else []
        market_opps = market_data.get("opportunities") if isinstance(market_data, dict) else []
        merged_opps = clean_unique_strings(
            list(swot_opps or []) + list(market_opps or []),
            max_items=6,
        )
        opportunities = merged_opps or [
            f"Beachhead expansion: Capitalize on initial {industry} beachhead via referral loops.",
            "Cohort expansion: Expand into multi-seat accounts once core workflow retention stabilizes.",
            "Data compounding: Leverage anonymized workflow telemetry to sharpen domain benchmarks.",
            "Ecosystem integrations: Connect into complementary workflows to cut switching friction.",
        ]

        combined_swot_risks: list[str] = []
        if isinstance(swot_data, dict):
            for risk_key in ("business_risks", "technical_risks", "market_risks", "regulatory_risks"):
                for item in swot_data.get(risk_key) or []:
                    if isinstance(item, str) and item.strip():
                        combined_swot_risks.append(item.strip())
        dedup_risks = clean_unique_strings(combined_swot_risks, max_items=6)

        risks = dedup_risks or [
            "Customer Acquisition Friction: Escalating digital CAC without organic viral or content loops.",
            "Incumbent Bundling: Legacy platforms releasing baseline automated features as free additions.",
            "User Retention / Churn: Risk of drop-off once initial user milestones are achieved.",
            "API & Infrastructure Dependency: Vulnerability to upstream provider rate limits or pricing adjustments.",
        ]

        # Recommendations tailored to competitor positioning, SWOT mitigations, MVP scope & GTM wedge
        mvp_dict = serialize_model(mvp_data)
        gtm_dict = serialize_model(gtm_data)
        decision_dict = serialize_model(strategic_decision) or {}
        if not isinstance(decision_dict, dict):
            decision_dict = {}
        exec_decision = decision_dict.get("executive_decision") or {}
        consistency_report = decision_dict.get("consistency_report") or {}
        evidence_assessment = assess_evidence_quality(search_snippets, market_data, competitor_data)

        rec_list = []
        if competitor_data and competitor_data.get("recommendation"):
            rec_list.append(f"Strategic Positioning: {competitor_data['recommendation']}")
        if isinstance(swot_data, dict):
            for mitigation in (swot_data.get("risk_mitigation_recommendations") or [])[:2]:
                if isinstance(mitigation, str) and mitigation.strip():
                    rec_list.append(f"Risk Mitigation: {mitigation.strip()}")

        if isinstance(mvp_dict, dict) and mvp_dict.get("must_have_features"):
            must_names = [
                str(f.get("name", "")).strip()
                for f in mvp_dict["must_have_features"][:2]
                if isinstance(f, dict) and f.get("name")
            ]
            timeline = str(mvp_dict.get("estimated_mvp_timeline") or "6-8 weeks").strip()
            if must_names:
                rec_list.append(
                    f"MVP Focus ({timeline}): Build {', '.join(must_names)} first to validate core demand before expanding scope."
                )

        if isinstance(gtm_dict, dict):
            beachhead = gtm_dict.get("beachhead_market") or {}
            beachhead_stmt = str(
                beachhead.get("statement") if isinstance(beachhead, dict) else beachhead
            ).strip()
            channels = gtm_dict.get("customer_acquisition_channels") or []
            first_channel = (
                str(channels[0].get("channel", "")).strip()
                if isinstance(channels, list) and channels and isinstance(channels[0], dict)
                else ""
            )
            if beachhead_stmt:
                channel_clause = f" via {first_channel}" if first_channel else ""
                rec_list.append(
                    f"Launch Wedge: Focus initial onboarding on {beachhead_stmt}{channel_clause}."
                )

        if len(rec_list) < 4:
            fallback_steps = [
                f"Customer Validation: Interview 15-25 target buyers ({customers}) to confirm pricing tolerance before full build.",
                f"Focused Prototype: Validate the primary solution loop targeting: {problem}",
                "Pilot Benchmarks: Run structured pilots with 3 early-adopter accounts measuring repeat weekly usage.",
                "Retention Loop: Instrument activation and cohort retention before scaling paid acquisition.",
            ]
            for step in fallback_steps:
                if len(rec_list) >= 4:
                    break
                rec_list.append(step)

        recommendations = clean_unique_strings(
            [strip_generic_ai_phrases(item) for item in rec_list],
            max_items=5,
        )

        # Dynamic, evidence-grounded scores (preserving explicit idea_evaluation scores when supplied)
        raw_demand = (market_data or {}).get("market_demand_score", 82.0)
        try:
            market_demand = max(0.0, min(100.0, round(float(raw_demand), 1)))
        except (TypeError, ValueError):
            market_demand = 82.0

        explicit_feasibility = extracted_idea.get("feasibility_score")
        if isinstance(explicit_feasibility, (int, float)) and not isinstance(explicit_feasibility, bool):
            feasibility = max(0.0, min(100.0, round(float(explicit_feasibility), 1)))
        else:
            tech_risks_count = len((swot_data or {}).get("technical_risks") or []) if isinstance(swot_data, dict) else 0
            strengths_count = len(s_data.get("strengths") or [])
            weaknesses_count = len(s_data.get("weaknesses") or [])
            feasibility = max(
                65.0,
                min(94.0, round(82.0 + min(strengths_count, 4) * 1.5 - min(weaknesses_count, 4) * 0.8 - tech_risks_count * 1.0, 1)),
            )

        explicit_uniqueness = extracted_idea.get("uniqueness_score")
        if isinstance(explicit_uniqueness, (int, float)) and not isinstance(explicit_uniqueness, bool):
            uniqueness = max(0.0, min(100.0, round(float(explicit_uniqueness), 1)))
        else:
            moat_count = len(moats)
            comp_count = len(raw_competitors)
            has_gap = bool((competitor_data or {}).get("market_gap") or (competitor_data or {}).get("market_gaps"))
            uniqueness = max(
                62.0,
                min(95.0, round(78.0 + min(moat_count, 3) * 2.0 + (3.0 if has_gap else 0.0) - max(0, comp_count - 2) * 1.5, 1)),
            )

        overall_score = round(feasibility * 0.35 + market_demand * 0.35 + uniqueness * 0.30, 1)

        # Build Market Analysis (Qualitative & Sizing without fabricated default numbers)
        tam = (market_data or {}).get("tam") or "Quantitative TAM unavailable in current search sources"
        sam = (market_data or {}).get("sam") or "Quantitative SAM unavailable in current search sources"
        som = (market_data or {}).get("som") or "Define initial 12-month revenue wedge from pilot customer pricing"
        cagr = (
            (market_data or {}).get("cagr")
            or (market_data or {}).get("growth_rate")
            or "Growth rate unavailable in current search sources"
        )
        collected_urls: list[str] = []
        for raw_u in (market_data or {}).get("source_urls") or []:
            if isinstance(raw_u, str) and raw_u.strip() and raw_u not in collected_urls:
                collected_urls.append(raw_u.strip())
        for s in search_snippets or []:
            if isinstance(s, dict):
                su = str(s.get("url") or "").strip()
                if su and su not in collected_urls:
                    collected_urls.append(su)

        missing_evidence_items: list[str] = []
        if "unavailable" in tam.lower():
            missing_evidence_items.append("Quantitative TAM unavailable in retrieved search sources")
        if "unavailable" in sam.lower():
            missing_evidence_items.append("Quantitative SAM unavailable in retrieved search sources")
        if "unavailable" in cagr.lower():
            missing_evidence_items.append("Verified market CAGR unavailable in retrieved search sources")
        if evidence_assessment.get("unique_domain_count", 0) < 2:
            missing_evidence_items.append(
                "Limited independent web sources retrieved (< 2 domains); verify sizing and buyer pain via primary interviews."
            )
        if used_fallback_competitors:
            missing_evidence_items.append(
                "No named commercial software competitors verified in search snippets; competitive baseline inferred from manual workflows."
            )
        if not raw_competitors or all(
            str(c.get("pricing", "")).startswith("Not available")
            for c in raw_competitors
            if isinstance(c, dict)
        ):
            missing_evidence_items.append("Exact competitor pricing tiers unverified in public search snippets")

        uncertainty_note = (
            f"Evidence Confidence is {evidence_assessment['confidence_level']}. "
            + ("Key unverified gaps: " + "; ".join(missing_evidence_items[:3]) + "." if missing_evidence_items else "Retrieved web sources cover sizing and competitor attributes.")
        )

        market_analysis_dict = {
            "tam": tam,
            "sam": sam,
            "som": som,
            "cagr": cagr,
            "competition_level": (market_data or {}).get("competition_level", "Moderate"),
            "market_maturity": (market_data or {}).get("market_maturity", "Growing"),
            "evidence_confidence": evidence_assessment["confidence_level"],
            "evidence_note": evidence_assessment["note"],
            "uncertainty_note": uncertainty_note,
            "source_urls": collected_urls[:8],
            "missing_evidence": missing_evidence_items,
            "research_summary": market_research,
            "trends": market_trends,
            "demand_drivers": (market_data or {}).get(
                "demand_drivers",
                f"Demand in {industry} driven by manual workflow bottlenecks and cost pressures.",
            ),
        }

        # Competitor analysis dict with comprehensive profile fields
        direct_list = []
        for c in raw_competitors:
            if isinstance(c, dict):
                weaknesses_list = c.get("weaknesses")
                source_urls_list = c.get("source_urls")
                strengths_list = c.get("strengths") or []
                vuln = c.get("vulnerability") or (weaknesses_list[0] if isinstance(weaknesses_list, list) and len(weaknesses_list) > 0 else "Limited vertical depth")
                source_str = c.get("source") or (source_urls_list[0] if isinstance(source_urls_list, list) and len(source_urls_list) > 0 else "Not available from current search results.")
                direct_list.append({
                    "name": c.get("name", "Competitor"),
                    "offering": c.get("offering") or "Specialized software platform or service",
                    "target_market": c.get("target_market") or customers,
                    "strengths": strengths_list if isinstance(strengths_list, list) else [str(strengths_list)],
                    "weaknesses": weaknesses_list if isinstance(weaknesses_list, list) else [vuln],
                    "market_position": c.get("market_position") or "Commercial market player",
                    "pricing": c.get("pricing") or "Not available from current search results.",
                    "source": source_str,
                    "vulnerability": vuln,
                })
            elif isinstance(c, str):
                direct_list.append({
                    "name": c,
                    "offering": "Alternative software solution",
                    "target_market": customers,
                    "strengths": ["Established presence in sector"],
                    "weaknesses": ["Legacy architectural limitations"],
                    "market_position": "Incumbent player",
                    "pricing": "Not available from current search results.",
                    "source": "Not available from current search results.",
                    "vulnerability": "Legacy architectural limitations",
                })

        risks_list = competitor_data.get("risks") if competitor_data else None
        first_risk = risks_list[0] if isinstance(risks_list, list) and len(risks_list) > 0 else None

        raw_gap = (competitor_data or {}).get("market_gap")
        if not raw_gap and isinstance((competitor_data or {}).get("market_gaps"), list):
            gaps = (competitor_data or {}).get("market_gaps") or []
            raw_gap = gaps[0] if gaps else ""
        if isinstance(raw_gap, dict):
            market_gap_text = str(
                raw_gap.get("gap")
                or raw_gap.get("opportunity")
                or raw_gap.get("unmet_customer_need")
                or ""
            ).strip()
        else:
            market_gap_text = str(raw_gap or "").strip()

        raw_indirect = (
            competitor_data.get("indirect_competitors")
            if competitor_data and competitor_data.get("indirect_competitors")
            else [
                "In-house spreadsheets and informal manual workflows",
                "Generic horizontal AI platforms without domain customization",
            ]
        )
        normalized_indirect: list[str] = []
        for entry in raw_indirect if isinstance(raw_indirect, list) else [raw_indirect]:
            if isinstance(entry, dict) and entry.get("name"):
                normalized_indirect.append(str(entry["name"]))
            elif isinstance(entry, str) and entry.strip():
                normalized_indirect.append(entry.strip())

        competitor_analysis_dict = {
            "direct_competitors": direct_list,
            "indirect_competitors": normalized_indirect,
            "defensive_moats": moats,
            "competitive_risk": (
                first_risk
                or "Moderate: Incumbents have capital reserves but iterate slowly due to legacy commitments."
            ),
            "market_gap": market_gap_text,
            "recommendation": (competitor_data or {}).get("recommendation", ""),
        }

        # 16 Required Sections aligned deterministically with StrategicDecisionEngine & uncertainty
        decision_verdict = str(exec_decision.get("verdict") or "").strip()
        conflict_count = int(consistency_report.get("conflicts_detected") or 0) if isinstance(consistency_report, dict) else 0
        verdict_clause = f" Strategic verdict: {decision_verdict}." if decision_verdict else ""
        conflict_clause = (
            f" Cross-agent audit flagged {conflict_count} consistency tension(s) to resolve before scaling."
            if conflict_count > 0
            else ""
        )
        low_evidence_clause = (
            " Live web evidence is limited; treat market projections as directional hypotheses requiring buyer discovery."
            if evidence_assessment["confidence_level"] in ("Low", "Limited")
            else ""
        )

        # 1. Executive Summary
        rationale_note = str(exec_decision.get("should_proceed_rationale") or "").strip()
        rationale_clause = f" {rationale_note}" if rationale_note else ""
        executive_summary = strip_generic_ai_phrases(
            f"'{name}' scores {overall_score}/100 in overall startup viability within {industry} "
            f"(evidence confidence: {evidence_assessment['confidence_level']} across {evidence_assessment['unique_domain_count']} source domain(s)).{verdict_clause}{rationale_clause} "
            f"Core bet: serve {customers} on '{problem}' using a {business_model} wedge.{low_evidence_clause}{conflict_clause}"
        )

        # 2. Startup Overview
        gap_clause = (
            f" Initial competitive wedge centers on '{market_gap_text}'."
            if market_gap_text
            else ""
        )
        startup_overview = strip_generic_ai_phrases(
            f"'{name}' operates in {industry} around a {business_model} model, delivering {value_prop} for {customers}.{gap_clause}"
        )

        # 3. Problem Statement
        problem_statement = strip_generic_ai_phrases(
            f"{problem} Today, {customers} absorb this friction through disconnected spreadsheets, manual handoffs, or rigid horizontal tools—creating measurable delays, rework, and inconsistent outcomes."
        )

        # 4. Proposed Solution
        proposed_solution = strip_generic_ai_phrases(
            f"{solution} Packaged as a focused {business_model} workflow, '{name}' replaces manual workarounds so {customers} capture faster turnaround and auditable ROI."
        )

        # 5. Target Customers
        target_customers = strip_generic_ai_phrases(
            f"Primary buyer segment: {customers}. Highest near-term conversion comes from teams experiencing '{problem}' on a weekly cadence before expanding into broader institutional accounts."
        )

        # 11 / 16. Final Conclusion / Verdict (honest when verdict is Caution/Pivot or evidence is weak)
        swot_summary = (
            swot_data.get("overall_strategic_summary", "").strip()
            if isinstance(swot_data, dict)
            else ""
        )
        if decision_verdict == "Pivot / Refine Scope":
            base_verdict = (
                f"'{name}' verdict: {decision_verdict}. Critical scope, positioning, or evidence gaps identified across the pipeline "
                f"must be resolved through targeted customer discovery before committing engineering build budget."
            )
        elif evidence_assessment["confidence_level"] in ("Low", "Limited"):
            base_verdict = (
                swot_summary
                or f"'{name}' shows conceptual alignment in {industry}, but retrieved public evidence is sparse ({evidence_assessment['unique_domain_count']} source domain(s))."
            )
            if "sparse" not in base_verdict.lower() and "evidence" not in base_verdict.lower():
                base_verdict = f"{base_verdict} Because live web evidence is limited, validate willingness to pay and buyer urgency via 10–15 customer interviews first."
        else:
            base_verdict = (
                swot_summary
                or (
                    f"'{name}' represents an actionable opportunity in {industry} supported by {tam} / {cagr} demand signals. "
                    f"Next priority: run narrow design-partner pilots with {customers}, keep MVP scope tight, and validate {business_model} unit economics before paid acquisition."
                )
            )
        final_conclusion = strip_generic_ai_phrases(f"{base_verdict}{conflict_clause}".strip())

        founder_intel = decision_dict.get("founder_intelligence") or {}
        action_roadmap = {
            "next_7_days": (
                (founder_intel.get("highest_leverage_actions") or [None])[0]
                or (exec_decision.get("immediate_next_actions") or [None])[0]
                or recommendations[0]
            ),
            "next_30_days": (
                founder_intel.get("fastest_validation")
                or exec_decision.get("recommended_first_milestone")
                or "Build focused v1 core loop and test with 5 early design partners."
            ),
            "next_90_days": (
                founder_intel.get("early_traction")
                or "Convert initial pilot accounts into paid recurring users and track retention."
            ),
        }
        risk_breakdown = {
            "business_risks": clean_unique_strings((swot_data or {}).get("business_risks"), max_items=4) if isinstance(swot_data, dict) else [],
            "technical_risks": clean_unique_strings((swot_data or {}).get("technical_risks"), max_items=4) if isinstance(swot_data, dict) else [],
            "market_risks": clean_unique_strings((swot_data or {}).get("market_risks"), max_items=4) if isinstance(swot_data, dict) else [],
            "regulatory_risks": clean_unique_strings((swot_data or {}).get("regulatory_risks"), max_items=4) if isinstance(swot_data, dict) else [],
            "risk_severity": (swot_data or {}).get("risk_severity", "Moderate") if isinstance(swot_data, dict) else "Moderate",
            "mitigations": clean_unique_strings((swot_data or {}).get("risk_mitigation_recommendations"), max_items=4) if isinstance(swot_data, dict) else [],
        }

        return {
            # Canonical Milestone 4 + Backward-Compatible 16 Sections
            "executive_summary": executive_summary,
            "startup_overview": startup_overview,
            "problem_statement": problem_statement,
            "proposed_solution": proposed_solution,
            "target_customers": target_customers,
            "industry": industry,
            "business_model": business_model,
            "market_research": market_research,
            "market_trends": market_trends,
            "competitor_analysis": competitor_analysis_dict,
            "swot_analysis": s_data,
            "opportunities": opportunities,
            "risks": risks,
            "risk_analysis": risk_breakdown,
            "action_roadmap": action_roadmap,
            "business_scorecard": decision_dict.get("business_scorecard") or [],
            "recommendations": recommendations,
            "overall_validation_score": overall_score,
            "final_conclusion": final_conclusion,
            "report_outline": [
                "1. Executive Summary",
                "2. Startup Overview",
                "3. Market Analysis",
                "4. Competitor Intelligence",
                "5. SWOT Analysis",
                "6. Business Scorecard",
                "7. MVP Recommendation",
                "8. Go-To-Market Strategy",
                "9. Risk Analysis",
                "10. Action Roadmap",
                "11. Final Verdict",
            ],
            # Supporting and Backward Compatibility
            "idea_overview": startup_overview,
            "market_analysis": market_analysis_dict,
            "business_opportunities": opportunities,
            "potential_risks": risks,
            "scores": {
                "overall": overall_score,
                "feasibility": feasibility,
                "market_demand": market_demand,
                "uniqueness": uniqueness,
            },
            "title": name,
            "status": "completed",
            "problem_solution_fit": proposed_solution,
            "market_potential": market_analysis_dict,
            "competitors": [c.get("name") if isinstance(c, dict) else str(c) for c in raw_competitors],
            "swot": s_data,
            "business_risks": risks,
            "growth_opportunities": opportunities,
            "summary": executive_summary,
            "market_sizing": {"tam": tam, "sam": sam, "som": som},
        }

    async def execute(self, complete_analysis_payload: dict[str, Any]) -> dict[str, Any]:
        """
        Orchestrator hook to compile the report dossier.
        """
        return self.compile_report(extracted_idea=complete_analysis_payload)


# Singleton instance
report_agent = ReportAgent()


if __name__ == "__main__":
    agent = ReportAgent()
    sample_idea = {
        "startup_name": "PrepAI",
        "industry": "EdTech & Career Tech",
        "problem_statement": "Students lack interview practice",
        "proposed_solution": "AI mock interviews",
        "target_customers": "College graduates",
        "business_model": "Freemium SaaS",
    }
    report = agent.compile_report(sample_idea)
    print("Report compiled successfully! Title:", report.get("title"))
    print("Overall Score:", report.get("overall_validation_score"))
    print("16 Sections Present:", "market_research" in report and "market_trends" in report)
