"""LLM router: tier-aware model routing with fallback and degraded modes.

Routes chat completions to Groq (free tier), NVIDIA NIM (starter tier), or
OpenAI (growth tier), cross-falling back when a provider errors. Exposes the
``FORCE_OPENAI`` module flag to send free-tier traffic directly to OpenAI once
the Groq free tier is cut (Dec 14, 2026).

Provider chat functions import their SDKs lazily so this module can be imported
and tested without any LLM API key being set.
"""

from dataclasses import dataclass
from typing import Any

from app.core.config import settings


class LLMRouterError(Exception):
    """Raised when every configured LLM provider fails or none is configured."""


@dataclass(frozen=True)
class LLMResponse:
    """A normalized chat completion from any provider."""

    content: str
    model: str
    prompt_tokens: int
    completion_tokens: int
    provider: str  # "groq" | "openai" | "nvidia" | "cache" | "safe-mode"


# Feature flag: when True, the free tier skips Groq and calls OpenAI directly.
# Flip this once the Groq free tier is cut (Dec 14, 2026).
FORCE_OPENAI = False

# Per-tier provider order: primary first, then fallbacks.
_PROVIDER_ORDER: dict[str, tuple[str, ...]] = {
    "free": ("groq", "openai"),
    "starter": ("nvidia", "groq"),
    "growth": ("openai", "groq"),
}


async def groq_chat(
    messages: list[dict[str, Any]],
    tools: list[dict[str, Any]] | None = None,
) -> LLMResponse:
    """Call Groq chat completions (lazy import: no key needed to import this module)."""
    from groq import AsyncGroq

    api_key = settings.get_optional("GROQ_API_KEY")
    if not api_key:
        raise LLMRouterError("GROQ_API_KEY is not set")
    client = AsyncGroq(api_key=api_key)
    try:
        resp = await client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=messages,
            tools=tools,
            max_tokens=256,
            timeout=30,
        )
        choice = resp.choices[0]
        return LLMResponse(
            content=choice.message.content or "",
            model=resp.model,
            prompt_tokens=getattr(resp.usage, "prompt_tokens", 0),
            completion_tokens=getattr(resp.usage, "completion_tokens", 0),
            provider="groq",
        )
    finally:
        await client.close()


async def openai_chat(
    messages: list[dict[str, Any]],
    tools: list[dict[str, Any]] | None = None,
) -> LLMResponse:
    """Call OpenAI chat completions (lazy import)."""
    from openai import AsyncOpenAI

    api_key = settings.get_optional("OPENAI_API_KEY")
    if not api_key:
        raise LLMRouterError("OPENAI_API_KEY is not set")
    client = AsyncOpenAI(api_key=api_key)
    try:
        resp = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            tools=tools,
            max_tokens=256,
            timeout=30,
        )
        choice = resp.choices[0]
        return LLMResponse(
            content=choice.message.content or "",
            model=resp.model,
            prompt_tokens=getattr(resp.usage, "prompt_tokens", 0),
            completion_tokens=getattr(resp.usage, "completion_tokens", 0),
            provider="openai",
        )
    finally:
        await client.close()


async def nvidia_chat(
    messages: list[dict[str, Any]],
    tools: list[dict[str, Any]] | None = None,
) -> LLMResponse:
    """Call NVIDIA NIM chat completions (OpenAI-compatible endpoint, lazy import)."""
    from openai import AsyncOpenAI

    api_key = settings.get_optional("NVIDIA_API_KEY")
    base_url = settings.get_optional("NVIDIA_BASE_URL")
    if not api_key:
        raise LLMRouterError("NVIDIA_API_KEY is not set")
    client = AsyncOpenAI(api_key=api_key, base_url=base_url)
    try:
        resp = await client.chat.completions.create(
            model="nvidia/llama-3.1-nemotron-70b-instruct",
            messages=messages,
            tools=tools,
            max_tokens=256,
            timeout=30,
        )
        choice = resp.choices[0]
        return LLMResponse(
            content=choice.message.content or "",
            model=resp.model,
            prompt_tokens=getattr(resp.usage, "prompt_tokens", 0),
            completion_tokens=getattr(resp.usage, "completion_tokens", 0),
            provider="nvidia",
        )
    finally:
        await client.close()


async def route_llm_call(
    messages: list[dict[str, Any]],
    tools: list[dict[str, Any]] | None = None,
    org_id: str | None = None,
    conversation_id: str | None = None,
    plan: str = "free",
) -> LLMResponse:
    """Route a chat call to the right provider for ``plan`` with cross-fallback.

    Tries providers in tier order; on any provider error it tries the next.
    Raises :class:`LLMRouterError` only when every provider fails.

    Only *provider* failures (network, HTTP error, timeout, missing key) trigger
    fallback. Programming errors (AttributeError, TypeError, etc.) are *not*
    caught — they propagate as real bugs instead of being silently swallowed.

    Providers are looked up in the module namespace at call time so that tests
    can monkeypatch ``groq_chat``/``openai_chat``/``nvidia_chat``.
    """
    order = _PROVIDER_ORDER.get(plan, _PROVIDER_ORDER["free"])
    if FORCE_OPENAI and plan == "free":
        order = ("openai",)
    last_error: BaseException | None = None
    for name in order:
        try:
            if name == "groq":
                return await groq_chat(messages, tools)
            if name == "openai":
                return await openai_chat(messages, tools)
            if name == "nvidia":
                return await nvidia_chat(messages, tools)
        except Exception as exc:  # provider down / rate limit / timeout / missing key -> try next
            last_error = exc
            continue
    raise LLMRouterError(
        f"All LLM providers failed for plan {plan!r}; last error: {last_error}"
    ) from last_error


class SafeModeRouter:
    """Degraded-mode wrapper around :func:`route_llm_call`.

    On a total provider failure it returns a cached answer if available, else a
    safe, never-empty fallback message. Never raises and never returns empty.
    """

    def __init__(self, cache: dict[str, str] | None = None):
        self._cache = dict(cache or {})

    async def route(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None = None,
        org_id: str | None = None,
        conversation_id: str | None = None,
        plan: str = "free",
    ) -> LLMResponse:
        try:
            return await route_llm_call(
                messages, tools, org_id, conversation_id, plan
            )
        except LLMRouterError:
            key = _cache_key(messages)
            if key in self._cache:
                return LLMResponse(
                    content=self._cache[key],
                    model="cache",
                    prompt_tokens=0,
                    completion_tokens=0,
                    provider="cache",
                )
            return LLMResponse(
                content="I'm having trouble reaching my assistant right now. Please try again.",
                model="safe-mode",
                prompt_tokens=0,
                completion_tokens=0,
                provider="safe-mode",
            )


def _cache_key(messages: list[dict[str, Any]]) -> str:
    """Stable cache key from the last user message."""
    last = messages[-1] if messages else {}
    content = last.get("content", "") if isinstance(last, dict) else str(last)
    return content.strip().lower()
