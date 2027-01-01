# Brainly - Technical Design Document

> Generated from PRD.md — every Must feature maps to a diagram, endpoint, or component below.

---

## 1. Stack

| Layer | Choice | Justification (1 line) | Rejected Alternative | Free-Tier Limit Check |
|-------|--------|------------------------|----------------------|----------------------|
| **API Runtime** | Google Cloud Run (FastAPI containers) | Always-free: 2M req/mo, 360K GB-sec, 180K vCPU-sec; full Python deps; 24/7 no sleep | Railway/Render (sleep on free, insufficient CPU) | ✅ Covers ~50 orgs at 5K credits/mo |
| **Dashboard Hosting** | Cloudflare Pages (React/Vite) | Unlimited sites, 500 builds/mo, global CDN, zero config | Vercel (build limits, no Workers KV on free) | ✅ Unlimited |
| **Widget Hosting** | Cloudflare Workers (Vanilla TS) | 100K req/day free, KV for config, edge latency <50ms globally | Netlify Edge Functions (125K req/mo, less generous) | ✅ 100K req/day = ~3K widget loads/day |
| **Primary DB** | Neon Postgres + pgvector | 1 GB storage, 100 CU-hours/mo free; branching for preview deploys; pgvector built-in | Supabase (500 MB, no branching on free, pauses after 1 wk inactivity) | ✅ 1 GB covers ~100 orgs with embeddings |
| **Vector Search** | pgvector on Neon (HNSW index) | Runs in same DB, no extra infra, hybrid search (BM25 + vector) | Pinecone (free tier 100K vectors, separate network hop) | ✅ Included in Neon free |
| **Embeddings** | sentence-transformers/all-MiniLM-L6-v2 (CPU, self-hosted) | $0, ~200 texts/sec/core, runs in API container | OpenAI text-embedding-3-small ($0.02/1M tok, network latency) | ✅ Zero cost |
| **Primary LLM (Free Tier)** | Groq Llama-3.1-70B/8B | Free tier 10 req/min, 100 req/day (cutting Dec 14, 2026) | Together AI (rate limited, less reliable) | ⚠️ Monitor; will deprecate |
| **Primary LLM (Starter $29)** | NVIDIA NIM | $29/mo plan; work email API key | OpenAI GPT-4o-mini (too costly for Starter margin) | — |
| **Primary LLM (Growth $79)** | OpenAI GPT-4o-mini | $0.15/1M in, $0.60/1M out; $5 trial credit; best Urdu/Roman Urdu | Anthropic Claude 3.5 Haiku (no Pakistan billing, higher cost) | ✅ $5 credit = ~33M tokens |
| **Fallback LLM** | Cross-fallback: Free→OpenAI, Starter→Groq, Growth→Groq | Cross-fallback on error/quota | — | ✅ Cost-controlled |
| **Task Queue** | arq + Upstash Redis | Serverless Redis: 10K req/day, 256 MB free; arq for async jobs | Celery + Redis (needs persistent worker) | ✅ 10K req/day = 300K/mo |
| **Email** | Resend | 3K emails/mo free; React Email templates; webhook for delivery status | SendGrid (100/day free, complex setup) | ✅ 3K/mo = ~100 emails/org |
| **File Storage** | Cloudflare R2 | 10 GB/mo free, zero egress fees, S3-compatible | AWS S3 (egress costs, 5 GB free only 12 mo) | ✅ 10 GB covers uploads |
| **Auth** | fastapi-users (self-hosted) | Email/password, OAuth, magic link, 2FA, RBAC; no vendor lock-in | Clerk/Auth0 (seat limits, cost at scale) | ✅ Free, unlimited users |
| **Analytics** | PostHog (self-hosted on Neon) | Unlimited events, feature flags, session replay; owns data | Mixpanel/Amplitude (MTU limits, $$) | ✅ Free on Neon |
| **Observability** | Sentry + Logfire | 5K errors/mo, 10K traces/mo free; OpenTelemetry native | Datadog (no real free tier) | ✅ Free tier sufficient |
| **WhatsApp** | Meta Cloud API | 1,000 free service conversations/mo/number; official API | Twilio (expensive, middleman) | ✅ 1K free convos |
| **Global Billing** | Polar.sh | 5% + $0.50/txn, no monthly fee; Pakistan individual via Stripe Connect Express | Stripe (no Pakistan direct), Paddle (higher fees) | ✅ No monthly fee |
| **Local PKR Billing** | XPay by PostEx | JazzCash, Easypaisa, Raast, Cards, Bank; ~2-3% total; needs NTN | JazzCash direct (complex, no subscriptions) | ❌ No free tier |

**Docs URLs checked (2026-12-23):**
- Cloud Run: https://cloud.google.com/run/docs/quotas
- Neon: https://neon.tech/docs/introduction/limits
- Cloudflare Workers: https://developers.cloudflare.com/workers/platform/limits/
- Upstash: https://docs.upstash.com/redis/features/free-tier
- Resend: https://resend.com/pricing
- Polar.sh: https://docs.polar.sh/
- Meta WhatsApp Cloud API: https://developers.facebook.com/docs/whatsapp/cloud-api

---

## 1.5 AI Integration (Explicit Layer)

| Capability | Implementation | Where It Lives |
|------------|----------------|----------------|
| **Primary LLM (Free Tier)** | Groq Llama-3.1-70B/8B (free tier, same interface) | `services/llm/groq_client.py` + `router.py` |
| **Primary LLM (Starter $29)** | NVIDIA NIM (chat completions, streaming) | `services/llm/nvidia_client.py` + `router.py` |
| **Primary LLM (Growth $79)** | OpenAI GPT-4o-mini (chat completions, streaming, structured output via Instructor) | `services/llm/openai_client.py` + `router.py` |
| **Fallback LLM** | Cross-fallback: Free→OpenAI, Starter→Groq, Growth→Groq on error | `services/llm/router.py` (tier-aware routing) |
| **Embeddings** | `sentence-transformers/all-MiniLM-L6-v2` (CPU, batch encode, 384-dim) | `services/embeddings/local_embedder.py` |
| **Vector Search** | pgvector HNSW index on `document_chunks.embedding` + hybrid BM25 (tsvector) | `services/knowledge/search.py` |
| **RAG Pipeline** | Retrieve top-k (vector + BM25) → rerank → inject into system prompt → stream with citations | `services/widget/conversation.py` → `streaming.py` |
| **Prompt Engineering** | Per-language system prompts (En/Ur/Ur-Roman), few-shot examples, guardrails, JSON schema for actions | `services/llm/prompts.py` |
| **Structured Output** | Instructor (Pydantic) for: lead extraction, action params, FAQ generation, confidence scoring | `services/llm/router.py` + action handlers |
| **Streaming** | SSE from FastAPI → Cloudflare Workers → browser; token-level flush, citation injection at end | `services/widget/streaming.py` |
| **Guardrails** | Prompt injection detection (heuristic + LLM classifier), PII redaction (presidio-lite), banned keywords, competitor blocking | `services/llm/guardrails.py` |
| **Token/Credit Accounting** | Per-message `usage.completion_tokens + prompt_tokens` → credits charged → `usage_events` table | `services/llm/router.py` (wraps every call) |
| **Language Detection** | FastText lid.176.bin (176 lang, <1ms) + Urdu/Roman Urdu heuristics (Unicode ranges, common words) | `utils/urdu.py` |
| **Transliteration** | Custom rule-based Urdu ↔ Roman Urdu (no external API, works offline) | `utils/urdu.py` |

**No separate AI services, no GPU, no model hosting.** All AI is stateless HTTP calls from the API container + local CPU embeddings.

### Tier-Aware Model Routing (in `services/llm/router.py`)

```python
async def route_llm_call(messages, tools, org_id, conversation_id):
    org = await get_org(org_id)

    # FREE TIER (500 credits/mo): Groq primary — $0 cost
    if org.plan == "free":
        try:
            return await groq_chat(messages, tools)      # Llama-3.1-70B/8B
        except (RateLimitError, APIError, Timeout):
            return await openai_chat(messages, tools)    # Emergency fallback

    # STARTER TIER ($29/mo): NVIDIA NIM primary
    if org.plan == "starter":
        try:
            return await nvidia_chat(messages, tools)    # NVIDIA NIM
        except (RateLimitError, APIError, Timeout):
            return await groq_chat(messages, tools)      # Fallback

    # GROWTH TIER ($79/mo): OpenAI primary — best quality
    try:
        return await openai_chat(messages, tools)        # GPT-4o-mini
    except (RateLimitError, APIError, Timeout):
        return await groq_chat(messages, tools)          # Fallback
```

**Cost Logic:**
- Free users → Groq (free tier) = $0
- Starter users → NVIDIA NIM = covered by $29/mo plan
- Growth users → OpenAI GPT-4o-mini = ~$2.50/mo
- Credits charged per message (1 credit) regardless of model

---

## 2. Tenancy and Auth

### Tenant Model (MVP)
- **Single-user per account** — one login = one business (org). `org_id` = `user_id` in MVP.
- **Phase 2** adds `organizations` table with `members` (roles: Owner, Admin, Editor, Viewer, Agent).

### Request-to-Tenant Binding
| Layer | Mechanism |
|-------|-----------|
| **Dashboard API** | JWT access token (short-lived, 15 min) + refresh token (HTTP-only cookie). `fastapi-users` extracts `current_user: User` → `org_id = user.id` (MVP) or `user.org_id` (Phase 2). |
| **Widget API** | Public endpoint `POST /api/v1/widget/conversations` takes `widget_token` (org-scoped, HMAC-signed). Verified via `widget_tokens` table → `org_id`. No auth header. |
| **WhatsApp Webhook** | `X-Hub-Signature-256` verified → `phone_number_id` → `whatsapp_channels` table → `org_id`. |
| **Internal Workers** | Service-to-service JWT (HS256, `sub=worker`, `org_id` claim) for pg_cron jobs. |

### Isolation Enforcement
- **Row-Level Security (RLS) on Neon** — every table has `org_id` + policy `USING (org_id = current_setting('app.current_org_id')::uuid)`.
- **Middleware** sets `SET LOCAL app.current_org_id = '<org_id>'` on every request before query execution.
- **Widget/Widget API** uses server-side filter `WHERE org_id = :org_id` (no RLS for public anon role).
- **Zero cross-tenant leakage** — enforced by DB policy + integration tests.

### Auth Flow (MVP)
1. Email/password → `fastapi-users` registers `User` + `Organization` (1:1).
2. Magic link (Resend) → verify email → issue JWT pair.
3. Google/Microsoft OAuth → link to existing User or create new.
4. TOTP 2FA (optional, enforced for Owner role) → `pyotp` + backup codes.

---

## 3. Sequence Diagrams

### 3.1 Signup → Live Widget (Journey 1)

```mermaid
sequenceDiagram
    autonumber
    actor Owner
    participant FE as Dashboard (CF Pages)
    participant API as FastAPI (Cloud Run)
    participant DB as Neon Postgres
    participant R2 as Cloudflare R2
    participant Worker as arq Worker
    participant LLM as OpenAI/Groq
    participant Resend as Resend Email

    Owner->>FE: Clicks "Start Free"
    FE->>API: POST /auth/register {email, password}
    API->>DB: INSERT users, organizations (1:1)
    API->>Resend: Send magic link
    Resend-->>Owner: Email with link
    Owner->>FE: Clicks magic link
    FE->>API: POST /auth/verify {token}
    API->>DB: users.is_verified = true
    API-->>FE: JWT access + refresh cookies
    Owner->>FE: Enters website URL
    FE->>API: POST /api/v1/knowledge/sources {type: "website", url}
    API->>DB: INSERT knowledge_sources (status=pending)
    API->>Worker: Enqueue crawl_job(org_id, source_id)
    Worker->>Worker: Crawl + extract (logo, colors, fonts, text)
    Worker->>R2: Upload raw HTML/PDF
    Worker->>LLM: Embed chunks (all-MiniLM-L6-v2)
    Worker->>DB: INSERT document_chunks (embedding, org_id)
    Worker->>DB: UPDATE knowledge_sources status=ready
    API-->>FE: Source ready (polling/SSE)
    Owner->>FE: Opens Playground → tests 3 questions
    FE->>API: POST /api/v1/playground/ask {question}
    API->>DB: Vector search (pgvector) + BM25
    API->>LLM: Generate grounded answer + citations
    API-->>FE: Answer + sources
    Owner->>FE: Clicks "Generate Widget Code"
    FE->>API: GET /api/v1/widget/config (auto-detected brand)
    API-->>FE: {colors, logo, position, widget_token}
    FE-->>Owner: Universal JS snippet
    Owner->>Owner Site: Pastes snippet
    Note right of Owner: Widget loads from CF Workers<br/>→ fetches config via widget_token<br/>→ ready for visitors
```

### 3.2 Visitor Chat → AI Answer with Citations (Core Feature)

```mermaid
sequenceDiagram
    autonumber
    actor Visitor
    participant Widget as CF Workers (Widget)
    participant API as FastAPI
    participant DB as Neon (RLS: org_id)
    participant LLM as OpenAI/Groq
    participant Worker as arq (async)

    Visitor->>Widget: Types question (Urdu/Roman Urdu/En)
    Widget->>API: POST /api/v1/widget/conversations/{id}/messages {widget_token, content, lang}
    API->>DB: INSERT message (role=user, org_id from widget_token)
    API->>DB: SELECT conversation context (last 10 turns)
    API->>DB: Vector search (pgvector) + BM25 hybrid (org_id filter)
    API->>LLM: Stream: system_prompt + context + retrieved_chunks + user_msg
    LLM-->>API: SSE tokens (streaming)
    API-->>Widget: SSE tokens → rendered in real-time
    API->>DB: INSERT message (role=assistant, content, citations[], tokens_used)
    API->>Worker: Enqueue analytics_event (resolution_check, lead_check)
    alt "I don't know" / low confidence
        API->>API: Trigger escalation flow (see 3.3)
    end
    Note right of Visitor: Answer shows source citations<br/>(doc title + chunk preview)
```

### 3.3 Human Escalation with WhatsApp Context (Journey 5)

```mermaid
sequenceDiagram
    autonumber
    actor Visitor
    participant Widget as CF Workers
    participant API as FastAPI
    participant DB as Neon
    participant Worker as arq
    participant WA as Meta WhatsApp Cloud API
    actor Owner (on WhatsApp)

    Visitor->>Widget: Complex question → bot: "I don't know"
    Widget->>API: POST /messages {escalate: true}
    API->>DB: UPDATE conversations status=escalated
    API->>Worker: Enqueue escalation_job(org_id, conversation_id)
    Worker->>DB: Fetch transcript + generate summary (LLM)
    Worker->>WA: POST /messages {to: owner_whatsapp, template: escalation_alert, params: [summary, link]}
    WA-->>Owner: WhatsApp notification with transcript link
    Owner->>WA: Replies to customer
    WA->>API: Webhook /api/v1/webhooks/whatsapp {from: owner, text, message_id}
    API->>DB: INSERT message (role=agent, org_id, conversation_id)
    API->>Widget: Push via SSE/WebSocket (if visitor still on widget)
    Visitor->>Widget: Sees owner reply in chat
    Worker->>DB: UPDATE conversation status=ongoing (if owner replies)
    Note right of Owner: Full context in WhatsApp:<br/>transcript + AI summary + customer info
```

### 3.4 Lead Capture → Qualification → Action (Journey 3)

```mermaid
sequenceDiagram
    autonumber
    actor Visitor
    participant Widget as CF Workers
    participant API as FastAPI
    participant DB as Neon
    participant Worker as arq
    participant WA as WhatsApp API
    actor Owner

    Visitor->>Widget: "Price for wedding package?"
    Widget->>API: POST /messages
    API->>DB: Vector search → answer from KB
    API->>LLM: Answer + "Want a quote? Enter phone"
    API-->>Widget: Stream answer + lead form trigger
    Visitor->>Widget: Enters phone + name
    Widget->>API: POST /actions/lead_capture {conversation_id, fields}
    API->>DB: INSERT leads (org_id, conversation_id, fields, status=new, tags[])
    API->>Worker: Enqueue lead_notification(org_id, lead_id)
    Worker->>WA: Send lead alert to owner (template)
    Worker->>Resend: Email notification
    Owner->>FE: Dashboard → sees lead tagged "wedding", "high-intent"
    Owner->>FE: Clicks "Send Quote" (custom action)
    FE->>API: POST /api/v1/actions/execute {lead_id, action: send_quote}
    API->>Worker: Enqueue quote_job (renders PDF, sends via WA template)
    Worker->>WA: Template message with quote PDF
    Worker->>DB: UPDATE leads status=quoted
```

### 3.5 Knowledge Ingestion + Auto-Sync (M1, M2, M3)

```mermaid
sequenceDiagram
    autonumber
    actor Owner
    participant FE as Dashboard
    participant API as FastAPI
    participant DB as Neon
    participant R2 as Cloudflare R2
    participant Worker as arq Worker
    participant LLM as Embeddings (local)
    participant pg_cron as pg_cron (Neon)

    Owner->>FE: Uploads PDF + adds FAQ CSV
    FE->>API: POST /knowledge/sources (multipart)
    API->>R2: Presigned PUT → Owner uploads directly
    API->>DB: INSERT knowledge_sources (status=processing)
    API->>Worker: Enqueue ingest_job per source
    Worker->>R2: Download file
    Worker->>Worker: Parse (PDF/DOCX/CSV/TXT) → chunks
    Worker->>LLM: Embed all chunks (batch, CPU)
    Worker->>DB: INSERT document_chunks (embedding, org_id, source_id)
    Worker->>DB: UPDATE knowledge_sources status=ready, chunk_count=N
    API-->>FE: Status ready (poll/SSE)

    Note over pg_cron: Nightly pg_cron job
    pg_cron->>API: POST /internal/sync/scheduled (service JWT)
    API->>DB: SELECT sources WHERE auto_sync=true AND last_synced > 24h
    API->>Worker: Enqueue re-ingest per source
    Worker->>Worker: Diff (ETag/Last-Modified) → only changed chunks
    Worker->>DB: UPSERT document_chunks (ON CONFLICT chunk_hash)
    Worker->>DB: UPDATE knowledge_sources last_synced=now()
```

---

## 4. Data Model (Owner Columns Included)

```mermaid
erDiagram
    USERS ||--|| ORGANIZATIONS : "MVP 1:1"
    USERS {
        uuid id PK
        string email UK
        string hashed_password
        boolean is_verified
        boolean is_superuser
        jsonb totp_secret
        string[] backup_codes
        timestamptz created_at
        timestamptz updated_at
    }
    ORGANIZATIONS {
        uuid id PK "= users.id (MVP)"
        string name
        string slug UK
        jsonb branding "logo, colors, fonts, theme"
        jsonb settings "business_hours, escalation_rules, domain_whitelist"
        uuid widget_token_hash "HMAC of widget_token"
        string plan "free|starter|growth"
        integer credits_monthly
        integer credits_used
        timestamptz trial_ends_at
        timestamptz created_at
    }
    KNOWLEDGE_SOURCES {
        uuid id PK
        uuid org_id FK
        string type "website|pdf|docx|csv|faq|sitemap"
        string url_or_path
        string status "pending|processing|ready|failed"
        integer chunk_count
        timestamptz last_synced_at
        boolean auto_sync
        jsonb metadata "selectors, crawl_depth, faq_generated"
        timestamptz created_at
    }
    DOCUMENT_CHUNKS {
        uuid id PK
        uuid org_id FK
        uuid source_id FK
        string content
        vector(384) embedding "all-MiniLM-L6-v2"
        string chunk_hash UK "for dedup"
        integer token_count
        jsonb metadata "page, section, headings"
        timestamptz created_at
    }
    CONVERSATIONS {
        uuid id PK
        uuid org_id FK
        uuid visitor_id "anonymous or linked user"
        string channel "widget|whatsapp"
        string status "ongoing|ended|escalated"
        string language "en|ur|ur-Roman"
        jsonb visitor_profile "name, phone, email, custom_fields"
        jsonb tags "auto + manual"
        timestamptz started_at
        timestamptz ended_at
        timestamptz escalated_at
    }
    MESSAGES {
        uuid id PK
        uuid org_id FK
        uuid conversation_id FK
        string role "user|assistant|agent|system"
        string content
        jsonb citations "[{source_id, chunk_id, preview, score}]"
        integer tokens_used
        integer credits_charged
        string model_used "gpt-4o-mini|llama-3.1-70b"
        timestamptz created_at
    }
    LEADS {
        uuid id PK
        uuid org_id FK
        uuid conversation_id FK
        jsonb fields "name, phone, email, custom"
        string status "new|contacted|quoted|won|lost"
        string[] tags
        integer score
        timestamptz created_at
    }
    ACTIONS {
        uuid id PK
        uuid org_id FK
        string type "booking|order_lookup|ticket|payment|custom_api"
        jsonb config "calendly_url, shopify_store, api_endpoint, auth"
        boolean enabled
        timestamptz created_at
    }
    ACTION_EXECUTIONS {
        uuid id PK
        uuid org_id FK
        uuid conversation_id FK
        uuid action_id FK
        jsonb input_params
        jsonb output_result
        string status "success|failed|pending"
        string error_message
        integer credits_charged
        timestamptz executed_at
    }
    WHATSAPP_CHANNELS {
        uuid id PK
        uuid org_id FK
        string phone_number_id UK
        string waba_id
        string access_token_encrypted
        string webhook_verify_token
        jsonb templates "name -> {id, status, language}"
        timestamptz connected_at
    }
    SUBSCRIPTIONS {
        uuid id PK
        uuid org_id FK
        string provider "polar|xpay"
        string provider_subscription_id
        string plan "starter|growth"
        string status "active|past_due|canceled|trialing"
        integer credits_granted
        timestamptz current_period_end
        timestamptz canceled_at
    }
    USAGE_EVENTS {
        uuid id PK
        uuid org_id FK
        string event_type "message|action|whatsapp|voice"
        integer credits
        jsonb metadata
        timestamptz created_at
    }
    AUDIT_LOGS {
        uuid id PK
        uuid org_id FK
        uuid actor_user_id FK
        string action
        jsonb before
        jsonb after
        string ip_address
        timestamptz created_at
    }
    WIDGET_TOKENS {
        uuid id PK
        uuid org_id FK
        string token_hash UK "HMAC-SHA256"
        string name "production|staging|dev"
        string[] allowed_domains
        timestamptz expires_at
        timestamptz created_at
    }
```

**RLS Policies (Neon):**
```sql
-- Enable RLS on all org-scoped tables
ALTER TABLE conversations ENABLE ROW LEVEL SECURITY;
CREATE POLICY org_isolation ON conversations
  USING (org_id = current_setting('app.current_org_id')::uuid);
-- Repeat for: messages, leads, actions, action_executions, 
-- knowledge_sources, document_chunks, whatsapp_channels, 
-- subscriptions, usage_events, audit_logs, widget_tokens
```

---

## 5. API Contract

**Shared Error Format:**
```json
{
  "error": {
    "code": "VALIDATION_ERROR|NOT_FOUND|UNAUTHORIZED|RATE_LIMITED|QUOTA_EXCEEDED|PROVIDER_ERROR|INTERNAL_ERROR",
    "message": "Human-readable",
    "details": {},
    "request_id": "uuid"
  }
}
```

| # | Method | Path | Auth | Request | Response | Error Codes |
|---|--------|------|------|---------|----------|-------------|
| 1 | GET | /healthz | none | — | `{status:"ok", version:"1.0.0", db:"connected"}` | — |
| 2 | POST | /auth/register | none | `{email, password}` | `{user_id, message:"verify_email"}` | VALIDATION_ERROR, CONFLICT |
| 3 | POST | /auth/login | none | `{email, password, totp?}` | `{access_token, refresh_token (cookie)}` | UNAUTHORIZED, VALIDATION_ERROR |
| 4 | POST | /auth/verify | none | `{token}` | `{access_token, refresh_token}` | NOT_FOUND, UNAUTHORIZED |
| 5 | POST | /auth/forgot-password | none | `{email}` | `{message:"sent"}` | NOT_FOUND |
| 6 | POST | /auth/reset-password | none | `{token, new_password}` | `{message:"ok"}` | UNAUTHORIZED |
| 7 | POST | /auth/oauth/{google,microsoft} | none | `{code, redirect_uri}` | `{access_token, refresh_token}` | UNAUTHORIZED |
| 8 | POST | /auth/2fa/enable | JWT | — | `{secret, qr_code, backup_codes}` | UNAUTHORIZED |
| 9 | POST | /auth/2fa/verify | JWT | `{token}` | `{message:"enabled"}` | UNAUTHORIZED |
| 10 | GET | /api/v1/org | JWT | — | `Organization` | UNAUTHORIZED |
| 11 | PATCH | /api/v1/org | JWT | `OrganizationPartial` | `Organization` | VALIDATION_ERROR |
| 12 | GET | /api/v1/knowledge/sources | JWT | `?status&limit&offset` | `{items: Source[], total}` | UNAUTHORIZED |
| 13 | POST | /api/v1/knowledge/sources | JWT | `{type, url?, file?, auto_sync}` | `Source` | VALIDATION_ERROR, QUOTA_EXCEEDED |
| 14 | GET | /api/v1/knowledge/sources/{id} | JWT | — | `Source` | NOT_FOUND |
| 15 | DELETE | /api/v1/knowledge/sources/{id} | JWT | — | `{message:"deleted"}` | NOT_FOUND |
| 16 | POST | /api/v1/knowledge/sources/{id}/retrain | JWT | — | `{job_id}` | NOT_FOUND, CONFLICT |
| 17 | GET | /api/v1/widget/config | widget_token | — | `{branding, position, welcome_msg, widget_token}` | UNAUTHORIZED, NOT_FOUND |
| 18 | POST | /api/v1/widget/conversations | widget_token | `{visitor_profile?, language?}` | `{conversation_id, widget_token}` | UNAUTHORIZED, RATE_LIMITED |
| 19 | POST | /api/v1/widget/conversations/{id}/messages | widget_token | `{content, language?}` | SSE stream: `{token, done, citations[], credits}` | UNAUTHORIZED, RATE_LIMITED, QUOTA_EXCEEDED |
| 20 | GET | /api/v1/widget/conversations/{id}/messages | widget_token | `?limit&before` | `Message[]` | UNAUTHORIZED |
| 21 | POST | /api/v1/widget/conversations/{id}/escalate | widget_token | `{summary?}` | `{status:"escalated"}` | UNAUTHORIZED, NOT_FOUND |
| 22 | POST | /api/v1/actions/lead_capture | widget_token | `{conversation_id, fields}` | `Lead` | UNAUTHORIZED, VALIDATION_ERROR |
| 23 | GET | /api/v1/conversations | JWT | `?status&channel&limit&offset` | `{items: Conversation[], total}` | UNAUTHORIZED |
| 24 | GET | /api/v1/conversations/{id} | JWT | — | `Conversation with messages` | NOT_FOUND |
| 25 | POST | /api/v1/conversations/{id}/assign | JWT | `{assignee_user_id}` | `Conversation` | NOT_FOUND, FORBIDDEN |
| 26 | GET | /api/v1/leads | JWT | `?status&tags&limit&offset` | `{items: Lead[], total}` | UNAUTHORIZED |
| 27 | PATCH | /api/v1/leads/{id} | JWT | `{status, tags, score}` | `Lead` | NOT_FOUND |
| 28 | POST | /api/v1/actions/execute | JWT | `{lead_id?, conversation_id?, action_id, params}` | `ActionExecution` | NOT_FOUND, VALIDATION_ERROR, PROVIDER_ERROR |
| 29 | GET | /api/v1/actions | JWT | — | `Action[]` | UNAUTHORIZED |
| 30 | POST | /api/v1/actions | JWT | `{type, config}` | `Action` | VALIDATION_ERROR, QUOTA_EXCEEDED |
| 31 | GET | /api/v1/analytics/summary | JWT | `?period=7d|30d` | `{conversations, resolution_rate, leads, handoffs, tokens, credits}` | UNAUTHORIZED |
| 32 | GET | /api/v1/analytics/unanswered | JWT | `?period=7d` | `{questions: [{text, count, cluster}], gaps: [{topic, count}]}` | UNAUTHORIZED |
| 33 | POST | /api/v1/webhooks/whatsapp | HMAC | Meta webhook payload | `{received:true}` | UNAUTHORIZED, VALIDATION_ERROR |
| 34 | POST | /api/v1/webhooks/polar | HMAC | Polar webhook payload | `{received:true}` | UNAUTHORIZED |
| 35 | POST | /api/v1/webhooks/xpay | HMAC | XPay webhook payload | `{received:true}` | UNAUTHORIZED |
| 36 | GET | /api/v1/billing/portal | JWT | — | `{url}` | UNAUTHORIZED, NOT_FOUND |
| 37 | GET | /api/v1/billing/usage | JWT | — | `{plan, credits_used, credits_limit, events[]}` | UNAUTHORIZED |
| 38 | POST | /api/v1/playground/ask | JWT | `{question, language?}` | `{answer, citations[], confidence}` | UNAUTHORIZED, QUOTA_EXCEEDED |
| 39 | POST | /api/v1/brand/detect | JWT | `{url}` | `{logo, colors, fonts, theme}` | UNAUTHORIZED, PROVIDER_ERROR |
| 40 | POST | /api/v1/faq/generate | JWT | `{source_ids[]}` | `{faqs: [{q, a, source_id}]} | UNAUTHORIZED |
| 41 | GET | /api/v1/exports/conversations | JWT | `?format=csv|json&from&to` | File stream | UNAUTHORIZED |
| 42 | POST | /api/v1/data-deletion | JWT | `{confirm}` | `{job_id}` | UNAUTHORIZED, CONFLICT |
| 43 | GET | /api/v1/audit-logs | JWT | `?limit&offset` | `{items: AuditLog[], total}` | UNAUTHORIZED |
| 44 | POST | /api/v1/webhook-endpoints | JWT | `{url, events[], secret}` | `WebhookEndpoint` | VALIDATION_ERROR |
| 45 | GET | /api/v1/api-keys | JWT | — | `ApiKey[]` (hashed) | UNAUTHORIZED |
| 46 | POST | /api/v1/api-keys | JWT | `{name, scopes[]}` | `{key, key_id}` (plaintext once) | VALIDATION_ERROR |
| 47 | POST | /api/v1/invites | JWT | `{email, role, expires_in_days}` | `Invite` | VALIDATION_ERROR, QUOTA_EXCEEDED |
| 48 | GET | /api/v1/invites/{token} | none | — | `Invite` (public, for acceptance page) | NOT_FOUND |
| 49 | POST | /api/v1/invites/{token}/accept | none | `{password, totp?}` | `{access_token, refresh_token}` | UNAUTHORIZED, VALIDATION_ERROR |
| 50 | PATCH | /api/v1/org/members/{user_id}/role | JWT | `{role}` | `Member` | FORBIDDEN, NOT_FOUND |
| 51 | POST | /api/v1/legal/accept | JWT | `{tos_version, privacy_version, marketing_opt_in}` | `{accepted_at}` | VALIDATION_ERROR |
| 52 | POST | /api/v1/onboarding/template/{slug} | JWT | — | `Organization` (with template config) | NOT_FOUND, CONFLICT |
| 53 | GET | /api/v1/analytics/intelligence | JWT | `?period=7d|30d` | `{tags, sentiment, gaps, intents}` | UNAUTHORIZED |
| 54 | GET | /api/v1/whatsapp/templates | JWT | — | `Template[]` | UNAUTHORIZED |
| 55 | POST | /api/v1/whatsapp/templates | JWT | `{name, language, category, components}` | `Template` | VALIDATION_ERROR |
| 56 | POST | /api/v1/whatsapp/templates/{id}/submit | JWT | — | `{status:"submitted"}` | NOT_FOUND, PROVIDER_ERROR |
| 57 | POST | /api/v1/whatsapp/templates/sync | JWT | — | `{synced: N}` | UNAUTHORIZED, PROVIDER_ERROR |
| 58 | PATCH | /api/v1/actions/{id} | JWT | `{config}` | `Action` | NOT_FOUND, VALIDATION_ERROR |
| 59 | DELETE | /api/v1/actions/{id} | JWT | — | `{message:"deleted"}` | NOT_FOUND |

---

## 6. External Services

| Service | Why | Limits (Free Tier) | Wrapper Module | Fake in Tests | LIVE CHECK |
|---------|-----|-------------------|----------------|---------------|------------|
| **OpenAI GPT-4o-mini** | Primary LLM for Growth tier ($79), best Urdu | $5 credit, then $0.15/1M in | `llm/openai_client.py` | `tests/fakes/fake_openai.py` returns canned grounded answers | `GET /v1/models` + 1 chat completion (5 tokens) |
| **Groq Llama-3.1** | Primary LLM for Free tier (500 credits), fallback for Starter/Growth | 10 req/min, 100 req/day (cutting Dec 14) | `llm/groq_client.py` | `tests/fakes/fake_groq.py` same interface | `GET /openai/v1/models` + 1 completion |
| **NVIDIA NIM** | Primary LLM for Starter tier ($29/mo) | Per $29/mo plan | `llm/nvidia_client.py` | `tests/fakes/fake_nvidia.py` same interface | `GET /models` + 1 completion |
| **sentence-transformers** | Embeddings (CPU) | Unlimited (local) | `embeddings/local_embedder.py` | `tests/fakes/fake_embedder.py` returns deterministic vectors | Embed "test" → 384-dim vector |
| **Neon Postgres + pgvector** | Primary DB, vector search | 1 GB, 100 CU-hrs/mo | `db/session.py` (SQLAlchemy 2.0) | `tests/fakes/fake_db.py` (sqlite + pgvector mock) | `SELECT 1` + `CREATE EXTENSION vector` |
| **Meta WhatsApp Cloud API** | WhatsApp channel | 1K free service convos/mo/number | `channels/whatsapp/client.py` | `tests/fakes/fake_whatsapp.py` accepts webhooks | `GET /{waba_id}/phone_numbers` |
| **Resend** | Transactional email | 3K/mo free | `email/resend_client.py` | `tests/fakes/fake_resend.py` captures calls | `GET /domains` |
| **Cloudflare R2** | File storage | 10 GB, zero egress | `storage/r2_client.py` (boto3) | `tests/fakes/fake_r2.py` (local fs) | `HEAD /bucket` |
| **Upstash Redis** | Queue (arq) + cache + rate limit | 10K req/day, 256 MB | `queue/redis_pool.py` | `tests/fakes/fake_redis.py` (fakeredis) | `PING` |
| **Polar.sh** | Global billing (MoR) | 5% + $0.50/txn, no monthly | `billing/polar_client.py` | `tests/fakes/fake_polar.py` | `GET /v1/products` |
| **XPay by PostEx** | Local PKR billing | ~2-3%, no free tier | `billing/xpay_client.py` | `tests/fakes/fake_xpay.py` | `GET /api/v1/health` |
| **PostHog (self-hosted)** | Analytics + flags | Unlimited on Neon | `analytics/posthog_client.py` | `tests/fakes/fake_posthog.py` | `GET /api/projects/` |
| **Sentry + Logfire** | Errors + traces | 5K errors, 10K traces/mo | `observability/sentry_init.py` | `tests/fakes/fake_sentry.py` | `GET /api/0/organizations/` |
| **pg_cron (Neon)** | Scheduled jobs | Runs on Neon compute | `jobs/cron_jobs.py` (SQL) | `tests/fakes/fake_cron.py` (APScheduler) | `SELECT * FROM cron.job` |

**Live Check Policy:** Each service has a `scripts/live_check_<service>.py` that runs the LIVE CHECK above. CI runs these nightly; `make live-check` runs all. Failures alert via Sentry.

---

## 6.5 Missing Must Features — Added Coverage

| Feature | Gap | Added Implementation |
|---------|-----|---------------------|
| **M22** Fallback/degraded modes | Not in doc | `services/llm/router.py`: `SafeModeRouter` — caches top 100 FAQ Q/A per org; on LLM error/timeout → returns cached answer or "I don't know" + escalate. Config: `org.settings.safe_mode_enabled`. |
| **M26** Bot response time SLA (p50/p95/p99) | Not in doc | `services/analytics/sla_monitor.py` — wraps every widget request; emits `response_time_ms` to PostHog + `usage_events`; pg_cron job computes percentiles per org daily; alert if p95 > 3s (Sentry + email). |
| **M42** Invite acceptance + role audit + DPA | Partial (data model only) | Added endpoints: `POST /api/v1/invites`, `GET /api/v1/invites/{token}/accept`, `PATCH /api/v1/org/members/{id}/role`. `audit_logs` captures `role_changed` with `before/after`. DPA template stored in `org.settings.dpa_template` (PDF in R2). |
| **M43** Cookie consent + ToS/Privacy + marketing opt-in | Not in doc | Dashboard: `CookieConsentBanner` component (localStorage `consent_given`). API: `POST /api/v1/legal/accept` {tos_version, privacy_version, marketing_opt_in}. Stored in `users.legal_accepted_at`, `users.marketing_opt_in`. |
| **M47** Pre-built business templates | Not in doc | `services/templates/registry.py` — 7 templates (E-commerce, Clinic, Restaurant, Academy, Real Estate, Service, Travel). Each: default `system_prompt`, `knowledge_source_types`, `actions_enabled`, `branding_defaults`, `faq_seeds`. Onboarding: `POST /api/v1/onboarding/template/{slug}` → creates org with template config. |
| **M49** Conversation intelligence (auto-tag, sentiment, gaps, intent) | Partial (analytics summary only) | `services/analytics/intelligence.py` — nightly pg_cron job: clusters unanswered questions (embedding + k-means), runs sentiment (distilBERT), extracts intents (LLM classifier), writes `conversation_tags` + `knowledge_gaps` tables. API: `GET /api/v1/analytics/intelligence`. |
| **M56** AI answer-confidence score in dashboard | API exists, service missing | `services/llm/router.py` returns `confidence` (0–1) from logprobs + retrieval score. Stored in `messages.confidence`. Dashboard shows per-message + conversation average. |
| **M57** WhatsApp template management UI | Data model only | Added endpoints: `GET/POST /api/v1/whatsapp/templates`, `POST /api/v1/whatsapp/templates/{id}/submit`, `GET /api/v1/whatsapp/templates/sync`. `services/channels/whatsapp/templates.py` handles 24-hr window logic (session vs template messages). |
| **M58** Urdu RTL widget + Roman Urdu input helper | Not in doc | Widget: `dir="rtl"` + `lang="ur"` toggle; `RomanUrduInput` component (vanilla TS) — onscreen keyboard with Urdi phonetic mapping + transliteration toggle (Ctrl+Space). `utils/urdu.py` shared transliteration logic. |

---

## 7. Billing Design

### Provider-Agnostic Interface
```python
# billing/interface.py
class BillingProvider(Protocol):
    async def create_checkout(self, org_id: UUID, plan: Plan, success_url: str, cancel_url: str) -> CheckoutSession: ...
    async def create_portal_session(self, org_id: UUID, return_url: str) -> PortalSession: ...
    async def handle_webhook(self, payload: bytes, signature: str) -> WebhookEvent: ...
    async def get_subscription(self, org_id: UUID) -> Subscription | None: ...
    async def cancel_subscription(self, org_id: UUID) -> None: ...
    async def grant_credits(self, org_id: UUID, amount: int, reason: str) -> None: ...
```

### Webhook Events That Matter
| Provider | Event | Action |
|----------|-------|--------|
| Polar | `subscription.created` | Create `Subscription` row, grant credits, set `plan` |
| Polar | `subscription.updated` | Update status, adjust credits if plan changed |
| Polar | `subscription.canceled` | Set status=canceled, revoke access at period end |
| Polar | `order.paid` | One-time top-up → `grant_credits` |
| XPay | `payment.success` | Same as Polar `order.paid` |
| XPay | `subscription.renewal` | Grant monthly credits |
| XPay | `payment.failed` | Mark subscription `past_due`, email owner, retry 3x |

### Failed Payment Handling
1. Webhook `payment.failed` → `Subscription.status = past_due`
2. Email: "Payment failed — retrying in 3 days" (Resend)
3. Day 3: Retry charge (Polar/XPay API)
4. Day 7: Second retry + "Final attempt" email
5. Day 10: `Subscription.status = canceled`, `Organization.plan = free`, credits=500
6. Widget shows banner: "Upgrade to restore WhatsApp/actions"
7. Data retained 90 days per `data-deletion` workflow.

### Pakistan-Based Seller Reality
- **Polar.sh**: ✅ Verified — Pakistan individuals onboard via Stripe Connect Express (30 min, test Week 1).
- **XPay by PostEx**: ✅ Verified — Individual track requires NTN (free, 15-25 min on IRIS), then 1-3 days approval. Subscriptions supported.
- **No other provider** verified for Pakistan-resident individual without Pvt Ltd. Dodo, Mercury, Relay, Wise, Stripe direct — all blocked.
- **Fallback**: If Polar rejects, incorporate Pvt Ltd (PKR 10-20K) → unlocks local gateways (SwichPay, Safepay) + lower XPay rates.

---

## 8. Folder Structure

```
brainly-api/                          # FastAPI service (requirements.txt HERE → venv)
├── app/
│   ├── main.py                       # FastAPI app factory
│   ├── core/
│   │   ├── config.py                 # Pydantic Settings (env)
│   │   ├── security.py               # JWT, password, HMAC, RLS middleware
│   │   ├── database.py               # SQLAlchemy 2.0 async engine + session
│   │   └── rls.py                    # SET LOCAL app.current_org_id middleware
│   ├── api/
│   │   ├── v1/
│   │   │   ├── routes/
│   │   │   │   ├── auth.py
│   │   │   │   ├── org.py
│   │   │   │   ├── knowledge.py
│   │   │   │   ├── widget.py
│   │   │   │   ├── conversations.py
│   │   │   │   ├── leads.py
│   │   │   │   ├── actions.py
│   │   │   │   ├── analytics.py
│   │   │   │   ├── billing.py
│   │   │   │   ├── playground.py
│   │   │   │   ├── brand.py
│   │   │   │   ├── exports.py
│   │   │   │   ├── webhooks.py
│   │   │   │   └── admin.py
│   │   │   └── deps.py               # FastAPI dependencies (current_user, org_id, widget_token)
│   │   └── openapi.py                # Custom OpenAPI schema
│   ├── models/                       # SQLAlchemy 2.0 ORM models
│   ├── schemas/                      # Pydantic request/response models
│   ├── services/
│   │   ├── llm/
│   │   │   ├── openai_client.py
│   │   │   ├── groq_client.py
│   │   │   ├── router.py             # Primary + fallback + token tracking
│   │   │   └── prompts.py            # System prompts per language/task
│   │   ├── embeddings/
│   │   │   └── local_embedder.py     # sentence-transformers batch encode
│   │   ├── knowledge/
│   │   │   ├── ingest.py             # Crawl, parse, chunk, embed, upsert
│   │   │   ├── search.py             # Hybrid vector + BM25 + rerank
│   │   │   └── sync.py               # Scheduled re-ingest (diff)
│   │   ├── widget/
│   │   │   ├── conversation.py
│   │   │   ├── streaming.py          # SSE response handling
│   │   │   └── escalation.py
│   │   ├── actions/
│   │   │   ├── registry.py           # Action type -> handler
│   │   │   ├── lead_capture.py
│   │   │   ├── booking.py            # Calendly
│   │   │   ├── order_lookup.py       # Shopify/WooCommerce
│   │   │   ├── ticket.py
│   │   │   ├── payment.py
│   │   │   └── custom_api.py
│   │   ├── billing/
│   │   │   ├── polar_client.py
│   │   │   ├── xpay_client.py
│   │   │   └── manager.py            # Provider-agnostic logic
│   │   ├── channels/
│   │   │   └── whatsapp/
│   │   │       ├── client.py
│   │   │       ├── templates.py
│   │   │       └── webhook_handler.py
│   │   ├── email/
│   │   │   └── resend_client.py
│   │   ├── storage/
│   │   │   └── r2_client.py
│   │   ├── analytics/
│   │   │   ├── posthog_client.py
│   │   │   ├── sla_monitor.py           # M26: p50/p95/p99 per org
│   │   │   └── intelligence.py          # M49: auto-tag, sentiment, gaps, intent
│   │   ├── templates/
│   │   │   └── registry.py              # M47: 7 pre-built business templates
│   │   ├── legal/
│   │   │   └── consent.py               # M43: cookie consent, ToS, marketing opt-in
│   │   └── observability/
│   │       └── logfire_init.py
│   ├── workers/
│   │   ├── arq_worker.py             # arq entrypoint
│   │   ├── jobs/
│   │   │   ├── ingest_job.py
│   │   │   ├── escalation_job.py
│   │   │   ├── analytics_job.py
│   │   │   ├── lead_notification_job.py
│   │   │   ├── quote_job.py
│   │   │   └── sync_job.py
│   │   └── settings.py               # arq RedisSettings
│   └── utils/
│       ├── urdu.py                   # Transliteration, detection
│       ├── validation.py             # PII redaction, sanitization
│       └── citations.py              # Citation formatting
├── migrations/                       # Alembic (Neon branching)
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── fakes/                        # All fake implementations
│   │   ├── fake_openai.py
│   │   ├── fake_groq.py
│   │   ├── fake_embedder.py
│   │   ├── fake_db.py
│   │   ├── fake_whatsapp.py
│   │   ├── fake_resend.py
│   │   ├── fake_r2.py
│   │   ├── fake_redis.py
│   │   ├── fake_polar.py
│   │   ├── fake_xpay.py
│   │   ├── fake_posthog.py
│   │   ├── fake_sentry.py
│   │   └── fake_cron.py
│   ├── live/                         # Real API calls (opt-in, nightly)
│   │   ├── test_openai_live.py
│   │   ├── test_neon_live.py
│   │   ├── test_whatsapp_live.py
│   │   ├── test_resend_live.py
│   │   ├── test_r2_live.py
│   │   ├── test_upstash_live.py
│   │   ├── test_polar_live.py
│   │   ├── test_xpay_live.py
│   │   └── test_posthog_live.py
│   └── conftest.py                   # Fixtures: fake_* autouse
├── scripts/
│   ├── live_check_openai.py
│   ├── live_check_neon.py
│   ├── live_check_whatsapp.py
│   ├── live_check_resend.py
│   ├── live_check_r2.py
│   ├── live_check_upstash.py
│   ├── live_check_polar.py
│   ├── live_check_xpay.py
│   ├── live_check_posthog.py
│   ├── seed_dev.py                   # Dev org + sources + conversations
│   └── migrate.py                    # Alembic wrapper
├── docs/
│   ├── TECH_DESIGN.md                # This file
│   ├── ADR/                          # Architecture Decision Records
│   └── API.md                        # Generated from OpenAPI
├── design/
│   ├── widget-mockups/
│   └── dashboard-mockups/
├── pyproject.toml                    # Project metadata, tool config
├── requirements.txt                  # <-- VENV DEPENDENCIES HERE
├── requirements-dev.txt
├── Dockerfile
├── .env.example
├── Makefile
└── alembic.ini

brainly-dashboard/                    # React + Vite + TypeScript
├── src/
├── tests/
├── package.json
└── ...

brainly-widget/                       # Vanilla TS + Vite → Cloudflare Workers
├── src/
├── tests/
├── wrangler.toml
├── package.json
└── ...

.gitignore
README.md
docker-compose.yml                    # Local: API + Postgres + Redis + Worker
```

---

## 9. Package List (Python — brainly-api)

| Package | Purpose | Version | Registry |
|---------|---------|---------|----------|
| `fastapi` | Web framework | 0.115.0 | https://pypi.org/project/fastapi/ |
| `uvicorn[standard]` | ASGI server | 0.34.0 | https://pypi.org/project/uvicorn/ |
| `sqlalchemy[asyncio]` | ORM 2.0 async | 2.0.36 | https://pypi.org/project/SQLAlchemy/ |
| `asyncpg` | Postgres driver | 0.29.0 | https://pypi.org/project/asyncpg/ |
| `alembic` | Migrations | 1.14.0 | https://pypi.org/project/alembic/ |
| `pgvector` | Vector type for SQLAlchemy | 0.2.5 | https://pypi.org/project/pgvector/ |
| `fastapi-users[sqlalchemy]` | Auth (email, OAuth, magic link, 2FA) | 12.5.0 | https://pypi.org/project/fastapi-users/ |
| `python-jose[cryptography]` | JWT | 3.3.0 | https://pypi.org/project/python-jose/ |
| `passlib[bcrypt]` | Password hashing | 1.7.4 | https://pypi.org/project/passlib/ |
| `pyotp` | TOTP 2FA | 2.9.0 | https://pypi.org/project/pyotp/ |
| `arq` | Async job queue | 0.25.0 | https://pypi.org/project/arq/ |
| `redis` | Redis client (Upstash) | 5.2.0 | https://pypi.org/project/redis/ |
| `httpx` | Async HTTP client | 0.27.0 | https://pypi.org/project/httpx/ |
| `openai` | OpenAI SDK | 1.58.0 | https://pypi.org/project/openai/ |
| `groq` | Groq SDK | 0.13.0 | https://pypi.org/project/groq/ |
| `sentence-transformers` | Local embeddings | 3.2.0 | https://pypi.org/project/sentence-transformers/ |
| `torch` | ML backend (CPU) | 2.5.0 | https://pypi.org/project/torch/ |
| `transformers` | HF models | 4.46.0 | https://pypi.org/project/transformers/ |
| `instructor` | Structured LLM output | 1.6.0 | https://pypi.org/project/instructor/ |
| `pydantic[email]` | Validation | 2.9.0 | https://pypi.org/project/pydantic/ |
| `pydantic-settings` | Config from env | 2.4.0 | https://pypi.org/project/pydantic-settings/ |
| `python-multipart` | File uploads | 0.0.12 | https://pypi.org/project/python-multipart/ |
| `python-magic` | File type detection | 0.4.27 | https://pypi.org/project/python-magic/ |
| `pypdf` | PDF parsing | 4.2.0 | https://pypi.org/project/pypdf/ |
| `python-docx` | DOCX parsing | 1.1.2 | https://pypi.org/project/python-docx/ |
| `beautifulsoup4` | HTML parsing (crawl) | 4.12.0 | https://pypi.org/project/beautifulsoup4/ |
| `lxml` | Fast HTML parser | 5.3.0 | https://pypi.org/project/lxml/ |
| `readability-lxml` | Article extraction | 0.8.1 | https://pypi.org/project/readability-lxml/ |
| `resend` | Email SDK | 0.12.0 | https://pypi.org/project/resend/ |
| `boto3` | R2 (S3-compatible) | 1.35.0 | https://pypi.org/project/boto3/ |
| `polar-sdk` | Polar.sh SDK | 0.4.0 | https://pypi.org/project/polar-sdk/ |
| `posthog` | Analytics SDK | 3.10.0 | https://pypi.org/project/posthog/ |
| `sentry-sdk[fastapi]` | Error tracking | 2.10.0 | https://pypi.org/project/sentry-sdk/ |
| `logfire` | Observability (OTel) | 0.45.0 | https://pypi.org/project/logfire/ |
| `structlog` | Structured logging | 24.1.0 | https://pypi.org/project/structlog/ |
| `pydantic-extra-types` | Color, PhoneNumber, etc. | 2.7.0 | https://pypi.org/project/pydantic-extra-types/ |
| `tenacity` | Retry logic | 8.3.0 | https://pypi.org/project/tenacity/ |
| `python-dotenv` | Load .env | 1.0.1 | https://pypi.org/project/python-dotenv/ |
| `scikit-learn` | k-means clustering for gap analysis (M49) | 1.5.0 | https://pypi.org/project/scikit-learn/ |
| `transformers[torch]` | distilBERT for sentiment (M49) | 4.46.0 | https://pypi.org/project/transformers/ |
| `reportlab` | PDF generation for DPA template (M42) | 4.2.0 | https://pypi.org/project/reportlab/ |

**Test / Dev Only (requirements-dev.txt):**
| Package | Purpose | Version | Registry |
|---------|---------|---------|----------|
| `pytest` | Test runner | 8.3.0 | https://pypi.org/project/pytest/ |
| `pytest-asyncio` | Async tests | 0.23.0 | https://pypi.org/project/pytest-asyncio/ |
| `pytest-cov` | Coverage | 5.0.0 | https://pypi.org/project/pytest-cov/ |
| `httpx[test]` | Test client | 0.27.0 | https://pypi.org/project/httpx/ |
| `fakeredis` | Fake Redis | 2.21.0 | https://pypi.org/project/fakeredis/ |
| `factory-boy` | Test fixtures | 3.3.0 | https://pypi.org/project/factory-boy/ |
| `freezegun` | Time travel | 1.5.0 | https://pypi.org/project/freezegun/ |
| `respx` | HTTP mocking | 0.21.0 | https://pypi.org/project/respx/ |
| `ruff` | Linter + formatter | 0.6.0 | https://pypi.org/project/ruff/ |
| `mypy` | Type checking | 1.11.0 | https://pypi.org/project/mypy/ |
| `pre-commit` | Git hooks | 3.8.0 | https://pypi.org/project/pre-commit/ |

**JS (brainly-dashboard + brainly-widget):** Listed in each `package.json` — React 18, Vite 5, TypeScript 5, Tailwind 3, TanStack Query, React Hook Form, Zod, Lucide Icons, Recharts.

---

## 10. Environment Variables

| Name | What It Is | Dashboard Page | Dev/Prod | First Task Needing It |
|------|------------|----------------|----------|----------------------|
| `DATABASE_URL` | Neon Postgres connection string (pooled) | Neon Console → Project → Connection Details | Both | Run migrations, start API |
| `DATABASE_URL_DIRECT` | Neon direct connection (for pg_cron, bulk) | Neon Console → Project → Connection Details | Both | pg_cron jobs, seeding |
| `REDIS_URL` | Upstash Redis connection string | Upstash Console → Database → Details | Both | Start arq worker, rate limiting |
| `OPENAI_API_KEY` | OpenAI secret key | OpenAI Platform → API Keys | Both | LLM calls, embeddings (if not local) |
| `GROQ_API_KEY` | Groq secret key | Groq Console → API Keys | Both | Primary LLM for Free tier, fallback for Starter/Growth |
| `NVIDIA_API_KEY` | NVIDIA NIM secret key | NVIDIA Console → API Keys | Both | Primary LLM for Starter tier ($29/mo) |
| `NVIDIA_BASE_URL` | NVIDIA NIM endpoint base URL | NVIDIA Console | Both | Primary LLM for Starter tier ($29/mo) |
| `RESEND_API_KEY` | Resend API key | Resend Console → API Keys | Both | Magic links, notifications |
| `RESEND_DOMAIN` | Verified sending domain | Resend Console → Domains | Both | Email delivery |
| `R2_ACCOUNT_ID` | Cloudflare account ID | Cloudflare Dashboard → R2 | Both | File uploads |
| `R2_ACCESS_KEY_ID` | R2 access key | Cloudflare Dashboard → R2 → Manage API Tokens | Both | File uploads |
| `R2_SECRET_ACCESS_KEY` | R2 secret key | Cloudflare Dashboard → R2 → Manage API Tokens | Both | File uploads |
| `R2_BUCKET_NAME` | Bucket for uploads | Cloudflare Dashboard → R2 | Both | Knowledge ingestion |
| `POLAR_ACCESS_TOKEN` | Polar.sh API token | Polar Dashboard → Settings → API Keys | Prod | Billing webhooks, checkout |
| `POLAR_WEBHOOK_SECRET` | Polar webhook signing secret | Polar Dashboard → Webhooks | Prod | Webhook verification |
| `XPAY_API_KEY` | XPay API key | XPay Merchant Dashboard | Prod | Local PKR billing |
| `XPAY_WEBHOOK_SECRET` | XPay webhook secret | XPay Merchant Dashboard | Prod | Webhook verification |
| `WHATSAPP_APP_ID` | Meta App ID | Meta Developer Console → App | Prod | WhatsApp Cloud API |
| `WHATSAPP_APP_SECRET` | Meta App Secret | Meta Developer Console → App | Prod | WhatsApp Cloud API |
| `WHATSAPP_WEBHOOK_VERIFY_TOKEN` | Random string for webhook verify | Set in Meta Webhook config | Prod | WhatsApp webhook setup |
| `POSTHOG_API_KEY` | PostHog project API key | PostHog → Project Settings | Both | Analytics events |
| `POSTHOG_HOST` | PostHog instance URL (self-hosted) | Neon → PostHog service URL | Both | Analytics |
| `SENTRY_DSN` | Sentry DSN | Sentry → Project → Settings → Client Keys | Both | Error tracking |
| `LOGFIRE_TOKEN` | Logfire write token | Logfire → Project → Settings | Both | Traces, metrics |
| `JWT_SECRET` | HS256 secret for access tokens | Generate: `openssl rand -hex 32` | Both | Auth, widget tokens |
| `JWT_REFRESH_SECRET` | HS256 secret for refresh tokens | Generate: `openssl rand -hex 32` | Both | Auth |
| `WIDGET_TOKEN_SECRET` | HMAC key for widget tokens | Generate: `openssl rand -hex 32` | Both | Widget API auth |
| `ENCRYPTION_KEY` | Fernet key for encrypting WA tokens | Generate: `cryptography.fernet.Fernet.generate_key()` | Both | WhatsApp channel storage |
| `APP_BASE_URL` | Public API URL (e.g., https://api.brainly.dev) | Cloud Run → Service URL | Both | Magic links, webhooks, widget config |
| `DASHBOARD_URL` | Public dashboard URL | Cloudflare Pages → Custom Domain | Both | Email links, OAuth redirects |
| `FRONTEND_URL` | Widget origin for CORS | Cloudflare Workers → Custom Domain | Both | Widget iframe, CSP |
| `ENVIRONMENT` | `development` \| `staging` \| `production` | Set in Cloud Run / CF Workers env | Both | Config branching |

---

## 11. Database

| Aspect | Value |
|--------|-------|
| **Provider** | Neon Postgres (serverless, branching, pgvector built-in) |
| **MCP Used?** | No — direct `asyncpg` + SQLAlchemy 2.0. MCP adds latency; Neon HTTP API used only for branching in CI. |
| **Dev Project/Branch** | `brainly-dev` / `main` (auto-created by Neon GitHub Action on PR) |
| **Prod Project/Branch** | `brainly-prod` / `main` (separate Neon project, never connected to MCP) |
| **Migrations** | Alembic — run on Cloud Run deploy (init container) + `alembic upgrade head` |
| **Branching Strategy** | PR → Neon branch `preview-<pr_number>` → run migrations → integration tests → merge → `main` |

---

## 12. Testing Strategy, Deployment, Risks

### Testing Strategy
| Layer | Approach | Tools | Coverage Target |
|-------|----------|-------|-----------------|
| **Unit** | Pure functions, prompts, validation, Urdu utilities | `pytest`, `fakeredis`, `respx` mocks | 85% |
| **Integration** | Full API routes with fake services (DB=sqlite+pgvector mock, all externals faked) | `pytest-asyncio`, `httpx.AsyncClient`, `conftest.py` autouse fakes | 70% |
| **Contract** | OpenAPI schema validation on responses | `schemathesis` (optional) | Key endpoints |
| **Live Checks** | Nightly real API calls (opt-in, `make live-check`) | `scripts/live_check_*.py` | 1 per external service |
| **E2E (Critical Flows)** | Playwright: signup → widget install → chat → lead → escalation | `brainly-dashboard/tests/e2e/`, `brainly-widget/tests/e2e/` | 5 flows |
| **Load** | Locust: 100 concurrent widget conversations, 10 RPS API | `scripts/load_test.py` | p95 < 2s |

**Fake Policy:** Every external service has a fake in `tests/fakes/`. Unit/integration tests **never** hit real APIs. Live tests are separate, gated by `LIVE_TESTS=1` env.

### Deployment Target
| Component | Target | Pipeline |
|-----------|--------|----------|
| **API (FastAPI)** | Google Cloud Run (us-central1) | GitHub Actions: build → test → `gcloud run deploy` |
| **Dashboard (React)** | Cloudflare Pages | GitHub Actions: `npm run build` → `wrangler pages deploy` |
| **Widget (Vanilla TS)** | Cloudflare Workers | GitHub Actions: `npm run build` → `wrangler deploy` |
| **Migrations** | Neon (via Cloud Run init container) | `alembic upgrade head` on deploy |
| **pg_cron Jobs** | Neon (SQL) | Applied via migration `cron.schedule()` |

### Top 5 Risks + First Task

| # | Risk | Impact | First Task |
|---|------|--------|------------|
| 1 | **Groq free tier cut (Dec 14, 2026)** → Free tier loses primary LLM | Critical — 100% free users affected | **Week 1:** Add `scripts/monitor_groq.py` tracking daily quota; implement OpenAI-only mode flag for free tier post-cutoff |
| 2 | **Polar.sh rejects Pakistan individual onboarding** → no global billing | Blocker — 0 revenue | **Week 1:** Apply Polar.sh with own card; test Stripe Connect Express flow; document fallback to Pvt Ltd |
| 3 | **Neon free tier pauses after 1 week inactivity** → dev DB sleeps | Medium — breaks CI/dev | **Week 1:** Configure `pg_cron` heartbeat job (`SELECT 1` every 6h) on dev branch |
| 4 | **WhatsApp template approval delays** → cannot send escalation/lead alerts | High — core journey broken | **Week 1:** Submit 5 templates (lead_alert, escalation, booking_confirm, order_status, quote) via Meta Business Manager |
| 5 | **Urdu/Roman Urdu detection accuracy < 90% on messy input** → wrong language answers | Medium — UX degradation | **Week 1:** Build `tests/fixtures/urdu_samples.json` (500 real queries); benchmark `langdetect` + custom heuristics |

---

**Stack in 3 lines:**
- API: FastAPI + SQLAlchemy 2.0 + pgvector on Google Cloud Run (always-free tier); embeddings self-hosted (sentence-transformers); LLM: GPT-4o-mini primary, Groq fallback.
- Dashboard: React/Vite on Cloudflare Pages; Widget: Vanilla TS on Cloudflare Workers (edge, 100K req/day free).
- DB: Neon Postgres + pgvector (1 GB free, branching); Queue: arq + Upstash Redis; Email: Resend; Files: Cloudflare R2.

**Top 3 risks:** Groq cutoff Dec 2026 (Free tier primary LLM), Polar Pakistan onboarding, WhatsApp template approval timeline.

**Assumptions:** MVP = single-user org (1:1 user:org); credits = 1 AI msg / 5 action / 2 WhatsApp; all-MiniLM-L6-v2 runs on API CPU; RLS via middleware `SET LOCAL`; Polar individual onboarding works; XPay needs NTN first.

**What do you want to change?**