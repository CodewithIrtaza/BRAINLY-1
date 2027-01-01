"""Unit tests for the LLM router (T06).

Covers the tier-aware routing contract:
- free: Groq primary -> OpenAI fallback on ProviderError
- starter: NVIDIA primary -> Groq fallback
- growth: OpenAI primary -> Groq fallback
- FORCE_OPENAI flag sends free tier directly to OpenAI
- SafeModeRouter: cached answer on error, safe-mode fallback when cache empty

No real LLM keys are needed: provider chat functions are monkeypatched with
deterministic fakes. No external service is called.
"""

from types import SimpleNamespace

import pytest

from app.services.llm import router


class ProviderError(Exception):
    """Raised by a fake provider: rate limit / API error / timeout."""


def _fake_response(provider, content, model="fake-model", prompt_tokens=5, completion_tokens=8):
    return router.LLMResponse(
        content=content,
        model=model,
        prompt_tokens=prompt_tokens,
        completion_tokens=completion_tokens,
        provider=provider,
    )


@pytest.fixture
def _no_keys(monkeypatch):
    """Ensure no real provider keys leak into settings during tests."""
    monkeypatch.setattr(router.settings, "GROQ_API_KEY", "")
    monkeypatch.setattr(router.settings, "OPENAI_API_KEY", "")
    monkeypatch.setattr(router.settings, "NVIDIA_API_KEY", "")
    monkeypatch.setattr(router.settings, "NVIDIA_BASE_URL", "")


@pytest.fixture
def fakes(_no_keys, monkeypatch):
    """Replace provider chat functions with recordable, configurable fakes.

    Each test gets fresh closures, so per-test flags (e.g. raise_error) never
    leak into another test.
    """
    calls = SimpleNamespace(groq=None, openai=None, nvidia=None)
    flags = SimpleNamespace(groq=False, nvidia=False, openai=False)

    async def groq_chat(messages, tools=None):
        calls.groq = (messages, tools)
        if flags.groq:
            raise ProviderError("Groq rate limited")
        return _fake_response("groq", "groq answer")

    async def openai_chat(messages, tools=None):
        calls.openai = (messages, tools)
        if flags.openai:
            raise ProviderError("OpenAI down")
        return _fake_response("openai", "openai answer")

    async def nvidia_chat(messages, tools=None):
        calls.nvidia = (messages, tools)
        if flags.nvidia:
            raise ProviderError("NVIDIA down")
        return _fake_response("nvidia", "nvidia answer")

    monkeypatch.setattr(router, "groq_chat", groq_chat)
    monkeypatch.setattr(router, "openai_chat", openai_chat)
    monkeypatch.setattr(router, "nvidia_chat", nvidia_chat)
    return SimpleNamespace(calls=calls, flags=flags)


def _force_openai(monkeypatch, value=True):
    monkeypatch.setattr(router, "FORCE_OPENAI", value)


@pytest.mark.asyncio
async def test_free_groq_primary_falls_back_to_openai(fakes):
    """Free tier: Groq errors -> OpenAI returns a non-empty answer."""
    fakes.flags.groq = True
    resp = await router.route_llm_call([{"role": "user", "content": "hours?"}], plan="free")
    assert resp.provider == "openai"
    assert resp.content == "openai answer"
    assert fakes.calls.groq is not None
    assert fakes.calls.openai is not None


@pytest.mark.asyncio
async def test_free_groq_success_no_fallback(fakes):
    """Free tier: Groq succeeds -> OpenAI is never called."""
    resp = await router.route_llm_call([{"role": "user", "content": "hours?"}], plan="free")
    assert resp.provider == "groq"
    assert resp.content == "groq answer"
    assert fakes.calls.groq is not None
    assert fakes.calls.openai is None


@pytest.mark.asyncio
async def test_free_force_openai_skips_groq(fakes, monkeypatch):
    """FORCE_OPENAI=True -> free tier calls OpenAI directly, Groq never called."""
    _force_openai(monkeypatch, True)
    resp = await router.route_llm_call([{"role": "user", "content": "hours?"}], plan="free")
    assert resp.provider == "openai"
    assert fakes.calls.openai is not None
    assert fakes.calls.groq is None


@pytest.mark.asyncio
async def test_starter_primary_nvidia_fallback_groq(fakes, monkeypatch):
    """Starter tier: NVIDIA primary -> Groq fallback on error."""
    fakes.flags.nvidia = True
    resp = await router.route_llm_call([{"role": "user", "content": "hours?"}], plan="starter")
    assert resp.provider == "groq"
    assert fakes.calls.nvidia is not None
    assert fakes.calls.groq is not None


@pytest.mark.asyncio
async def test_growth_primary_openai_fallback_groq(fakes, monkeypatch):
    """Growth tier: OpenAI primary -> Groq fallback on error."""
    fakes.flags.openai = True
    resp = await router.route_llm_call([{"role": "user", "content": "hours?"}], plan="growth")
    assert resp.provider == "groq"
    assert fakes.calls.openai is not None
    assert fakes.calls.groq is not None


@pytest.mark.asyncio
async def test_all_providers_fail_raises(fakes, monkeypatch):
    """Every provider errors -> LLMRouterError, never a silent empty answer."""

    async def boom(messages, tools=None):
        raise ProviderError("down")

    monkeypatch.setattr(router, "groq_chat", boom)
    monkeypatch.setattr(router, "openai_chat", boom)
    monkeypatch.setattr(router, "nvidia_chat", boom)
    with pytest.raises(router.LLMRouterError):
        await router.route_llm_call([{"role": "user", "content": "x"}], plan="free")


class TestSafeModeRouter:
    """Degraded mode: cached answer on error, safe-mode fallback when empty."""

    @pytest.mark.asyncio
    async def test_returns_cached_answer_on_error(self, fakes):
        # Both free-tier providers must fail for SafeModeRouter to engage.
        fakes.flags.groq = True
        fakes.flags.openai = True
        safe = router.SafeModeRouter(cache={"hours?": "cached hours answer"})
        resp = await safe.route([{"role": "user", "content": "hours?"}], plan="free")
        assert resp.provider == "cache"
        assert resp.content == "cached hours answer"

    @pytest.mark.asyncio
    async def test_safe_mode_fallback_when_cache_empty(self, fakes):
        fakes.flags.groq = True
        fakes.flags.openai = True
        safe = router.SafeModeRouter(cache={})
        resp = await safe.route([{"role": "user", "content": "hours?"}], plan="free")
        assert resp.provider == "safe-mode"
        assert "trouble" in resp.content.lower()
        assert resp.content  # never empty

    @pytest.mark.asyncio
    async def test_returns_real_answer_when_healthy(self, fakes):
        safe = router.SafeModeRouter(cache={})
        resp = await safe.route([{"role": "user", "content": "hours?"}], plan="free")
        assert resp.provider == "groq"
        assert resp.content == "groq answer"


class TestMonitorGroq:
    """Quota monitor: healthy -> True/exit 0; 429 -> False; no key -> SKIP exit 0."""

    @pytest.mark.asyncio
    async def test_quota_healthy_returns_true(self):
        import scripts.monitor_groq as monitor

        async def fake_create(**kw):
            return SimpleNamespace(usage=SimpleNamespace(total_tokens=1))

        client = SimpleNamespace(
            chat=SimpleNamespace(completions=SimpleNamespace(create=fake_create))
        )
        assert await monitor.check_groq_quota(client) is True

    @pytest.mark.asyncio
    async def test_quota_429_returns_false(self):
        import scripts.monitor_groq as monitor

        async def fake_create(**kw):
            exc = Exception("rate limited")
            exc.status_code = 429
            raise exc

        client = SimpleNamespace(
            chat=SimpleNamespace(completions=SimpleNamespace(create=fake_create))
        )
        assert await monitor.check_groq_quota(client) is False

    def test_no_key_prints_skip_and_exit_zero(self, monkeypatch, capsys):
        import scripts.monitor_groq as monitor

        real_getenv = __import__("os").environ.get

        def fake_getenv(k, default=None):
            if k == "GROQ_API_KEY":
                return ""
            return real_getenv(k, default)

        monkeypatch.setattr("os.getenv", fake_getenv)
        import asyncio

        code = asyncio.run(monitor.main())
        out = capsys.readouterr().out
        assert code == 0
        assert "SKIP" in out
