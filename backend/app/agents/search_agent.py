
"""
Search Agent
============
Purpose:
    Formulates targeted market research queries, calls Tavily Search API,
    and returns genuine web intelligence snippets for downstream agents.
"""

import concurrent.futures
from typing import Any

from app.core.logging import logger
from app.services.tavily_service import (
    TavilyConfigurationError,
    TavilySearchService,
    tavily_service,
)
from app.utils.validation import extract_domain, extract_search_keywords


class SearchAgent:
    """
    Agent responsible for collecting live, multi-angle market intelligence
    (competitors, pricing, market sizing/trends, and adoption barriers) via Tavily.
    """

    def __init__(self, service: TavilySearchService | None = None):
        self.search_service = service or tavily_service

    def _generate_queries(
        self,
        startup_name: str,
        industry: str,
        problem_or_solution: str,
        target_customers: str = "",
        search_keywords: list[str] | None = None,
    ) -> list[str]:
        """
        Generate 4 targeted, non-overlapping search queries covering:
        1. Direct & indirect competitors and software alternatives.
        2. Competitor pricing tiers and monetization benchmarks.
        3. Market size, CAGR growth trajectory, and industry trends.
        4. Customer pain points, technology workflows, and adoption/entry barriers.
        """
        keyword_seed = " ".join(str(k).strip() for k in (search_keywords or []) if str(k).strip())
        core_phrase = extract_search_keywords(
            keyword_seed or problem_or_solution,
            max_terms=6,
        )
        if not core_phrase:
            core_phrase = problem_or_solution.strip()[:80]

        customer_phrase = extract_search_keywords(target_customers, max_terms=4)
        industry_clean = " ".join(industry.replace("&", " ").split())

        candidate_queries = [
            f"top {industry_clean} {core_phrase} software competitors alternatives comparison".strip(),
            f"{industry_clean} {core_phrase} pricing tiers plans business model cost".strip(),
            f"{industry_clean} {core_phrase} market size CAGR industry report growth trends".strip(),
            f"{industry_clean} {customer_phrase} {core_phrase} adoption challenges barriers".strip(),
        ]

        # Deduplicate while preserving query diversity order
        queries: list[str] = []
        seen: set[str] = set()
        for q in candidate_queries:
            norm = " ".join(q.split())
            if norm and norm.lower() not in seen:
                seen.add(norm.lower())
                queries.append(norm)
        return queries

    def execute(
        self,
        startup_name: str | dict[str, Any],
        industry: str | None = None,
        problem_or_solution: str | None = None,
    ) -> list[dict[str, Any]]:
        """
        Execute targeted web research and return genuine Tavily results.
        Accepts either explicit parameters or a structured Idea JSON dictionary.
        Executes search queries concurrently for optimal throughput.
        """
        if not self.search_service.is_configured():
            raise TavilyConfigurationError("TAVILY_API_KEY not configured.")

        target_customers = ""
        search_keywords: list[str] = []

        if isinstance(startup_name, dict):
            idea_dict = startup_name
            name = (
                idea_dict.get("startup_name")
                or idea_dict.get("title")
                or "Startup Idea"
            )
            ind = (
                idea_dict.get("industry")
                or idea_dict.get("target_market")
                or "Technology & Services"
            )
            prob = (
                idea_dict.get("proposed_solution")
                or idea_dict.get("solution")
                or idea_dict.get("problem_statement")
                or idea_dict.get("problem")
                or ""
            )
            target_customers = str(
                idea_dict.get("target_customers")
                or idea_dict.get("target_users")
                or ""
            )
            raw_kw = idea_dict.get("search_keywords")
            if isinstance(raw_kw, list):
                search_keywords = [str(k) for k in raw_kw if str(k).strip()]
        else:
            name = startup_name
            ind = industry or ""
            prob = problem_or_solution or ""

        if not name or not str(name).strip():
            raise ValueError("Startup name cannot be empty.")

        if not ind or not str(ind).strip():
            raise ValueError("Industry cannot be empty.")

        if not prob or not str(prob).strip():
            raise ValueError("Problem or solution cannot be empty.")

        queries = self._generate_queries(
            str(name).strip(),
            str(ind).strip(),
            str(prob).strip(),
            target_customers=target_customers,
            search_keywords=search_keywords,
        )

        all_results: list[dict[str, Any]] = []
        seen_urls: set[str] = set()
        domain_counts: dict[str, int] = {}

        def _run_single_search(query: str, q_idx: int) -> list[dict[str, Any]]:
            logger.info("[SearchAgent] Executing query %s/%s: %s", q_idx, len(queries), query)
            try:
                return self.search_service.search(query=query, max_results=5) or []
            except Exception as exc:  # noqa: BLE001
                logger.warning("[SearchAgent] Search query %s failed: %s", q_idx, exc)
                return []

        # Execute searches concurrently across threads to minimize latency
        with concurrent.futures.ThreadPoolExecutor(max_workers=len(queries)) as executor:
            futures = [
                executor.submit(_run_single_search, q, idx)
                for idx, q in enumerate(queries, start=1)
            ]
            for future in concurrent.futures.as_completed(futures):
                try:
                    results = future.result()
                    for result in results:
                        url = result.get("url")
                        if not isinstance(url, str) or not url.strip():
                            continue
                        normalized_url = url.strip().rstrip("/").lower()
                        if normalized_url in seen_urls:
                            continue
                        dom = extract_domain(url)
                        if dom and domain_counts.get(dom, 0) >= 2:
                            continue
                        seen_urls.add(normalized_url)
                        if dom:
                            domain_counts[dom] = domain_counts.get(dom, 0) + 1
                        all_results.append(result)
                except Exception as exc:  # noqa: BLE001
                    logger.warning("[SearchAgent] Error collecting query results: %s", exc)

        all_results.sort(key=lambda item: float(item.get("score") or 0.0), reverse=True)

        logger.info(
            f"[SearchAgent] Research completed. "
            f"Unique results collected: {len(all_results)}"
        )

        return all_results

    def search_idea(
        self,
        idea: dict[str, Any] | str,
    ) -> dict[str, Any]:
        """
        Standardized entrypoint returning structured search output:
        {
            "search_results": list[dict],
            "sources": list[dict],
            "urls": list[str]
        }
        """
        results = self.execute(idea)
        sources = [
            {"title": r.get("title", ""), "url": r.get("url", "")}
            for r in results
            if r.get("url")
        ]
        urls = [r.get("url", "") for r in results if r.get("url")]

        return {
            "search_results": results,
            "sources": sources,
            "urls": urls,
        }


# Singleton instance
search_agent = SearchAgent()


if __name__ == "__main__":
    agent = SearchAgent()

    try:
        results = agent.execute(
            "PrepAI",
            "EdTech",
            "AI interview preparation for students"
        )

        print("SearchAgent Test Results Count:", len(results))

        for result in results:
            print("\nTitle:", result.get("title"))
            print("URL:", result.get("url"))
            print("Score:", result.get("score"))

    except Exception as exc:  # noqa: BLE001
        print("SearchAgent test failed:", exc)
