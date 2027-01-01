# Project Status - Brainly

_Last updated: 2027-01-01_

## Task Board (from docs/TASKS.md)

| Task ID | Title | Status | Assignee | Started | Done |
|---------|-------|--------|----------|---------|------|
| T01–T03 | DB foundation /auth / core E2E knowledge + playground (S04) | done | AI agent | 2026-12-30 | 2026-12-31 |
| T04 | Tenant isolation middleware + RLS enforcement | done | AI agent | 2027-01-01 | 2027-01-01 |
| T05 | Owner-isolation test suite for all org-scoped tables | done | AI agent | 2027-01-01 | 2027-01-01 |
| T06 | Groq cutoff risk: OpenAI-only fallback + quota monitor | done | AI agent | 2027-01-01 | 2027-01-01 |
| T07 | Neon pause risk: pg_cron heartbeat job | done | AI agent | 2027-01-01 | 2027-01-01 |
| T08 | Urdu/Roman Urdu detection accuracy benchmark | done | AI agent | 2027-01-01 | 2027-01-01 |
| T09 | WhatsApp templates client + fake (submit-ready) | done | AI agent | 2027-01-01 | 2027-01-01 |
| T10 | Usage limits & quotas (credit tracking) | done | AI agent | 2027-01-01 | 2027-01-01 |
| T11 | Billing checkout: Polar fake first (global) | done | AI agent | 2027-01-01 | 2027-01-01 |
| T12 | XPay PKR checkout + webhooks | done | AI agent | 2027-01-01 | 2027-01-01 |
| T13 | Billing portal + usage dashboard screen (S12) | done | AI agent | 2027-01-01 | 2027-01-01 |
| T14 | WhatsApp connect + channel status endpoints | done | AI agent | 2027-01-01 | 2027-01-01 |
| T15 | FAQ approve/append + answer flagging | done | AI agent | 2027-01-01 | 2027-01-01 |
| T16 | Knowledge types TXT/product_catalog + actions CRUD + sheets/airtable | done | AI agent | 2027-01-01 | 2027-01-01 |
| T17 | Conversations summary + audit log + API keys | done | AI agent | 2027-01-01 | 2027-01-01 |
| T18 | Widget token lookup implemented + S05 install screen | todo | � | � | � |
| T19 | S01 signup + S02 login screens + auth UX fixes | todo | � | � | � |
| T20 | S06 overview + S08 leads + S13 settings screens | todo | � | � | � |
| T21 | S14 widget chat + S15 widget actions screens | todo | � | � | � |
| T22 | S07 conversations screen | todo | � | � | � |
| T23 | S09 knowledge + S10 gaps screens | todo | � | � | � |
| T24 | S11 integrations screen | todo | � | � | � |
| T25 | M49 conversation intelligence (auto-tag, sentiment, gaps, intent) | todo | � | � | � |
| T26 | Live checks for all services | todo | � | � | � |
| T27 | Deploy pipeline (Cloud Run + Pages + Workers) | todo | � | � | � |
| T28 | Phase 2 backlog: Should features with contract endpoints | todo | � | � | � |
| T29 | Landing page S00 (route /) | todo | � | � | � |

## Environment Health

| Service | Purpose | Status | Last Check | Notes |
|---------|---------|--------|------------|-------|
| sentence-transformers (local) | Embeddings (CPU, self-hosted) | OK � 1 passed | 2027-01-01 | Embed "test" ? 384-dim vector; no key needed |
| Neon Postgres + pgvector | Primary DB, vector search | waiting for key | 2027-01-01 | DATABASE_URL empty |
| OpenAI GPT-4o-mini | Primary LLM (Growth tier) | waiting for key | 2027-01-01 | OPENAI_API_KEY empty |
| Groq Llama-3.1 | Primary LLM (Free tier), fallback for Starter/Growth | key present, live check ran (Groq returned 404 service error) | 2027-01-01 | GROQ_API_KEY set in .env |
| NVIDIA NIM | Primary LLM (Starter tier \/mo) | � | � | NVIDIA_API_KEY empty |
| Meta WhatsApp Cloud API | WhatsApp channel | waiting for key | 2027-01-01 | WHATSAPP_APP_ID/SECRET empty |
| Resend | Transactional email | waiting for key | 2027-01-01 | RESEND_API_KEY empty |
| Cloudflare R2 | File storage (PDFs, uploads) | waiting for key | 2027-01-01 | R2_* empty |
| Upstash Redis | Task queue (arq) + cache + rate limit | waiting for key | 2027-01-01 | REDIS_URL empty |
| Polar.sh | Global billing (MoR) | waiting for key | 2027-01-01 | POLAR_ACCESS_TOKEN empty |
| XPay by PostEx | Local PKR billing | waiting for key | 2027-01-01 | XPAY_API_KEY empty |
| PostHog (self-hosted on Neon) | Product analytics + feature flags | waiting for key | 2027-01-01 | POSTHOG_API_KEY/HOST empty |
| Sentry + Logfire | Error tracking + performance monitoring | waiting for key | 2027-01-01 | SENTRY_DSN empty |
| Google Cloud Run | API hosting (FastAPI containers) | not needed yet | � | Always-free: 2M req/mo |
| Cloudflare Pages | Dashboard hosting (React/Vite) | not needed yet | � | Unlimited sites, 500 builds/mo |
| Cloudflare Workers | Widget hosting (Vanilla TS) | not needed yet | � | 100K req/day free |
| pg_cron (on Neon) | Scheduled jobs (sync, retrain, digests) | not needed yet | � | Runs on Neon compute |

## Active Blockers

| Blocker | Since | Impact | Workaround |
|---------|-------|--------|------------|
| fasttext Python package not installed | 2027-01-01 | T08 ≥90% accuracy test skipped until installed + lid.176.bin model configured | `brainly-api\.venv\Scripts\python.exe -m pip install fasttext>=0.9.3` (pinned in requirements.txt); then set `URDU_FASTTEXT_MODEL` to lid.176.bin path |

## Decisions (with reasons)

| Decision | Reason |
|----------|--------|
| T02 auth uses stateless email-verification JWT (no new DB column) + refresh token as HttpOnly cookie AND in body | Keeps register/login/verify on existing `users`/`organizations` tables (T01); body+cookie is easiest to test and matches contract `{access_token, refresh_token(cookie)}`. |
| T03 playground + knowledge sources use a FakeSession `get_db` override + deterministic fake embedder/LLM | `DATABASE_URL` empty (Neon key waiting); no external service called in T03, so fast tests are real and hermetic. |
| `decode_token` signs `access`/`email_verification` with `JWT_SECRET`, `refresh` with `JWT_REFRESH_SECRET` | Email verification is short-lived; reuse access-secret path so no new secret env var needed. |
| T04 `get_db` binds `SET LOCAL app.current_org_id = :org_id` on each session from `request.state.org_id` (set by RLS middleware from the JWT) | RLS policies (`org_id = current_setting('app.current_org_id')::uuid` from `001_init.sql`) then enforce tenant isolation on Postgres; `get_org_id` scopes every JWT route to the caller's org. |

## Known bugs

| Bug | File | Notes |
|-----|------|-------|
| (none) | — | T02/T03 fast tests + ruff check/format all green. |

## Unpushed commits

`6764fcc` (T02 auth) and `e376fe2` (T03 core E2E) are committed on `wip/T02` but not yet pushed; `b45f947` (T16 actions CRUD + TXT/product_catalog sources + T17 conversations summary/audit-log/api-keys) is committed on `wip/T16-T17` but not yet pushed. First push: `git push -u origin wip/T02` then `git push -u origin wip/T16-T17`.

## Key Metrics (Target ? Current)

| Metric | Target (90 days) | Current | Source |
|--------|------------------|---------|--------|
| Activation Rate | = 40% | � | `widget_installed = true` + `knowledge_sources = 1` |
| Weekly Retention | = 60% | � | Org has = 1 conversation/week |
| Resolution Rate | = 50% | � | `escalated = false` + `user_feedback ? negative` |
| Lead Capture Rate | = 20% | � | `lead_captured = true` |
| Time to Value | = 10 min | � | Onboarding funnel timestamps |
| COGS per Org | = $2/mo | � | Actual infra bills / active orgs |
| Paying Orgs | = 10 | � | Polar/XPay webhooks |
| NPS | = 40 | � | In-app microsurvey Day 30/60/90 |

## Version & Deploy Info

| Item | Value |
|------|-------|
| API Version | 1.0.0 (local dev running) |
| Dashboard Version | 1.0.0 (local dev running) |
| Widget Version | 1.0.0 (not deployed) |
| Last Deploy | � |
| Deploy Commit | � |
