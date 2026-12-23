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
from app.utils.validation import assess_evidence_quality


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
    ) -> dict[str, Any]:
        """
        Compiles the 16-section consulting report from all agent findings.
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

        if not raw_competitors and search_snippets:
            for snippet in search_snippets[:3]:
                stitle = snippet.get("title", "")
                if ":" in stitle:
                    candidate = stitle.split(":")[0].strip()
                    if 3 < len(candidate) < 40 and not any(w in candidate.lower() for w in ["market", "overview", "trend", "report"]):
                        raw_competitors.append({"name": candidate})

        if not raw_competitors:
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

        if search_snippets and len(search_snippets) > 0:
            raw_snippet = " ".join(str(search_snippets[0].get("content", "")).split())
            parts = [f"External market research confirms active demand across the {industry} sector."]
            if market_size_str and growth_str:
                parts.append(
                    f"Available market estimates place total demand around {market_size_str}, growing at {growth_str}."
                )
            elif market_size_str:
                parts.append(f"Available market estimates place total demand around {market_size_str}.")
            elif growth_str:
                parts.append(f"Projected category growth rate is {growth_str}.")
            if drivers_str:
                parts.append(f"Adoption is primarily driven by {drivers_str}.")
            if raw_snippet:
                parts.append(f'Supporting research excerpt: "{raw_snippet}"')
            market_research = " ".join(parts)
        else:
            market_research = (
                f"Qualitative market analysis indicates structural tailwinds across the {industry} landscape "
                f"for {customers}, favoring specialized, outcome-oriented solutions over manual workflows."
            )

        # Opportunities & Risks (sourced from SWOTAgent & MarketAgent when available)
        raw_opportunities = (
            (swot_data.get("opportunities") if isinstance(swot_data, dict) else None)
            or (market_data.get("opportunities") if isinstance(market_data, dict) else None)
            or [
                f"Beachhead expansion: Capitalize on initial {industry} beachhead via viral referral loops.",
                "Enterprise cohort licensing: Expand into institutional accounts with multi-seat subscriptions.",
                "Data network effects: Aggregate proprietary workflow telemetry to unlock predictive insights.",
                "Ecosystem integrations: Partner with complementary software suites to accelerate distribution.",
            ]
        )
        opportunities = list(raw_opportunities)

        combined_swot_risks: list[str] = []
        if isinstance(swot_data, dict):
            for risk_key in ("business_risks", "technical_risks", "market_risks", "regulatory_risks"):
                for item in swot_data.get(risk_key) or []:
                    if isinstance(item, str) and item.strip() and item not in combined_swot_risks:
                        combined_swot_risks.append(item.strip())

        risks = combined_swot_risks[:6] if combined_swot_risks else [
            "Customer Acquisition Friction: Escalating digital CAC without organic viral or content loops.",
            "Incumbent Bundling: Legacy platforms releasing baseline automated features as free additions.",
            "User Retention / Churn: Risk of drop-off once initial user milestones are achieved.",
            "API & Infrastructure Dependency: Vulnerability to upstream provider rate limits or pricing adjustments.",
        ]

        # Recommendations tailored to competitor positioning, SWOT mitigations, MVP scope & GTM wedge
        mvp_dict = serialize_model(mvp_data)
        gtm_dict = serialize_model(gtm_data)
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

        recommendations = rec_list[:5]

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
        if not raw_competitors or all(
            str(c.get("pricing", "")).startswith("Not available")
            for c in raw_competitors
            if isinstance(c, dict)
        ):
            missing_evidence_items.append("Exact competitor pricing tiers unverified in public search snippets")

        market_analysis_dict = {
            "tam": tam,
            "sam": sam,
            "som": som,
            "cagr": cagr,
            "competition_level": (market_data or {}).get("competition_level", "Moderate"),
            "market_maturity": (market_data or {}).get("market_maturity", "Growing"),
            "evidence_confidence": evidence_assessment["confidence_level"],
            "evidence_note": evidence_assessment["note"],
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

        # 16 Required Sections:
        # 1. Executive Summary
        executive_summary = (
            f"'{name}' scores {overall_score}/100 in overall startup viability within the {industry} sector "
            f"(evidence confidence: {evidence_assessment['confidence_level']} across {evidence_assessment['unique_domain_count']} domain(s)). "
            f"The business targets {customers} by solving a clear customer need ({problem}) through a {business_model} approach. "
            f"Commercial readiness hinges on executing the initial MVP loop quickly and capturing a differentiated wedge against existing alternatives."
        )

        # 2. Startup Overview
        startup_overview = (
            f"'{name}' operates in the {industry} industry with a focus on {value_prop}. "
            f"Using a {business_model} business model, the product is built to help {customers} achieve better outcomes with less manual effort."
        )

        # 3. Problem Statement
        problem_statement = (
            f"{problem} Without a dedicated solution, {customers} often fall back on fragmented tools, spreadsheets, or manual workarounds that take too much time and yield inconsistent results."
        )

        # 4. Proposed Solution
        proposed_solution = (
            f"{solution} By structuring this workflow into a focused {business_model} product, '{name}' gives {customers} a faster, clearer, and more reliable way to get results."
        )

        # 5. Target Customers
        target_customers = (
            f"The core audience is {customers}. Early adoption is most likely among users experiencing this problem weekly who are ready to test a simpler, purpose-built alternative before expanding to broader institutional buyers."
        )

        # 16. Final Conclusion
        swot_summary = (
            swot_data.get("overall_strategic_summary", "").strip()
            if isinstance(swot_data, dict)
            else ""
        )
        final_conclusion = (
            swot_summary
            if swot_summary
            else (
                f"'{name}' presents a viable opportunity in {industry} with clear alignment between the customer problem and proposed solution. "
                f"Focus first on validating willingness to pay with a narrow group of early users, keeping scope lean, and refining the {business_model} pricing model based on pilot feedback."
            )
        )

        return {
            # 16 Primary Sections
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
            "recommendations": recommendations,
            "overall_validation_score": overall_score,
            "final_conclusion": final_conclusion,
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
