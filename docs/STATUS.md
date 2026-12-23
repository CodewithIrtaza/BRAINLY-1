# Project Status — Brainly

_Last updated: 2026-12-23_

## Task Board (from docs/TASKS.md)

| Task ID | Title | Status | Assignee | Started | Done |
|---------|-------|--------|----------|---------|------|
| — | (no tasks defined yet) | — | — | — | — |

## Environment Health

| Service | Purpose | Status | Last Check | Notes |
|---------|---------|--------|------------|-------|
| Neon Postgres + pgvector | Primary DB, vector search | not needed yet | — | Free tier: 1 GB, 100 CU-hrs/mo |
| Google Cloud Run | API hosting (FastAPI containers) | not needed yet | — | Always-free: 2M req/mo |
| Cloudflare Pages | Dashboard hosting (React/Vite) | not needed yet | — | Unlimited sites, 500 builds/mo |
| Cloudflare Workers | Widget hosting (Vanilla TS) | not needed yet | — | 100K req/day free |
| Cloudflare R2 | File storage (PDFs, uploads) | not needed yet | — | 10 GB/mo free, zero egress |
| Upstash Redis | Task queue (arq) + cache + rate limit | not needed yet | — | 10K req/day, 256 MB free |
| OpenAI GPT-4o-mini | Primary LLM (Paid tiers) | not needed yet | — | $5 trial credit |
| Groq Llama-3.1 | Primary LLM (Free tier), fallback | not needed yet | — | 10 req/min, 100 req/day (cutting Dec 14, 2026) |
| sentence-transformers (local) | Embeddings (CPU, self-hosted) | not needed yet | — | Runs in API container, $0 |
| Meta WhatsApp Cloud API | WhatsApp channel | not needed yet | — | 1K free service convos/mo/number |
| Resend | Transactional email | not needed yet | — | 3K/mo free |
| Polar.sh | Global billing (MoR) | not needed yet | — | 5% + $0.50/txn, no monthly fee |
| XPay by PostEx | Local PKR billing | not needed yet | — | ~2-3%, no free tier, needs NTN |
| PostHog (self-hosted on Neon) | Product analytics + feature flags | not needed yet | — | Unlimited on Neon |
| Sentry + Logfire | Error tracking + performance monitoring | not needed yet | — | 5K errors, 10K traces/mo free |
| pg_cron (on Neon) | Scheduled jobs (sync, retrain, digests) | not needed yet | — | Runs on Neon compute |

## Active Blockers

| Blocker | Since | Impact | Workaround |
|---------|-------|--------|------------|
| (none) | — | — | — |

## Key Metrics (Target → Current)

| Metric | Target (90 days) | Current | Source |
|--------|------------------|---------|--------|
| Activation Rate | ≥ 40% | — | `widget_installed = true` + `knowledge_sources ≥ 1` |
| Weekly Retention | ≥ 60% | — | Org has ≥ 1 conversation/week |
| Resolution Rate | ≥ 50% | — | `escalated = false` + `user_feedback ≠ negative` |
| Lead Capture Rate | ≥ 20% | — | `lead_captured = true` |
| Time to Value | ≤ 10 min | — | Onboarding funnel timestamps |
| COGS per Org | ≤ $2/mo | — | Actual infra bills / active orgs |
| Paying Orgs | ≥ 10 | — | Polar/XPay webhooks |
| NPS | ≥ 40 | — | In-app microsurvey Day 30/60/90 |

## Version & Deploy Info

| Item | Value |
|------|-------|
| API Version | 1.0.0 (not deployed) |
| Dashboard Version | 1.0.0 (not deployed) |
| Widget Version | 1.0.0 (not deployed) |
| Last Deploy | — |
| Deploy Commit | — |