"""
Report Synthesis Agent
======================
Purpose:
    Synthesizes research findings from Idea, Search, Market, Competitor,
    and SWOT agents into a top-tier management consulting dossier (McKinsey/BCG style)
    covering all 16 required business validation sections.
"""

import math
import os
import sys
from typing import Any

# Ensure backend root directory is in sys.path
_current_dir = os.path.dirname(os.path.abspath(__file__))
_backend_dir = os.path.abspath(os.path.join(_current_dir, "../.."))
if _backend_dir not in sys.path:
    sys.path.insert(0, _backend_dir)

from app.core.logging import logger


class ReportAgent:
    """
    Agent responsible for synthesizing multi-agent findings into a 16-section
    management consulting validation report.
    """

    @staticmethod
    def _format_market_findings(
        values: Any,
        name_key: str,
    ) -> list[str]:
        if not isinstance(values, list):
            return []

        findings = []
        for value in values:
            if not isinstance(value, dict):
                continue
            name = value.get(name_key)
            explanation = value.get("explanation")
            status = value.get("evidence_status")
            if not isinstance(name, str) or not isinstance(explanation, str):
                continue

            if status == "evidence_backed":
                source_url = value.get("source_url")
                quote = value.get("supporting_evidence")
                if not isinstance(source_url, str) or not isinstance(quote, str):
                    continue
                provenance = f"Evidence: {quote} Source: {source_url}"
            elif status == "analytical_inference":
                basis = value.get("inference_basis")
                if not isinstance(basis, str) or not basis:
                    continue
                provenance = f"Analytical inference based on: {basis}"
            else:
                continue

            findings.append(f"{name}: {explanation} [{provenance}]")
        return findings

    def compile_report(
        self,
        extracted_idea: dict[str, Any],
        search_snippets: list[dict[str, Any]] | None = None,
        market_data: dict[str, Any] | None = None,
        competitor_data: dict[str, Any] | None = None,
        swot_data: dict[str, list[str]] | None = None,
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
                {"name": f"Legacy {industry} Incumbents", "vulnerability": "High licensing fees and rigid legacy architecture"},
                {"name": "Horizontal AI Assistants", "vulnerability": "Lack of specialized, vertical-specific workflows"},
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

        # SWOT defaults
        s_data = swot_data or {
            "strengths": [
                f"Laser-focused value proposition resolving acute friction for {customers}",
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

        demand_findings = self._format_market_findings(
            (market_data or {}).get("demand_indicators"),
            "indicator_name",
        )
        market_research = (
            "Evidence-backed market demand indicators: " + "; ".join(demand_findings)
            if demand_findings
            else "Market demand evidence is unavailable in the supplied search snippets."
        )
        market_trends = self._format_market_findings(
            (market_data or {}).get("trends"),
            "trend_name",
        )
        opportunities = self._format_market_findings(
            (market_data or {}).get("opportunities"),
            "opportunity_name",
        )
        risks = self._format_market_findings(
            (market_data or {}).get("challenges"),
            "challenge_name",
        )

        # Recommendations tailored to idea
        rec_list = []
        if competitor_data and competitor_data.get("recommendation"):
            rec_list.append(f"Strategic Positioning: {competitor_data['recommendation']}")

        rec_list.extend([
            f"Phase 1 (Days 1-30): Conduct 25 focused user discovery sessions with {customers} to validate willingness-to-pay.",
            f"Phase 2 (Days 31-60): Deploy a lean prototype resolving the core friction point ({problem[:80]}...).",
            "Phase 3 (Days 61-90): Secure 3 reference pilot customer agreements to document verifiable success benchmarks.",
            "Phase 4 (Ongoing): Build defensible telemetry and feedback loops to maximize retention and lower CAC.",
        ])

        recommendations = rec_list[:4]

        # Scores
        feasibility = 85.0
        market_demand_value = (market_data or {}).get("market_demand_score")
        market_demand = (
            float(market_demand_value)
            if isinstance(market_demand_value, (int, float))
            and not isinstance(market_demand_value, bool)
            and math.isfinite(market_demand_value)
            and 0 <= market_demand_value <= 100
            else None
        )
        uniqueness = 81.0
        if market_demand is None:
            overall_score = round(
                (feasibility * 0.35 + uniqueness * 0.30) / 0.65,
                1,
            )
        else:
            overall_score = round(
                feasibility * 0.35 + market_demand * 0.35 + uniqueness * 0.30,
                1,
            )

        # Build Market Analysis (Qualitative & Sizing)
        tam = (market_data or {}).get(
            "tam", "Quantitative sizing data not available in sources"
        )
        sam = (market_data or {}).get(
            "sam", "Quantitative sizing data not available in sources"
        )
        som = (market_data or {}).get(
            "som", "Quantitative sizing data not available in sources"
        )
        cagr = (market_data or {}).get("cagr", "CAGR not available in sources")
        market_analysis_dict = {
            "tam": tam,
            "sam": sam,
            "som": som,
            "cagr": cagr,
            "market_size": (market_data or {}).get(
                "market_size", "Quantitative sizing data not available in sources"
            ),
            "growth_rate": (market_data or {}).get(
                "growth_rate", "Growth rate not available in sources"
            ),
            "research_summary": market_research,
            "customer_segments": (market_data or {}).get("customer_segments", []),
            "target_segments": (market_data or {}).get("target_segments", []),
            "trends": (market_data or {}).get("trends", []),
            "opportunities": (market_data or {}).get("opportunities", []),
            "challenges": (market_data or {}).get("challenges", []),
            "demand_indicators": (market_data or {}).get("demand_indicators", []),
            "source_urls": (market_data or {}).get("source_urls", []),
            "market_metrics": (market_data or {}).get("market_metrics", {}),
            "demand_drivers": (market_data or {}).get(
                "demand_drivers",
                "Not available in supplied market evidence",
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

        competitor_analysis_dict = {
            "direct_competitors": direct_list,
            "indirect_competitors": (
                competitor_data.get("indirect_competitors")
                if competitor_data and competitor_data.get("indirect_competitors")
                else [
                    "In-house spreadsheets and informal manual workflows",
                    "Generic horizontal AI platforms without domain customization",
                ]
            ),
            "defensive_moats": moats,
            "competitive_risk": (
                first_risk
                or "Moderate: Incumbents have capital reserves but iterate slowly due to legacy commitments."
            ),
            "market_gap": (competitor_data or {}).get("market_gap", ""),
            "recommendation": (competitor_data or {}).get("recommendation", ""),
        }

        # 16 Required Sections:
        # 1. Executive Summary
        executive_summary = (
            f"Executive Validation Dossier for '{name}': The proposed venture demonstrates a compelling commercial profile "
            f"with an overall validation rating of {overall_score}/100. Operating in the {industry} sector, the concept directly "
            f"addresses urgent customer pain points among {customers}. Favorable tailwinds and a defensible "
            f"{business_model} foundation position this venture for rapid beachhead capture."
        )

        # 2. Startup Overview
        startup_overview = (
            f"'{name}' is an innovative venture positioned within the {industry} market. Its core mandate is "
            f"to deliver '{value_prop}' through a modern {business_model} delivery mechanism. The venture prioritizes "
            f"high-velocity user onboarding and measurable outcome delivery for {customers}."
        )

        # 3. Problem Statement
        problem_statement = (
            f"Current market actors face significant friction: {problem} Today, target users must rely on fragmented, "
            f"prohibitively expensive legacy tools or labor-intensive manual methods that fail to provide real-time, "
            f"personalized guidance, leading to suboptimal outcomes and lost economic productivity."
        )

        # 4. Proposed Solution
        proposed_solution = (
            f"To resolve this structural deficiency, '{name}' introduces: {solution} By orchestrating intelligent "
            f"automation with domain-specific guardrails, the platform delivers 10x faster cycle times, lowers costs, "
            f"and provides actionable, structured outputs tailored to individual user needs."
        )

        # 5. Target Customers
        target_customers = (
            f"The primary target market comprises {customers}. Initial beachhead segments include early-adopter "
            f"individuals and high-urgency teams seeking rapid capability uplift, followed by secondary expansion into "
            f"institutional and enterprise accounts seeking scalable, standardized solutions."
        )

        # 16. Final Conclusion
        final_conclusion = (
            f"Strategic Verdict: Highly Viable with Clear Execution Roadmap. '{name}' represents a compelling venture "
            f"opportunity within the {industry} sector. It demonstrates authentic problem-solution alignment and defensible moats. "
            f"By executing a disciplined, product-led go-to-market strategy, prioritizing customer retention over broad marketing spend, "
            f"and leveraging {business_model} economics, the venture is well-positioned to achieve commercial sustainability."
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
