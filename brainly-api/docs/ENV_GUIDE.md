# Environment Variables Guide

This document explains every environment variable used by Brainly API, where to get it, and when it's first needed.

**Rule:** Never commit real values to git. This file documents the *names* and *process* only. Real values go in `.env` (which is gitignored).

---

## Core Application

### `ENVIRONMENT`
- **What:** Deployment environment: `development`, `staging`, or `production`.
- **Where:** Set in your hosting platform ([Cloud Run](https://console.cloud.google.com/run), [Cloudflare Workers](https://dash.cloudflare.com/), etc.).
- **Dev vs Prod:** `development` locally; `production` in Cloud Run.
- **First Task:** Run dev server.
- **Free Tier:** N/A.

### `APP_BASE_URL`
- **What:** Public API URL (e.g., `https://api.brainly.dev`).
- **Where:** [Cloud Run](https://console.cloud.google.com/run) → Service URL (after first deploy). For local dev, use `http://localhost:8000`.
- **Dev vs Prod:** Localhost for dev; Cloud Run URL for prod.
- **First Task:** Magic links, webhooks, widget config.
- **Free Tier:** N/A.

### `DASHBOARD_URL`
- **What:** Public dashboard URL (e.g., `https://app.brainly.dev`).
- **Where:** [Cloudflare Pages](https://dash.cloudflare.com/) → Custom Domain.
- **Dev vs Prod:** `http://localhost:5173` for dev; custom domain for prod.
- **First Task:** Email links, OAuth redirects.
- **Free Tier:** N/A.

### `FRONTEND_URL`
- **What:** Widget origin for CORS (e.g., `https://widget.brainly.dev`).
- **Where:** [Cloudflare Workers](https://dash.cloudflare.com/) → Custom Domain.
- **Dev vs Prod:** Localhost for dev; custom domain for prod.
- **First Task:** Widget iframe, CSP.
- **Free Tier:** N/A.

---

## Database

### `DATABASE_URL`
- **What:** Neon Postgres pooled connection string.
- **Where:** [Neon Console](https://console.neon.tech) → Project → Connection Details → **Pooled connection** (port 5432, pgbouncer).
- **Format:** `postgresql://user:pass@ep-xxx.region.aws.neon.tech/dbname?sslmode=require`
- **Dev vs Prod:** Separate Neon projects (`brainly-dev` vs `brainly-prod`).
- **First Task:** Run migrations, start API.
- **Free Tier:** 1 GB storage, 100 CU-hours/mo on Neon free tier.

### `DATABASE_URL_DIRECT`
- **What:** Neon direct connection string (bypasses pgbouncer).
- **Where:** [Neon Console](https://console.neon.tech) → Project → Connection Details → **Direct connection** (port 5433).
- **Format:** `postgresql://user:pass@ep-xxx.region.aws.neon.tech/dbname?sslmode=require`
- **Dev vs Prod:** Separate per project.
- **First Task:** pg_cron jobs, seeding, bulk operations.
- **Free Tier:** Same as above.

---

## Redis / Queue

### `REDIS_URL`
- **What:** Upstash Redis connection string.
- **Where:** [Upstash Console](https://console.upstash.com) → Database → Details → **Redis URL**.
- **Format:** `rediss://:password@host:port` (TLS) or `redis://:password@host:port`
- **Dev vs Prod:** Separate Upstash databases per environment.
- **First Task:** Start arq worker, rate limiting.
- **Free Tier:** 10K req/day, 256 MB storage on Upstash free tier.

---

## LLM Providers

### `OPENAI_API_KEY`
- **What:** OpenAI secret API key.
- **Where:** OpenAI Platform → [API Keys](https://platform.openai.com/api-keys) → "Create new secret key".
- **Dev vs Prod:** Same key works for both (set usage limits in OpenAI dashboard).
- **First Task:** LLM calls for Paid tiers, fallback for Free tier.
- **Free Tier:** $5 trial credit (~33M tokens). Then $0.15/1M in, $0.60/1M out (GPT-4o-mini).
- **Spending Cap:** Set in OpenAI Platform → Settings → Billing → "Usage limits".

### `GROQ_API_KEY`
- **What:** Groq secret API key.
- **Where:** Groq Console → [API Keys](https://console.groq.com/keys) → "Create API Key".
- **Dev vs Prod:** Same key works for both.
- **First Task:** Primary LLM for Free tier, fallback for Starter/Growth tier.
- **Free Tier:** 10 req/min, 100 req/day (cutting Dec 14, 2026).
- **Note:** Monitor usage; will deprecate after cutoff.

### `NVIDIA_API_KEY`
- **What:** NVIDIA NIM secret API key.
- **Where:** [NVIDIA Build](https://build.nvidia.com) → API Keys → "Create API Key".
- **Dev vs Prod:** Same key works for both.
- **First Task:** Primary LLM for Starter tier ($29/mo); added to config in T01.
- **Free Tier:** Covered by $29/mo plan.

### `NVIDIA_BASE_URL`
- **What:** NVIDIA NIM endpoint base URL.
- **Where:** [NVIDIA Build](https://build.nvidia.com) → NIM model endpoint details.
- **Dev vs Prod:** Same base URL for both.
- **First Task:** Primary LLM for Starter tier ($29/mo); added to config in T01.
- **Free Tier:** Covered by $29/mo plan.

### `NVIDIA_API_KEY`
- **What:** NVIDIA NIM secret API key.
- **Where:** [NVIDIA Build](https://build.nvidia.com) → API Keys → "Create API Key".
- **Dev vs Prod:** Same key works for both.
- **First Task:** Primary LLM for Starter tier ($29/mo).
- **Free Tier:** Covered by $29/mo plan.

### `NVIDIA_BASE_URL`
- **What:** NVIDIA NIM endpoint base URL.
- **Where:** [NVIDIA Build](https://build.nvidia.com) → NIM model endpoint details.
- **Dev vs Prod:** Same base URL for both.
- **First Task:** Primary LLM for Starter tier ($29/mo).
- **Free Tier:** Covered by $29/mo plan.

---

## Email

### `RESEND_API_KEY`
- **What:** Resend API key for sending emails.
- **Where:** Resend Console → [API Keys](https://resend.com/api-keys) → "Create API Key".
- **Dev vs Prod:** Use separate API keys per environment (Resend supports multiple).
- **First Task:** Magic links, notifications.
- **Free Tier:** 3,000 emails/month free.
- **Spending Cap:** Resend has no auto-cap; monitor in dashboard.

### `RESEND_DOMAIN`
- **What:** Verified sending domain (e.g., `brainly.dev` or `mail.brainly.dev`).
- **Where:** Resend Console → [Domains](https://resend.com/domains) → Add domain → verify DNS records.
- **Dev vs Prod:** Use subdomain for dev (e.g., `dev.mail.brainly.dev`), root for prod.
- **First Task:** Email delivery (required for sending).
- **Free Tier:** Included in 3K/mo free.

---

## Cloudflare R2

### `R2_ACCOUNT_ID`
- **What:** Cloudflare Account ID.
- **Where:** [Cloudflare Dashboard](https://dash.cloudflare.com) → Right sidebar → "Account ID".
- **Dev vs Prod:** Same account, different buckets.
- **First Task:** File uploads, knowledge ingestion.
- **Free Tier:** N/A (account level).

### `R2_ACCESS_KEY_ID` / `R2_SECRET_ACCESS_KEY`
- **What:** R2 API token credentials (S3-compatible).
- **Where:** [Cloudflare Dashboard](https://dash.cloudflare.com) → R2 → Manage R2 API Tokens → "Create API Token" → Permissions: "Object Read & Write".
- **Dev vs Prod:** Create separate tokens per environment (recommended).
- **First Task:** File uploads, knowledge ingestion.
- **Free Tier:** 10 GB/month free, zero egress fees.

### `R2_BUCKET_NAME`
- **What:** R2 bucket name for uploads.
- **Where:** [Cloudflare Dashboard](https://dash.cloudflare.com) → R2 → Create bucket (e.g., `brainly-uploads-dev`, `brainly-uploads-prod`).
- **Dev vs Prod:** Separate buckets per environment.
- **First Task:** Knowledge ingestion, file storage.
- **Free Tier:** Included in 10 GB/mo free.

---

## Billing - Polar.sh (Global)

### `POLAR_ACCESS_TOKEN`
- **What:** Polar.sh API token for server-side operations.
- **Where:** Polar Dashboard → [Settings → API Keys](https://polar.sh/settings/api-keys) → "Create API Key".
- **Dev vs Prod:** Use separate Polar organizations (sandbox vs live) or separate keys.
- **First Task:** Billing webhooks, checkout sessions.
- **Free Tier:** No monthly fee. 5% + $0.50 per transaction.
- **Pakistan Note:** Pakistan individuals onboard via Stripe Connect Express (30 min setup).

### `POLAR_WEBHOOK_SECRET`
- **What:** Webhook signing secret for verifying Polar webhooks.
- **Where:** Polar Dashboard → [Webhooks](https://polar.sh/settings/webhooks) → "Add Webhook" → copy "Signing Secret".
- **Dev vs Prod:** Separate webhook endpoints per environment.
- **First Task:** Webhook verification.
- **Free Tier:** Included.

---

## Billing - XPay by PostEx (Local PKR)

### `XPAY_API_KEY`
- **What:** XPay merchant API key.
- **Where:** [XPay Merchant Dashboard](https://xpay.postex.com) → API Settings.
- **Dev vs Prod:** Separate merchant accounts (sandbox vs live).
- **First Task:** Local PKR billing (JazzCash, Easypaisa, Raast, Cards).
- **Free Tier:** No free tier. ~2-3% per transaction.
- **Requirements:** NTN (National Tax Number) required for individual track (free, 15-25 min on IRIS portal). 1-3 days approval.

### `XPAY_WEBHOOK_SECRET`
- **What:** XPay webhook secret for verification.
- **Where:** [XPay Merchant Dashboard](https://xpay.postex.com) → Webhook Settings.
- **Dev vs Prod:** Separate per environment.
- **First Task:** Webhook verification.
- **Free Tier:** Included.

---

## WhatsApp

### `WHATSAPP_APP_ID` / `WHATSAPP_APP_SECRET`
- **What:** Meta App credentials for WhatsApp Cloud API.
- **Where:** Meta Developer Console → [My Apps](https://developers.facebook.com/apps/) → Create App → Business → WhatsApp → Settings → Basic.
- **Dev vs Prod:** Use Meta App "Development" mode for dev; switch to "Live" for prod.
- **First Task:** WhatsApp Cloud API integration.
- **Free Tier:** 1,000 free service conversations/month/phone number.
- **Template Approval:** Submit templates (lead_alert, escalation, booking_confirm, order_status, quote) via Meta Business Manager — allow 24-48 hours.

### `WHATSAPP_WEBHOOK_VERIFY_TOKEN`
- **What:** Random string you choose for webhook verification.
- **Where:** [Meta Developer Console](https://developers.facebook.com/apps/) → Webhook configuration (any random string, e.g., `openssl rand -hex 16`).
- **Dev vs Prod:** Different tokens per environment.
- **First Task:** WhatsApp webhook setup.
- **Free Tier:** N/A.

---

## Analytics

### `POSTHOG_API_KEY`
- **What:** PostHog project API key.
- **Where:** PostHog → Project Settings → [API Keys](https://app.posthog.com/project/settings) → "Project API Key".
- **Dev vs Prod:** Separate PostHog projects per environment (self-hosted on Neon).
- **First Task:** Analytics events.
- **Free Tier:** Unlimited events on self-hosted PostHog (runs on Neon).

### `POSTHOG_HOST`
- **What:** Self-hosted PostHog instance URL.
- **Where:** Neon → PostHog service URL (e.g., `https://posthog.brainly.dev` or internal Neon hostname).
- **Dev vs Prod:** Separate instances.
- **First Task:** Analytics.
- **Free Tier:** Unlimited on Neon.

---

## Observability

### `SENTRY_DSN`
- **What:** Sentry DSN for error tracking.
- **Where:** [Sentry](https://sentry.io) → Project → Settings → Client Keys (DSN) → copy "Public DSN".
- **Dev vs Prod:** Separate Sentry projects per environment.
- **First Task:** Error tracking.
- **Free Tier:** 5,000 errors/month, 10,000 traces/month free.

### `LOGFIRE_TOKEN`
- **What:** Logfire write token for traces/metrics.
- **Where:** [Logfire](https://logfire.pydantic.dev) → Project → Settings → "Write Token".
- **Dev vs Prod:** Separate Logfire projects per environment.
- **First Task:** Traces, metrics.
- **Free Tier:** Included in Sentry free tier (Logfire is part of Sentry now).

---

## Auth & Security

### `JWT_SECRET`
- **What:** HS256 secret for signing access tokens (15-min expiry).
- **Generate:** `openssl rand -hex 32`
- **Dev vs Prod:** **Different secrets per environment.**
- **First Task:** Auth, widget tokens.
- **Free Tier:** N/A.

### `JWT_REFRESH_SECRET`
- **What:** HS256 secret for signing refresh tokens (30-day expiry).
- **Generate:** `openssl rand -hex 32`
- **Dev vs Prod:** **Different secrets per environment.**
- **First Task:** Auth (refresh tokens).
- **Free Tier:** N/A.

### `WIDGET_TOKEN_SECRET`
- **What:** HMAC key for signing widget tokens (org-scoped).
- **Generate:** `openssl rand -hex 32`
- **Dev vs Prod:** **Different secrets per environment.**
- **First Task:** Widget API auth.
- **Free Tier:** N/A.

### `ENCRYPTION_KEY`
- **What:** Fernet key for encrypting WhatsApp access tokens in database.
- **Generate:** Python: `from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())`
- **Dev vs Prod:** **Different keys per environment.**
- **First Task:** WhatsApp channel storage.
- **Free Tier:** N/A.

---

## Embeddings

### `EMBEDDING_MODEL`
- **What:** Sentence-transformers model name.
- **Default:** `sentence-transformers/all-MiniLM-L6-v2` (384-dim, CPU, fast).
- **Dev vs Prod:** Same.
- **First Task:** Local embeddings.
- **Free Tier:** Runs locally, $0.

### `EMBEDDING_DIM`
- **What:** Embedding dimension (must match model).
- **Default:** `384` for all-MiniLM-L6-v2.
- **Dev vs Prod:** Same.
- **First Task:** Vector search, pgvector index.
- **Free Tier:** N/A.

---

## App Secret

### `APP_SECRET_KEY`
- **What:** General application secret key (used for various crypto operations).
- **Generate:** `openssl rand -hex 32`
- **Dev vs Prod:** **Different secrets per environment.**
- **First Task:** General app secret.
- **Free Tier:** N/A.

---

## Checklist

Copy this checklist to track your setup progress:

- [ ] `ENVIRONMENT` — Set to `development` locally
- [ ] `APP_BASE_URL` — `http://localhost:8000` for dev
- [ ] `DASHBOARD_URL` — `http://localhost:5173` for dev
- [ ] `FRONTEND_URL` — `http://localhost:5174` for dev (widget)
- [ ] `DATABASE_URL` — Neon pooled connection string
- [ ] `DATABASE_URL_DIRECT` — Neon direct connection string
- [ ] `REDIS_URL` — Upstash Redis URL
- [ ] `OPENAI_API_KEY` — OpenAI API key
- [ ] `GROQ_API_KEY` — Groq API key
- [ ] `NVIDIA_API_KEY` — NVIDIA NIM API key
- [ ] `NVIDIA_BASE_URL` — NVIDIA NIM base URL
- [ ] `RESEND_API_KEY` — Resend API key
- [ ] `RESEND_DOMAIN` — Verified sending domain
- [ ] `R2_ACCOUNT_ID` — Cloudflare Account ID
- [ ] `R2_ACCESS_KEY_ID` — R2 access key
- [ ] `R2_SECRET_ACCESS_KEY` — R2 secret key
- [ ] `R2_BUCKET_NAME` — R2 bucket name
- [ ] `POLAR_ACCESS_TOKEN` — Polar API token (prod only)
- [ ] `POLAR_WEBHOOK_SECRET` — Polar webhook secret (prod only)
- [ ] `XPAY_API_KEY` — XPay API key (prod only, needs NTN)
- [ ] `XPAY_WEBHOOK_SECRET` — XPay webhook secret (prod only)
- [ ] `WHATSAPP_APP_ID` — Meta App ID
- [ ] `WHATSAPP_APP_SECRET` — Meta App Secret
- [ ] `WHATSAPP_WEBHOOK_VERIFY_TOKEN` — Random string for webhook
- [ ] `POSTHOG_API_KEY` — PostHog project API key
- [ ] `POSTHOG_HOST` — Self-hosted PostHog URL
- [ ] `SENTRY_DSN` — Sentry DSN
- [ ] `LOGFIRE_TOKEN` — Logfire write token
- [ ] `JWT_SECRET` — `openssl rand -hex 32`
- [ ] `JWT_REFRESH_SECRET` — `openssl rand -hex 32`
- [ ] `WIDGET_TOKEN_SECRET` — `openssl rand -hex 32`
- [ ] `ENCRYPTION_KEY` — `python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"`
- [ ] `EMBEDDING_MODEL` — `sentence-transformers/all-MiniLM-L6-v2`
- [ ] `EMBEDDING_DIM` — `384`
- [ ] `APP_SECRET_KEY` — `openssl rand -hex 32`

---

## Order of Setup (Recommended)

1. **Core:** `ENVIRONMENT`, `APP_BASE_URL`, `DASHBOARD_URL`, `FRONTEND_URL`
2. **Database:** `DATABASE_URL`, `DATABASE_URL_DIRECT` (create Neon project first)
3. **Redis:** `REDIS_URL` (create Upstash database)
4. **Secrets:** Generate all `*_SECRET` and `*_KEY` values with `openssl rand -hex 32`
5. **LLM:** `OPENAI_API_KEY`, `GROQ_API_KEY`, `NVIDIA_API_KEY`, `NVIDIA_BASE_URL`
6. **Email:** `RESEND_API_KEY`, `RESEND_DOMAIN` (verify DNS)
7. **Storage:** `R2_ACCOUNT_ID`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`, `R2_BUCKET_NAME`
8. **Analytics/Observability:** `POSTHOG_*`, `SENTRY_DSN`, `LOGFIRE_TOKEN`
9. **Billing (prod only):** `POLAR_*`, `XPAY_*`
10. **WhatsApp (prod only):** `WHATSAPP_*`

Start with items 1-5 to run the dev server and tests. Add the rest as you implement features that need them.