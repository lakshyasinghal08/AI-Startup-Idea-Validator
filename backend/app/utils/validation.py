"""
AI Output Validation & Consistency Layer
========================================
Purpose:
    Deterministic validation, deduplication, anti-hallucination sanitization,
    search evidence diversification, and cross-stage consistency utilities
    for the multi-agent startup validation pipeline.
"""

import re
from typing import Any
from urllib.parse import urlparse

_FILLER_IDEA_PREFIXES = re.compile(
    r"^(?:i\s+want\s+to\s+(?:build|create|launch|make|start|develop)|"
    r"we\s+(?:are\s+building|want\s+to\s+build)|"
    r"a\s+(?:new\s+)?(?:startup|platform|app|tool|system|solution|product)\s+(?:that|which|to|for))\s+",
    flags=re.IGNORECASE,
)

_STOP_WORDS = frozenset({
    "a", "an", "and", "are", "as", "at", "be", "build", "building", "by", "can",
    "create", "for", "from", "help", "helps", "helping", "how", "i", "in", "into",
    "is", "it", "its", "make", "making", "new", "of", "on", "or", "our", "platform",
    "product", "provide", "provides", "providing", "service", "solution", "startup",
    "system", "that", "the", "their", "them", "these", "this", "through", "to",
    "tool", "use", "using", "via", "want", "way", "we", "which", "who", "with", "you",
})

_BRACKET_PLACEHOLDER_RE = re.compile(
    r"\[(?:startup(?:\s+name)?|company(?:\s+name)?|competitors?|target\s+customer|need/pain|"
    r"key\s+benefit|category|limitation|placeholder|insert[^\]]*)\]",
    flags=re.IGNORECASE,
)

_LOW_VALUE_DOMAINS = frozenset({
    "pinterest.com",
    "quora.com",
    "facebook.com",
    "instagram.com",
    "tiktok.com",
    "youtube.com",
    "indeed.com",
    "glassdoor.com",
    "ziprecruiter.com",
})


def extract_domain(url: str) -> str:
    """Extract normalized root hostname from an HTTP(S) URL."""
    try:
        host = urlparse(str(url or "").strip()).netloc.lower()
    except ValueError:
        return ""
    return host.removeprefix("www.")


def extract_search_keywords(text: str, max_terms: int = 7) -> str:
    """
    Distill noisy natural-language startup descriptions into compact, high-signal
    search keywords without cutting words mid-token.
    """
    cleaned = re.sub(r"\s+", " ", str(text or "")).strip()
    cleaned = _FILLER_IDEA_PREFIXES.sub("", cleaned)
    tokens = re.findall(r"[A-Za-z0-9][A-Za-z0-9&+/.-]*", cleaned)

    keywords: list[str] = []
    seen: set[str] = set()
    for token in tokens:
        stripped = token.strip(".,;:!?\"'()[]{}")
        norm = stripped.lower()
        if len(norm) <= 2 or norm in _STOP_WORDS or norm in seen:
            continue
        seen.add(norm)
        keywords.append(stripped)
        if len(keywords) >= max_terms:
            break

    return " ".join(keywords)


def select_diverse_evidence(
    raw_snippets: list[Any],
    max_items: int = 8,
    max_per_domain: int = 2,
    content_limit: int = 750,
) -> tuple[list[dict[str, Any]], list[str]]:
    """
    Filter malformed or noisy search results, prevent single-domain domination,
    and return top relevance-sorted evidence dictionaries paired with unique URLs.
    """
    candidates: list[dict[str, Any]] = []
    for snippet in raw_snippets:
        if not isinstance(snippet, dict):
            continue
        title = str(snippet.get("title") or "").strip()
        url = str(snippet.get("url") or "").strip()
        content = str(snippet.get("content") or snippet.get("snippet") or "").strip()
        if not (title and url and content):
            continue

        domain = extract_domain(url)
        if domain in _LOW_VALUE_DOMAINS:
            continue

        try:
            score = float(snippet.get("score") or 0.0)
        except (TypeError, ValueError):
            score = 0.0

        candidates.append({
            "title": title,
            "url": url,
            "domain": domain,
            "content": re.sub(r"\s+", " ", content)[:content_limit],
            "score": score,
        })

    candidates.sort(key=lambda item: item["score"], reverse=True)

    selected: list[dict[str, Any]] = []
    source_urls: list[str] = []
    domain_counts: dict[str, int] = {}
    seen_urls: set[str] = set()

    for pass_limit in (max_per_domain, max_items):
        for item in candidates:
            if len(selected) >= max_items:
                break
            norm_url = item["url"].rstrip("/").lower()
            if norm_url in seen_urls:
                continue
            dom = item["domain"]
            if dom and domain_counts.get(dom, 0) >= pass_limit:
                continue
            seen_urls.add(norm_url)
            if dom:
                domain_counts[dom] = domain_counts.get(dom, 0) + 1
            selected.append({
                "title": item["title"],
                "url": item["url"],
                "content": item["content"],
                "score": item["score"],
            })
            if item["url"] not in source_urls:
                source_urls.append(item["url"])
        if len(selected) >= max_items:
            break

    return selected, source_urls


def normalize_competitor_name(name: str) -> str:
    """Normalize company names for duplicate and self-reference detection."""
    cleaned = re.sub(r"\([^)]*\)", "", str(name or "")).strip().lower()
    cleaned = re.sub(r"\b(?:inc|llc|ltd|corp|ai|io|hq|app|platform)\b", "", cleaned)
    return re.sub(r"[^a-z0-9]+", "", cleaned)


def filter_competitor_entries(
    entries: Any,
    startup_name: str,
) -> list[Any]:
    """
    Remove self-referential entries matching the user's own startup and
    deduplicate exact duplicate company names while preserving valid entries untouched.
    """
    if not isinstance(entries, list):
        return []

    startup_norm = normalize_competitor_name(startup_name)
    startup_raw_norm = str(startup_name or "").strip().lower()
    seen_names: set[str] = set()
    filtered: list[Any] = []

    for entry in entries:
        if isinstance(entry, dict):
            raw_name = str(entry.get("name") or "").strip()
            if not raw_name:
                continue
            norm = normalize_competitor_name(raw_name)
            raw_lower = raw_name.lower()
            if (startup_norm and norm == startup_norm) or (startup_raw_norm and raw_lower == startup_raw_norm):
                continue
            key = norm or raw_lower
            if key in seen_names:
                continue
            seen_names.add(key)
            filtered.append(entry)
        elif isinstance(entry, str) and entry.strip():
            raw_name = entry.strip()
            norm = normalize_competitor_name(raw_name)
            raw_lower = raw_name.lower()
            if (startup_norm and norm == startup_norm) or (startup_raw_norm and raw_lower == startup_raw_norm):
                continue
            key = norm or raw_lower
            if key in seen_names:
                continue
            seen_names.add(key)
            filtered.append(raw_name)

    return filtered


def deduplicate_across_buckets(
    items: list[str],
    occupied_normalized: set[str],
) -> list[str]:
    """Filter strings whose normalized stem has already appeared in an upstream bucket."""
    result: list[str] = []
    for item in items:
        stem = re.sub(r"[^a-z0-9]+", " ", item.lower()).strip()
        if not stem or stem in occupied_normalized:
            continue
        occupied_normalized.add(stem)
        result.append(item)
    return result


def contains_template_placeholder(text: str) -> bool:
    """Return True if text still contains unfilled template bracket placeholders."""
    return bool(_BRACKET_PLACEHOLDER_RE.search(str(text or "")))


def assess_evidence_quality(
    search_snippets: list[dict[str, Any]] | None,
    market_data: dict[str, Any] | None = None,
    competitor_data: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """
    Compute transparent confidence and evidence-coverage metadata from
    upstream search diversity and grounded metrics.
    """
    snippets = [s for s in (search_snippets or []) if isinstance(s, dict) and s.get("url")]
    unique_domains = {extract_domain(str(s.get("url", ""))) for s in snippets if extract_domain(str(s.get("url", "")))}
    has_quant_market = bool(
        isinstance(market_data, dict)
        and any(
            re.search(r"[\d$%]", str(market_data.get(k) or ""))
            for k in ("tam", "sam", "cagr", "market_size")
        )
    )
    direct_count = len((competitor_data or {}).get("direct_competitors") or []) if isinstance(competitor_data, dict) else 0

    if len(unique_domains) >= 4 and (has_quant_market or direct_count >= 2):
        level = "High"
        note = f"Grounded across {len(snippets)} web sources spanning {len(unique_domains)} distinct domains."
    elif len(unique_domains) >= 2 or len(snippets) >= 2:
        level = "Moderate"
        note = f"Supported by {len(snippets)} web sources across {len(unique_domains)} distinct domains; verify niche pricing directly."
    else:
        level = "Limited"
        note = "Sparse live web evidence retrieved; treat sizing estimates and positioning assumptions as directional."

    return {
        "confidence_level": level,
        "source_count": len(snippets),
        "unique_domain_count": len(unique_domains),
        "has_quantified_market_data": has_quant_market,
        "verified_competitor_count": direct_count,
        "note": note,
    }


_GENERIC_AI_PHRASES_RE = re.compile(
    r"(?:^|\s)(?:it is (?:important|worth) (?:to )?note(?: that)?|"
    r"in today'?s (?:fast-paced|rapidly evolving|competitive) (?:world|landscape|market)|"
    r"in conclusion|needless to say|at the end of the day|all things considered|"
    r"leveraging cutting-edge ai(?: solutions)?)[,:]?\s*",
    flags=re.IGNORECASE,
)


def strip_generic_ai_phrases(text: Any) -> str:
    """Remove repetitive boilerplate AI filler phrases while preserving factual substance."""
    raw = str(text or "").strip()
    if not raw:
        return ""
    cleaned = _GENERIC_AI_PHRASES_RE.sub(" ", raw)
    cleaned = re.sub(r"\s{2,}", " ", cleaned).strip()
    cleaned = re.sub(r"([.!?]\s+)([a-z])", lambda m: m.group(1) + m.group(2).upper(), cleaned)
    if cleaned and cleaned[0].islower() and raw[0].isupper():
        cleaned = cleaned[0].upper() + cleaned[1:]
    return cleaned


def transform_tavily_evidence(
    raw_snippets: list[Any] | None,
    industry: str = "",
    problem_hint: str = "",
    max_items: int = 5,
) -> list[dict[str, Any]]:
    """
    Transform raw Tavily snippets into structured 6-step consulting intelligence:
    Finding -> Interpretation -> Business Meaning -> Recommendation -> Evidence -> Confidence.
    Preserves market_finding/founder_insight/recommended_action compatibility aliases.
    """
    diverse, _ = select_diverse_evidence(
        list(raw_snippets or []),
        max_items=max_items,
        max_per_domain=2,
        content_limit=360,
    )
    sector = industry.strip() or "this sector"
    pain = extract_search_keywords(problem_hint, max_terms=5) or "the target workflow"
    unique_domains = {
        extract_domain(item.get("url", "")) or item.get("url", "")
        for item in diverse
        if item.get("url")
    }
    confidence_tier = (
        "High" if len(unique_domains) >= 4 else "Moderate" if len(unique_domains) >= 2 else "Limited"
    )
    transformed: list[dict[str, Any]] = []

    for item in diverse:
        title = item["title"]
        url = item["url"]
        domain = extract_domain(url) or url
        content = strip_generic_ai_phrases(item["content"])
        first_sentence = re.split(r"(?<=[.!?])\s+", content, maxsplit=1)[0].strip()
        if len(first_sentence) > 190:
            first_sentence = first_sentence[:187].rstrip(" ,;:") + "..."

        lower_text = f"{title} {content}".lower()
        if any(kw in lower_text for kw in ("pricing", "$", "tier", "plan", "cost")):
            interpretation = f"Establishes active buyer spending and price anchoring for {pain} in {sector}."
            meaning = f"Buyers already allocate budget here; positioning simpler or below {domain} opens a direct conversion wedge."
            recommendation = f"Benchmark pilot pricing directly against tiers referenced on {domain}."
        elif any(kw in lower_text for kw in ("cagr", "market", "billion", "million", "growth", "trend")):
            interpretation = f"Indicates active category budget expansion and buyer modernization in {sector}."
            meaning = "Market timing favors focused automation while legacy vendors modernize slowly."
            recommendation = "Pair macro category timing with 10 discovery calls confirming acute monthly urgency."
        elif any(kw in lower_text for kw in ("barrier", "challenge", "compliance", "hipaa", "integration", "churn")):
            interpretation = f"Surfaces structural onboarding or compliance friction around {pain}."
            meaning = "Adoption hinges on low-friction onboarding and regulatory trust rather than feature bloat."
            recommendation = "De-risk this barrier in Week 1 via concierge setup before building complex integrations."
        else:
            interpretation = f"Confirms active incumbent or substitute tooling serving {sector} workflows."
            meaning = f"Isolating workflows still handled outside tools on {domain} exposes an entry wedge."
            recommendation = "Interview 5 active users of this alternative to pinpoint daily switching frustrations."

        finding = first_sentence or title
        transformed.append({
            # Canonical 6-step pipeline fields
            "finding": finding,
            "interpretation": interpretation,
            "business_meaning": meaning,
            "recommendation": recommendation,
            "evidence": url,
            "confidence": confidence_tier,
            # Backward-compatible aliases
            "market_finding": finding,
            "founder_insight": meaning,
            "recommended_action": recommendation,
            "source_domain": domain,
        })

    return transformed
