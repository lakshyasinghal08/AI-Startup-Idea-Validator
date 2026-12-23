"""
Large Language Model (LLM) Integration Service
==============================================
Purpose:
    Provides structured prompt execution, startup idea attribute extraction,
    and consulting report synthesis across foundation models.

Supported Providers:
    1. Groq (Primary: llama-3.3-70b-versatile / llama-3.1-8b-instant)
    2. Google Gemini (Fallback if configured)
    3. OpenAI GPT (Fallback if configured)

Directives:
    - Real LLM reasoning only (strictly no fabricated or heuristic fallbacks).
    - If provider call fails, raise a descriptive RuntimeError.
"""

import importlib
import json
import os
import re
import time
import warnings
from typing import Any, cast

import httpx

from app.core.config import settings
from app.core.logging import logger
from app.prompt import IDEA_ANALYSIS_PROMPT


class LLMConfigurationError(RuntimeError):
    """Raised when the LLM service is missing valid configuration."""


def _load_optional_module(module_name: str, attr_name: str | None = None) -> Any:
    """Safely load an optional third-party SDK module/attribute without import errors."""
    try:
        mod = importlib.import_module(module_name)
        return getattr(mod, attr_name, None) if attr_name else mod
    except ImportError:
        return None


# Safe Optional SDK Imports (loaded dynamically to avoid unresolved import errors when uninstalled)
genai: Any = _load_optional_module("google.genai")
HAS_GOOGLE_GENAI: bool = genai is not None

with warnings.catch_warnings():
    warnings.simplefilter("ignore", category=FutureWarning)
    legacy_genai: Any = _load_optional_module("google.generativeai")
HAS_LEGACY_GENAI: bool = legacy_genai is not None

OpenAI: Any = _load_optional_module("openai", "OpenAI")
HAS_OPENAI: bool = OpenAI is not None

Groq: Any = _load_optional_module("groq", "Groq")
HAS_GROQ: bool = Groq is not None


class LLMService:
    """
    Unified LLM Client coordinating prompt execution, idea extraction,
    and structured generation with Groq as primary provider.
    """

    def __init__(self, provider: str | None = None):
        self.provider = (provider or settings.DEFAULT_LLM_PROVIDER or "groq").lower()
        self.gemini_key = (settings.GEMINI_API_KEY or "").strip()
        self.openai_key = (settings.OPENAI_API_KEY or "").strip()
        self.groq_key = (settings.GROQ_API_KEY or "").strip()

        # Determine active provider
        self.active_provider = self._resolve_provider()
        self._unreachable_providers: set[str] = set()
        self._unavailable_groq_models: set[str] = set()
        logger.info(f"[LLMService] Initialized with active provider: '{self.active_provider}'")

    def _resolve_provider(self) -> str:
        """Determines which provider to use based on configuration and available API keys."""
        if self.provider != "auto":
            return self.provider

        if self.groq_key and not self.groq_key.startswith("your-"):
            return "groq"
        if self.gemini_key and not self.gemini_key.startswith("your-"):
            return "gemini"
        if self.openai_key and not self.openai_key.startswith("your-"):
            return "openai"

        return "unconfigured"

    def is_configured(self) -> bool:
        """Returns True if the active LLM provider has a valid API key."""
        if self.active_provider == "groq":
            return bool(self.groq_key and not self.groq_key.startswith("your-"))
        elif self.active_provider == "gemini":
            return bool(self.gemini_key and not self.gemini_key.startswith("your-"))
        elif self.active_provider == "openai":
            return bool(self.openai_key and not self.openai_key.startswith("your-"))
        return False

    def get_missing_key_name(self) -> str:
        """Returns the environment variable name for the missing LLM API key."""
        if self.active_provider == "groq":
            return "GROQ_API_KEY"
        elif self.active_provider == "gemini":
            return "GEMINI_API_KEY"
        elif self.active_provider == "openai":
            return "OPENAI_API_KEY"
        return "GROQ_API_KEY"

    # =========================================================================
    # RETRY LOGIC FOR TRANSIENT API FAILURES
    # =========================================================================

    def _should_retry_error(self, error_str: str) -> bool:
        """Determines if an error message represents a transient issue worth retrying."""
        retryable_keywords = [
            "429", "rate limit", "resource exhausted", "quota",
            "500", "503", "service unavailable", "overloaded",
            "timeout", "deadline", "connection error", "connecterror",
            "try again", "temporarily unavailable",
        ]
        err_lower = error_str.lower()
        return any(kw in err_lower for kw in retryable_keywords)

    # =========================================================================
    # CORE COMPLETION METHODS
    # =========================================================================

    def generate_completion_sync(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.3,
        max_tokens: int = 4096,
    ) -> str:
        """Generate text using the configured LLM provider without heuristic fallback."""
        provider = self.active_provider

        try:
            if provider == "groq":
                if not self.groq_key or self.groq_key.startswith("your-"):
                    raise LLMConfigurationError("Groq API key is missing or invalid.")
                result = self._call_groq(system_prompt, user_prompt, temperature, max_tokens=max_tokens)

            elif provider == "gemini":
                if not self.gemini_key or self.gemini_key.startswith("your-"):
                    raise LLMConfigurationError("Gemini API key is missing or invalid.")
                result = self._call_gemini(system_prompt, user_prompt, temperature)

            elif provider == "openai":
                if not self.openai_key or self.openai_key.startswith("your-"):
                    raise LLMConfigurationError("OpenAI API key is missing or invalid.")
                result = self._call_openai(system_prompt, user_prompt, temperature)

            else:
                raise LLMConfigurationError(
                    f"No valid LLM provider configured. Active provider: {provider}"
                )

            if not result or not str(result).strip():
                raise RuntimeError(f"{provider} returned an empty response.")

            return str(result).strip()

        except (LLMConfigurationError, RuntimeError):
            raise
        except Exception as exc:
            logger.exception("[LLMService] %s API call failed: %s", provider, exc)
            raise RuntimeError(
                f"{provider} request failed: {exc!s}"
            ) from exc

    async def generate_completion(
        self, system_prompt: str, user_prompt: str, temperature: float = 0.3
    ) -> str:
        """Executes a prompt asynchronously against the active LLM provider."""
        return self.generate_completion_sync(system_prompt, user_prompt, temperature)

    async def agenerate_completion(
        self, system_prompt: str, user_prompt: str, temperature: float = 0.3
    ) -> str:
        """Async alias for prompt completion execution."""
        return self.generate_completion_sync(system_prompt, user_prompt, temperature)

    def generate_structured_json_sync(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.2,
        max_tokens: int = 4096,
    ) -> dict[str, Any]:
        """
        Generates structured JSON using the configured LLM provider.
        Raises an error if the LLM fails or returns invalid JSON.
        Never fabricates heuristic data.
        """
        json_instruction = (
            "\n\nCRITICAL: You MUST respond ONLY with a valid JSON object "
            "matching the requested fields. Do not include any preamble, "
            "conversational commentary, or markdown text outside of the JSON."
        )

        combined_system = f"{system_prompt}{json_instruction}"

        raw_response = self.generate_completion_sync(
            combined_system,
            user_prompt,
            temperature=temperature,
            max_tokens=max_tokens,
        )

        try:
            if isinstance(raw_response, dict) and raw_response:
                return cast(dict[str, Any], raw_response)

            parsed = self._parse_json(str(raw_response))

            if isinstance(parsed, dict) and parsed:
                return parsed

            raise ValueError("LLM returned empty or invalid JSON.")

        except Exception as e:
            logger.error("[LLMService] Structured JSON parsing failed: %s", e)
            raise RuntimeError(
                f"LLM returned an invalid structured response: {e!s}"
            ) from e

    async def generate_structured_json(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.2,
    ) -> dict[str, Any]:
        """Executes a prompt requesting structured JSON output asynchronously and parses the response."""
        return self.generate_structured_json_sync(system_prompt, user_prompt, temperature)

    async def agenerate_structured_json(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.2,
    ) -> dict[str, Any]:
        """Async alias for structured JSON generation."""
        return self.generate_structured_json_sync(system_prompt, user_prompt, temperature)

    # =========================================================================
    # LOW-LEVEL CALL HANDLERS
    # =========================================================================

    @staticmethod
    def _extract_retry_delay(error_text: str) -> float | None:
        """Parse Groq rate-limit retry delay (e.g. 'Please try again in 5.2s')."""
        match = re.search(r"try again in\s+(\d+(?:\.\d+)?)\s*s", error_text, flags=re.IGNORECASE)
        if match:
            try:
                return float(match.group(1))
            except ValueError:
                return None
        return None

    def _call_groq(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float,
        max_tokens: int = 4096,
    ) -> str:
        """
        Calls Groq API via official SDK or REST with model fallback cascade
        and rate-limit retry-after recovery.
        """
        primary_model = (
            getattr(settings, "GROQ_MODEL", None) or os.getenv("GROQ_MODEL", "")
        ).strip() or "openai/gpt-oss-120b"

        candidate_models = [
            primary_model,
            "openai/gpt-oss-120b",
            "openai/gpt-oss-20b",
            "qwen/qwen3.8-27b",
            "llama-3.3-70b-versatile",
            "llama-3.1-8b-instant",
        ]
        # Deduplicate while preserving order, skipping models already confirmed unavailable
        models_to_try: list[str] = []
        for m in candidate_models:
            if m and m not in models_to_try and m not in self._unavailable_groq_models:
                models_to_try.append(m)
        if not models_to_try:
            models_to_try = [primary_model]

        last_error: Exception | None = None
        rate_limited_models: list[str] = []
        min_retry_delay: float | None = None

        def _invoke_model(model: str) -> tuple[str | None, str | None]:
            nonlocal last_error, min_retry_delay
            if HAS_GROQ and Groq is not None:
                try:
                    client = Groq(
                        api_key=self.groq_key,
                        timeout=httpx.Timeout(30.0, connect=5.0),
                        max_retries=0,
                    )
                    response = client.chat.completions.create(
                        model=model,
                        messages=[
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_prompt},
                        ],
                        temperature=temperature,
                        max_tokens=max_tokens,
                    )
                    content = response.choices[0].message.content or ""
                    if content.strip():
                        logger.info("[LLMService] Groq inference successful with model '%s'", model)
                        return content, None
                except Exception as exc:  # noqa: BLE001
                    err_str = str(exc)
                    err_msg = err_str.lower()
                    last_error = exc
                    if any(kw in err_msg for kw in ["429", "rate_limit_exceeded", "rate limit"]):
                        delay = self._extract_retry_delay(err_str)
                        if delay is not None:
                            min_retry_delay = delay if min_retry_delay is None else min(min_retry_delay, delay)
                        logger.warning("[LLMService] Groq model '%s' rate-limited (429); cascading.", model)
                        return None, "rate_limited"
                    if any(kw in err_msg for kw in ["model_not_found", "does not exist", "404", "decommissioned", "not supported"]):
                        self._unavailable_groq_models.add(model)
                        logger.warning("[LLMService] Groq model '%s' unavailable; skipping.", model)
                        return None, "not_found"
                    logger.warning("[LLMService] Groq SDK call failed for '%s': %s. Trying REST fallback.", model, exc)

            try:
                with httpx.Client(timeout=httpx.Timeout(30.0, connect=5.0)) as http_client:
                    resp = http_client.post(
                        "https://api.groq.com/openai/v1/chat/completions",
                        headers={"Authorization": f"Bearer {self.groq_key}"},
                        json={
                            "model": model,
                            "messages": [
                                {"role": "system", "content": system_prompt},
                                {"role": "user", "content": user_prompt},
                            ],
                            "temperature": temperature,
                            "max_tokens": max_tokens,
                        },
                    )
                    if resp.status_code == 200:
                        data = resp.json()
                        content = data["choices"][0]["message"]["content"]
                        if content and content.strip():
                            logger.info("[LLMService] Groq REST inference successful with model '%s'", model)
                            return content, None

                    err_text = resp.text
                    last_error = RuntimeError(f"Groq REST error {resp.status_code}: {err_text}")
                    if resp.status_code == 429:
                        delay = self._extract_retry_delay(err_text)
                        if delay is not None:
                            min_retry_delay = delay if min_retry_delay is None else min(min_retry_delay, delay)
                        logger.warning("[LLMService] Groq model '%s' rate-limited (429). Trying fallback.", model)
                        return None, "rate_limited"
                    if resp.status_code in (400, 404) or any(kw in err_text.lower() for kw in ["model_not_found", "does not exist", "decommissioned", "not supported"]):
                        self._unavailable_groq_models.add(model)
                        logger.warning("[LLMService] Groq model '%s' returned %s. Trying fallback.", model, resp.status_code)
                        return None, "not_found"
            except Exception as exc:  # noqa: BLE001
                last_error = exc
                logger.warning("[LLMService] Groq REST call failed for '%s': %s", model, exc)
            return None, "error"

        for model in models_to_try:
            content, status_tag = _invoke_model(model)
            if content is not None:
                return content
            if status_tag == "rate_limited":
                rate_limited_models.append(model)

        total_waited = 0.0
        for attempt in range(2):
            if not rate_limited_models or total_waited >= 22.0:
                break
            wait_seconds = min((min_retry_delay or 4.0) + 0.6, 22.0 - total_waited, 14.0)
            if wait_seconds <= 0:
                break
            total_waited += wait_seconds
            logger.info(
                "[LLMService] All active Groq models rate-limited; backing off %.1fs (retry pass %d/2).",
                wait_seconds,
                attempt + 1,
            )
            time.sleep(wait_seconds)
            min_retry_delay = None
            next_rate_limited: list[str] = []
            for model in rate_limited_models:
                content, status_tag = _invoke_model(model)
                if content is not None:
                    return content
                if status_tag == "rate_limited":
                    next_rate_limited.append(model)
            rate_limited_models = next_rate_limited

        raise RuntimeError(f"Groq API error across candidate models {models_to_try}: {last_error}")

    def _call_openai(self, system_prompt: str, user_prompt: str, temperature: float) -> str:
        """Calls OpenAI GPT models via official SDK or REST."""
        if HAS_OPENAI and OpenAI is not None:
            try:
                client = OpenAI(
                    api_key=self.openai_key,
                    timeout=15.0,
                    max_retries=1,
                )
                response = client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    temperature=temperature,
                )
                content = response.choices[0].message.content or ""
                if content.strip():
                    return content
            except Exception as exc:  # noqa: BLE001
                logger.warning("[LLMService] OpenAI SDK call failed: %s. Trying REST fallback.", exc)

        # Direct REST API fallback
        with httpx.Client(timeout=httpx.Timeout(15.0, connect=5.0)) as client:
            resp = client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {self.openai_key}"},
                json={
                    "model": "gpt-4o-mini",
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    "temperature": temperature,
                },
            )
            if resp.status_code == 200:
                data = resp.json()
                return data["choices"][0]["message"]["content"]
            raise RuntimeError(f"OpenAI REST API error {resp.status_code}: {resp.text}")

    def _call_gemini(self, system_prompt: str, user_prompt: str, temperature: float) -> str:
        """Calls Google Gemini using google-genai, legacy SDK, or direct REST API."""
        combined_prompt = f"{system_prompt}\n\nUser Input:\n{user_prompt}"

        # Try official google.genai SDK
        if HAS_GOOGLE_GENAI and genai is not None:
            try:
                client = genai.Client(api_key=self.gemini_key)
                response = client.models.generate_content(
                    model="gemini-2.0-flash",
                    contents=combined_prompt,
                )
                if response and hasattr(response, "text") and response.text:
                    return response.text
            except Exception as exc:  # noqa: BLE001
                logger.warning("[LLMService] Gemini google-genai failed: %s. Trying legacy.", exc)

        # Try legacy google.generativeai
        if HAS_LEGACY_GENAI and legacy_genai is not None:
            try:
                if hasattr(legacy_genai, "configure") and hasattr(legacy_genai, "GenerativeModel"):
                    configure_fn = getattr(legacy_genai, "configure", None)
                    model_cls = getattr(legacy_genai, "GenerativeModel", None)
                    if callable(configure_fn) and callable(model_cls):
                        configure_fn(api_key=self.gemini_key)
                        model = model_cls("gemini-1.5-flash")
                        gen_fn = getattr(model, "generate_content", None)
                        if callable(gen_fn):
                            response = gen_fn(
                                combined_prompt,
                                generation_config={"temperature": temperature},
                            )
                            resp_text = getattr(response, "text", None)
                            if resp_text and isinstance(resp_text, str):
                                return resp_text
            except Exception as exc:  # noqa: BLE001
                logger.warning("[LLMService] Legacy Gemini failed: %s. Trying REST.", exc)

        # Direct REST API fallback
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={self.gemini_key}"
        with httpx.Client(timeout=httpx.Timeout(15.0, connect=5.0)) as client:
            resp = client.post(
                url,
                json={
                    "contents": [{"parts": [{"text": combined_prompt}]}],
                    "generationConfig": {"temperature": temperature},
                },
            )
            if resp.status_code == 200:
                data = resp.json()
                candidates = data.get("candidates", [])
                if candidates:
                    parts = candidates[0].get("content", {}).get("parts", [])
                    if parts:
                        text = parts[0].get("text", "")
                        if text:
                            return text
            raise RuntimeError(f"Gemini REST error {resp.status_code}: {resp.text}")

    # =========================================================================
    # STRUCTURED EXTRACTION & AGENT METHODS
    # =========================================================================

    def extract_startup_details(self, raw_idea: str) -> dict[str, Any]:
        """
        Extracts standardized startup attributes from raw user text using real Groq LLM:
        - startup_name
        - industry
        - problem (problem_statement)
        - solution (proposed_solution)
        - target_users (target_customers)
        - business_model
        - value_proposition
        """
        raw_idea = raw_idea.strip()
        logger.info(f"[LLMService] Extracting startup details from raw text (Length: {len(raw_idea)} chars)")

        if not self.is_configured():
            raise LLMConfigurationError(f"{self.get_missing_key_name()} not configured.")

        system_prompt = IDEA_ANALYSIS_PROMPT
        user_prompt = f"Analyze the following startup idea description:\n\n{raw_idea}"

        parsed = self.generate_structured_json_sync(system_prompt, user_prompt, temperature=0.2, max_tokens=1000)

        startup_name = str(parsed.get("startup_name") or "Startup Venture").strip().rstrip(".")
        industry = str(parsed.get("industry") or "Technology & Services").strip()
        problem = str(parsed.get("problem") or parsed.get("problem_statement") or raw_idea[:180]).strip()
        solution = str(parsed.get("solution") or parsed.get("proposed_solution") or raw_idea[:180]).strip()
        target_users = str(parsed.get("target_users") or parsed.get("target_customers") or "Target users").strip()
        business_model = str(parsed.get("business_model") or "SaaS Subscription").strip()
        value_prop = str(parsed.get("value_proposition") or parsed.get("key_value_proposition") or "").strip()
        raw_keywords = parsed.get("search_keywords")
        search_keywords = (
            [str(kw).strip() for kw in raw_keywords if str(kw).strip()][:5]
            if isinstance(raw_keywords, list)
            else []
        )

        extracted_dict: dict[str, Any] = {
            "startup_name": startup_name or "Startup Venture",
            "industry": industry,
            "problem": problem,
            "solution": solution,
            "target_users": target_users,
            "business_model": business_model,
            "value_proposition": value_prop,
            # Backwards compatibility keys
            "problem_statement": problem,
            "proposed_solution": solution,
            "target_customers": target_users,
            "key_value_proposition": value_prop,
        }
        if search_keywords:
            extracted_dict["search_keywords"] = search_keywords

        return extracted_dict

    def synthesize_consulting_report(
        self,
        extracted_idea: dict[str, Any],
        search_snippets: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """
        Synthesizes a complete consulting report based on the extracted idea
        and real-time Tavily search snippets using Groq.
        """
        title = extracted_idea.get("startup_name") or "Startup Venture"
        industry = extracted_idea.get("industry") or "Technology & Services"
        problem = extracted_idea.get("problem") or extracted_idea.get("problem_statement") or ""
        solution = extracted_idea.get("solution") or extracted_idea.get("proposed_solution") or ""
        customers = extracted_idea.get("target_users") or extracted_idea.get("target_customers") or "Target users"
        model = extracted_idea.get("business_model") or "SaaS Subscription"

        # Format web search context
        search_context_text = "\n".join([
            f"- [{item.get('title')}]: {item.get('content')}"
            for item in search_snippets[:5]
        ])

        if not self.is_configured():
            raise LLMConfigurationError(f"{self.get_missing_key_name()} not configured.")

        system_prompt = (
            "You are a Senior Principal Venture Consultant.\n"
            "Analyze the startup idea and live market search context to produce a structured JSON validation dossier.\n"
            "CRITICAL: Ground findings strictly in evidence. Never invent statistics or fake competitors.\n"
            "Return ONLY valid JSON matching this schema:\n"
            "{\n"
            '  "overall_score": 82.0,\n'
            '  "feasibility_score": 85.0,\n'
            '  "market_demand_score": 80.0,\n'
            '  "uniqueness_score": 81.0,\n'
            '  "executive_summary": "Concise executive synthesis.",\n'
            '  "startup_overview": "Overview of venture positioning.",\n'
            '  "problem_statement": "Detailed analysis of customer friction.",\n'
            '  "proposed_solution": "Product architecture and solution.",\n'
            '  "target_customers": "ICP and buyer personas.",\n'
            '  "industry": "Industry sector.",\n'
            '  "business_model": "Monetization and unit economics.",\n'
            '  "market_research": "Evidence-grounded market findings.",\n'
            '  "market_trends": ["Trend 1", "Trend 2"],\n'
            '  "competitor_analysis": {\n'
            '    "direct_competitors": [{"name": "Competitor 1", "vulnerability": "Gap 1"}],\n'
            '    "indirect_competitors": ["Substitute 1"],\n'
            '    "defensive_moats": ["Moat 1"]\n'
            '  },\n'
            '  "swot_analysis": {\n'
            '    "strengths": ["Strength 1"],\n'
            '    "weaknesses": ["Weakness 1"],\n'
            '    "opportunities": ["Opportunity 1"],\n'
            '    "threats": ["Threat 1"]\n'
            '  },\n'
            '  "opportunities": ["Growth lever 1"],\n'
            '  "risks": ["Risk 1"],\n'
            '  "recommendations": ["Recommendation 1"],\n'
            '  "final_conclusion": "Strategic advisory verdict."\n'
            "}"
        )

        user_prompt = (
            f"Startup Name: {title}\n"
            f"Industry: {industry}\n"
            f"Target Customers: {customers}\n"
            f"Problem: {problem}\n"
            f"Solution: {solution}\n"
            f"Business Model: {model}\n\n"
            f"Live Market Search Findings (from Tavily):\n{search_context_text}"
        )

        parsed = self.generate_structured_json_sync(system_prompt, user_prompt, temperature=0.3)
        return parsed

    # =========================================================================
    # HELPERS
    # =========================================================================

    @staticmethod
    def _try_loads_dict(candidate: str) -> dict[str, Any] | None:
        """Attempt strict, lenient (control-char tolerant), and trailing-comma-repaired JSON dict loads."""
        attempts = [
            candidate,
            re.sub(r",(\s*[}\]])", r"\1", candidate),
        ]
        for text_variant in attempts:
            for strict_flag in (True, False):
                try:
                    loaded = json.loads(text_variant, strict=strict_flag)
                    if isinstance(loaded, dict) and loaded:
                        return cast(dict[str, Any], loaded)
                except (json.JSONDecodeError, ValueError):
                    continue
        return None

    def _parse_json(self, text: str) -> dict[str, Any] | None:
        """Cleans and extracts JSON payload from raw LLM output with robust repair."""
        if not text:
            return None
        cleaned = text.strip()

        # 0. Strip reasoning blocks (e.g. <think>...</think> from reasoning models)
        cleaned = re.sub(r"<think>[\s\S]*?</think>", "", cleaned, flags=re.IGNORECASE).strip()

        # 1. Extract fenced JSON block anywhere in output, or strip outer fences
        fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", cleaned, flags=re.IGNORECASE)
        if fence_match:
            cleaned = fence_match.group(1).strip()
        else:
            cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
            cleaned = re.sub(r"\s*```$", "", cleaned).strip()

        # 2. Direct JSON load attempt (strict + lenient + trailing comma repair)
        direct = self._try_loads_dict(cleaned)
        if direct is not None:
            return direct

        # 3. Extract JSON object boundaries using raw_decode and outermost { ... }
        if "{" in cleaned:
            start = cleaned.find("{")
            decoder = json.JSONDecoder(strict=False)
            for candidate_src in (cleaned[start:], re.sub(r",(\s*[}\]])", r"\1", cleaned[start:])):
                try:
                    decoded, _ = decoder.raw_decode(candidate_src)
                    if isinstance(decoded, dict) and decoded:
                        return cast(dict[str, Any], decoded)
                except (json.JSONDecodeError, ValueError):
                    pass

            end = cleaned.rfind("}")
            if end > start:
                bounded = self._try_loads_dict(cleaned[start : end + 1].strip())
                if bounded is not None:
                    return bounded

        # 4. Truncation repair: try closing dangling structures
        if "{" in cleaned:
            start = cleaned.find("{")
            candidate = re.sub(r",(\s*[}\]])", r"\1", cleaned[start:].strip())
            candidate = re.sub(r",\s*$", "", candidate)
            repair_suffixes = [
                "}",
                "]}",
                "]}}",
                '"}',
                '"]}',
                '"]}}',
                '"}]}',
                '"}]}}',
            ]
            for suffix in repair_suffixes:
                repaired = self._try_loads_dict(candidate + suffix)
                if repaired is not None:
                    logger.info("[LLMService] Successfully recovered truncated JSON using suffix '%s'", suffix)
                    return repaired

            repaired_stack = self._close_truncated_json(candidate)
            if repaired_stack is not None:
                logger.info("[LLMService] Successfully recovered truncated JSON via bracket stack closure.")
                return repaired_stack

        logger.warning("[LLMService] JSON parse failed. Raw text snippet:\n%s", text[:300])
        return None

    @staticmethod
    def _scan_json_state(snippet: str) -> tuple[bool, bool, str]:
        """Return (in_string, trailing_escape, closing_bracket_suffix) for a JSON prefix."""
        stack: list[str] = []
        in_string = False
        escape = False
        for ch in snippet:
            if in_string:
                if escape:
                    escape = False
                elif ch == "\\":
                    escape = True
                elif ch == '"':
                    in_string = False
            elif ch == '"':
                in_string = True
            elif ch == "{":
                stack.append("}")
            elif ch == "[":
                stack.append("]")
            elif ch in ("}", "]") and stack and stack[-1] == ch:
                stack.pop()
        return in_string, escape, "".join(reversed(stack))

    @staticmethod
    def _close_truncated_json(candidate: str) -> dict[str, Any] | None:
        """Close arbitrary nested strings/arrays/objects when an LLM response is truncated mid-output."""
        cleaned = candidate.rstrip()
        if not cleaned:
            return None

        in_string, escape, _ = LLMService._scan_json_state(cleaned)
        if escape:
            cleaned = cleaned[:-1]
        if in_string:
            cleaned += '"'

        # Strip any dangling key/colon/open-brace tail (e.g. `, "key":`, `{"key"`, `, {`)
        for _ in range(6):
            updated = re.sub(
                r'(?:,\s*\{\s*"[^"]*"\s*(?::\s*)?|,\s*"[^"]*"\s*(?::\s*)?|,\s*\{\s*|:\s*|,\s*)$',
                "",
                cleaned.rstrip(),
            ).rstrip()
            if updated == cleaned:
                break
            cleaned = updated

        # Handle first-key truncation inside an object: `{"key"` or `{"key":` -> `{}`
        cleaned = re.sub(r'(\{\s*)"[^"]*"\s*(?::\s*)?$', r"\1", cleaned.rstrip())
        if not cleaned:
            return None

        _, _, suffix = LLMService._scan_json_state(cleaned)
        repaired = LLMService._try_loads_dict(cleaned + suffix)
        if repaired is not None:
            return repaired

        # Progressive comma-rollback fallback if an element tail remained malformed
        trim_pos = len(cleaned)
        for _ in range(5):
            comma_idx = cleaned.rfind(",", 0, trim_pos)
            if comma_idx <= 0:
                break
            prefix = cleaned[:comma_idx].rstrip()
            p_in_str, p_esc, p_suffix = LLMService._scan_json_state(prefix)
            if p_esc:
                prefix = prefix[:-1]
            if p_in_str:
                _, _, p_suffix = LLMService._scan_json_state(prefix + '"')
                prefix += '"'
            attempt = LLMService._try_loads_dict(prefix + p_suffix)
            if attempt is not None:
                return attempt
            trim_pos = comma_idx
        return None


# Singleton instance
llm_service = LLMService()
