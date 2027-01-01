# Brainly - Product Requirements Document

---

## Problem

Small and medium businesses in Pakistan (and similar markets) lose leads and waste staff time answering repetitive customer questions because they cannot offer 24/7 support. Existing solutions are too expensive, require coding, hallucinate answers, don't speak Urdu/Roman Urdu natively, and have unpredictable usage-based pricing.

**Brainly's One Job:** Turn a business's website, documents, FAQs, products, and policies into a branded AI agent that answers customers in Urdu, Roman Urdu, and English, captures and qualifies leads, performs useful actions (booking, CRM/Google Sheet entries, order lookups), and escalates complex cases to a human with full context — all via one JavaScript snippet, no coding, no larger support team.

---

## Users and Tenants

| Aspect | Decision |
|--------|----------|
| **Customer** | SMBs in Pakistan (primary), global secondary — clinics, e-com, academies, real estate, restaurants, service businesses |
| **Tenant Model (MVP)** | Single-user per account (one login = one business). Team/org model in Phase 2. |
| **Roles (Phase 2)** | Owner, Admin, Editor, Viewer, Agent |
| **Onboarding** | WhatsApp-first for Pakistan; email for global |

---

## Goals (MVP - 90 Days)

| Goal | Target |
|------|--------|
| **Activation** | ≥ 40% of signups create agent + install widget |
| **Retention** | ≥ 60% weekly active orgs |
| **Resolution Rate** | ≥ 50% conversations resolved without human |
| **Lead Capture** | ≥ 20% conversations generate a lead |
| **Time to Value** | ≤ 10 min from signup → live widget |
| **Cost per Org** | ≤ $2/mo COGS |
| **Revenue** | ≥ 10 paying orgs (Starter/Growth) |
| **NPS** | ≥ 40 |

---

## Non-Goals (Explicitly OUT of MVP)

- Instagram DM, Facebook Messenger, Telegram, Email, SMS, Voice channels
- Slack, Teams, Zendesk, HubSpot, Salesforce, Zapier, Make, n8n integrations
- Advanced actions: booking reschedule, order cancel/return/refund, inventory, subscription mgmt
- Human agent workspace: assignment, routing, priority escalation, internal notes, ticket tracking
- Advanced analytics: channel/agent performance, AI insights, reasoning traces, scheduled reports
- White-label: remove "Powered by Brainly", multi-brand, custom domain dashboard
- Mobile apps (Android/iOS admin)
- Voice (STT/TTS, voice messages)
- Developer platform: REST API, SDKs, CLI, multi-tenant API
- Compliance: SOC2, HIPAA, ISO27001 artifacts
- Custom LLM fine-tuning per org
- A/B testing widget variants
- Marketplace: pre-built actions, reseller program

---

## Features (Must/Should/Could)

### Must Have (MVP)

| ID | Feature | Tag |
|----|---------|-----|
| M1 | Knowledge ingestion: website crawl, sitemap, PDF, DOCX, TXT, CSV, FAQs, product catalog, policies | mine |
| M2 | Auto-sync knowledge base on schedule or webhook | mine |
| M3 | Knowledge-source status (processing/ready/failed) + manual retrain button | mine |
| M4 | Branded chat widget: auto-detect logo, colors, fonts, theme from website + universal JS snippet | mine |
| M5 | Multi-channel: Website widget + WhatsApp Business (Cloud API) | mine |
| M6 | Action execution: Lead capture (form in chat), Booking (Calendly), Order lookup, Ticket creation, Payment links, Custom API actions | mine |
| M7 | Human escalation with full transcript + context summary + conversation status (ongoing/ended/escalated) | mine |
| M8 | Multi-language: English, Urdu, Roman Urdu (native, not translation) + auto-detection | mine |
| M9 | AI answer grounding with source citations (doc + chunk reference) | mine |
| M10 | "I don't know" fallback with graceful handoff + hallucination-control restricted mode | mine |
| M11 | Custom agent instructions: tone, persona, guardrails, topic restrictions, banned keywords, competitor blocking | mine |
| M12 | Test playground before deployment: sample questions, accuracy review, answer editing, flagging | mine |
| M13 | Analytics dashboard: conversations, resolution rate, leads, handoffs, topics, sentiment, token/credit usage | mine |
| M14 | Unanswered question log + gap report (weekly digest) + knowledge-gap identification | mine |
| M15 | Conversation memory: short-term (last 10-20 turns) + long-term user profile (preferences, history summary) | mine |
| M16 | Streaming responses (SSE/WebSocket): real-time token streaming for perceived speed | mine |
| M17 | Output validation & sanitization: PII redaction, markdown/HTML sanitization, structured output via Instructor | mine |
| M18 | AI Guardrails: prompt injection detection, input sanitization, system prompt protection, jailbreak logging | mine |
| M19 | Per-conversation rate limiting: token budget, burst protection, abuse detection | mine |
| M20 | Content moderation for inputs: profanity, spam, malicious patterns (SQLi, XSS) | mine |
| M21 | Audit trail for AI decisions: every tool call, retrieval result, confidence score, guardrail trigger | mine |
| M22 | Fallback/degraded modes: "Safe mode" (FAQ only) when LLM down; cached responses for common queries | mine |
| M23 | LLM provider abstraction + fallback (GPT-4o-mini primary, Groq Llama-3.1 fallback) + token tracking per org | mine |
| M24 | Vector DB + embedding model (pgvector on Neon, sentence-transformers all-MiniLM-L6-v2 self-hosted) + re-index control | mine |
| M25 | Conversation tagging/categorization (auto + manual) + custom tags for analytics | mine |
| M26 | Bot response time SLA monitoring + alerting (p50/p95/p99 per org) | mine |
| M27 | Sign-up/login: Email + password + magic link + Google/Microsoft OAuth | mine |
| M28 | Two-factor authentication (2FA) — TOTP + backup codes | mine |
| M29 | Team/organization model: invite members, roles (Owner, Admin, Editor, Viewer, Agent) | mine |
| M30 | Role-based access control per workspace + cross-workspace isolation | mine |
| M31 | Plans & usage limits: Credit-based (Free 500/mo, Starter 5K, Growth 25K) + usage dashboard | mine |
| M32 | Billing & payments: Polar.sh (global MoR) + XPay by PostEx (local PKR: JazzCash, Easypaisa, Raast, Cards) + bank transfer | mine |
| M33 | Settings: Branding, knowledge sources, channels, escalation rules, business hours, domain whitelist | mine |
| M34 | Email notifications: new lead, escalation, daily digest, usage alerts | mine |
| M35 | Conversation export (CSV/JSON) + data-deletion request workflow + customer-data export | mine |
| M36 | Audit log (who changed what, when) + team activity log | mine |
| M37 | API keys + webhook endpoints for developers + webhook signature verification | mine |
| M38 | Data isolation per org (no cross-tenant leakage) + encryption at rest (Neon) + in transit (TLS) | mine |
| M39 | Rate limiting & abuse protection + IP blocking + session expiry + spam protection | mine |
| M40 | Delete account + data purge | mine |
| M41 | Email verification on signup + password reset flow (magic link) + session management | mine |
| M42 | Invite acceptance flow with expiration + role change audit + DPA template for customers | mine |
| M43 | Cookie consent banner + privacy policy / ToS acceptance + marketing opt-in | mine |
| M44 | Automatic brand detection from website: logo, colors, fonts, theme → widget config | mine |
| M45 | Native Urdu + Roman Urdu support (not translation) + transliteration built-in | mine |
| M46 | WhatsApp-first onboarding for Pakistani/global businesses | mine |
| M47 | Pre-built business templates: E-commerce, Clinic, Restaurant, Academy, Real Estate, Service Business, Travel | mine |
| M48 | AI-generated FAQ from website & documents | mine |
| M49 | Conversation intelligence: auto-tag topics, sentiment, FAQ gaps, intent detection | mine |
| M50 | One-click website widget generator + universal JS snippet for any site/app | mine |
| M51 | Action library: Shopify, WooCommerce, Calendly, Stripe, WhatsApp Business API, Google Sheets, Airtable | mine |
| M52 | Predictable subscription pricing (credit-based, not usage-based surprise) | mine |
| M53 | No-code setup: upload docs/links → live agent in minutes | mine |
| M54 | Local courier tracking: TCS, Leopard, PostEx, Trax + COD order workflow | mine |
| M55 | Local payment integrations: XPay by PostEx (JazzCash, Easypaisa, Raast, Cards, Bank) + subscriptions | mine |
| M56 | AI answer-confidence score shown in dashboard | mine |
| M57 | WhatsApp template message management UI (create, submit, approve, sync) + 24-hr window handling | mine |
| M58 | Urdu RTL widget support + Roman Urdu input helper (onscreen keyboard / transliteration toggle) | mine |

### Should Have (Post-MVP Phase 2)

| ID | Feature | Tag |
|----|---------|-----|
| S1 | Multiple workspaces per account + white-label option for agencies | mine |
| S2 | Data-retention settings + PII detection/masking + sensitive-data redaction | mine |
| S3 | Global language auto-detection (beyond En/Ur) + Arabic, Hindi, Turkish, Indonesian, etc. | mine |
| S4 | AI content suggestions for missing FAQs + auto-improvement recommendations | mine |
| S5 | More channels: Instagram DM, Facebook Messenger, Telegram, Email, SMS, Voice call | mine |
| S6 | More integrations: Slack, Teams, Zendesk, HubSpot, Salesforce, Gmail, Outlook, Zapier, Make, n8n | mine |
| S7 | Advanced actions: Booking rescheduling, order cancellation, returns, refunds, exchanges, inventory check, subscription mgmt | mine |
| S8 | Advanced human agent: assignment, business-hours routing, priority/sentiment/VIP escalation, internal notes, tagging, ticket assignment/resolution tracking, email escalation | mine |
| S9 | Advanced analytics: channel/agent-wise performance, booking/order reports, sentiment analysis, AI-generated insights, reasoning/action traces, knowledge-source usage, model usage, scheduled email reports, CSV/Excel/PDF export | mine |
| S10 | Advanced testing: real customer-scenario simulation, edge-case testing, regression testing, saved/bulk test cases, test-suite re-run, human answer review, feedback loop, action/workflow testing, conversation trace viewing, reasoning explanation, tool-call logging, prompt versioning | mine |
| S11 | Advanced customization: custom font, favicon, chat header/footer, thank-you message, background, bubble icon, white-label, remove "Powered by", multi-brand workspace, location/language-specific agents | mine |
| S12 | Widget UX enhancements: full-page chat page, embedded inline chat, voice messages (STT/TTS), product cards, order-tracking card, booking widget, payment-link widget, transcript download, dark/light mode, custom CSS, file/image attachment | mine |
| S13 | WhatsApp enhancements: catalog support, template messages, COD workflow | mine |
| S14 | Billing enhancements: annual discount, credit top-up, plan downgrade, add-ons (extra WhatsApp credits, storage, seats), coupons, refund workflow, multi-currency, tax/GST, trial-expiry reminders | mine |
| S15 | AI enhancements: FAQ generator from docs, product-description generator, support-reply suggestions, lead scoring, topic clustering, content suggestions, response rewriting, translation, tone adjustment, answer validation, conversation coaching, business-performance recommendations | mine |
| S16 | Knowledge enhancements: Excel upload, Notion/Google Drive/Dropbox/Help Center integration, auto-retrain on content update, version history, structured-data tables/CSV lookup, search, duplicate detection, freshness indicator, internal-only docs | mine |

### Could Have (Phase 3 / Enterprise)

| ID | Feature | Tag |
|----|---------|-----|
| C1 | Advanced security: API-key rotation, SOC2 roadmap, HIPAA-ready controls, backup/recovery, uptime monitoring, incident alerts | mine |
| C2 | Developer platform: REST API, SDKs (JS, Python), CLI, multi-tenant API, webhook management | mine |
| C3 | Mobile app (React Native) for agents: push notifications, mobile-first owners | mine |
| C4 | White-label reseller program + marketplace for pre-built actions | mine |
| C5 | A/B test widget variants + custom LLM fine-tuning per org | mine |
| C6 | SOC2 / ISO27001 compliance artifacts | mine |

---

## User Stories (Linked to Feature IDs, Checkable Acceptance Criteria)

| Story | Feature IDs | Acceptance Criteria |
|-------|-------------|---------------------|
| As a business owner, I want to upload my website/PDFs and have a live chat widget in ≤10 min | M1, M3, M4, M12, M53 | ☐ Signup → upload → widget code generated → test playground works → install on site |
| As a visitor, I want to ask questions in Urdu/Roman Urdu/English and get accurate answers with sources | M8, M9, M10, M45 | ☐ Auto-detect language → answer in same language → show source citations → "I don't know" triggers handoff |
| As a business owner, I want to capture leads from chat and see them in my dashboard | M6, M13, M34 | ☐ Lead form appears in chat → submitted lead shows in dashboard → email notification sent |
| As a business owner, I want customers to book appointments via chat | M6, M7, M51 | ☐ Calendly connected → visitor books slot → confirmation in chat → appears in dashboard |
| As a business owner, I want to see order status when customer asks | M6, M7, M51, M54 | ☐ Shopify/WooCommerce connected → visitor gives order ID → bot returns status + tracking |
| As a business owner, I want complex queries escalated to me on WhatsApp with full context | M5, M7, M15, M46 | ☐ Escalation triggered → WhatsApp notification with transcript + summary → I reply from phone |
| As a business owner, I want predictable monthly pricing without surprise bills | M31, M32, M52 | ☐ Credit-based plans → usage dashboard shows remaining → soft limit warning → top-up option |
| As a business owner, I want my data isolated and secure | M38, M39, M43 | ☐ No cross-tenant data access → encryption at rest/in transit → GDPR/PDPA compliant |
| As a Pakistani business, I want to pay in PKR via JazzCash/Easypaisa | M32, M55 | ☐ Local checkout works → subscription activates → invoice generated |
| As a global business, I want to pay via card/Apple Pay | M32 | ☐ Polar.sh checkout works → subscription activates → invoice generated |

---

## Core User Journeys (Step by Step)

### Journey 1: Signup → Live Widget (The "Aha!" Moment)
1. Visitor lands on Brainly site → clicks "Start Free"
2. Enters email + password → magic link sent → verifies email
3. Onboarding: "What's your website?" → enters URL
4. Brainly crawls site → extracts logo, colors, fonts, content → auto-generates widget config
5. Owner reviews in playground → tests 3 questions in Urdu/English → satisfied
6. Copies JS snippet → pastes on their site (WordPress/Shopify/custom)
7. Widget live → first visitor chats → owner gets lead notification
**Features:** M1, M3, M4, M8, M9, M12, M27, M41, M44, M50, M53

### Journey 2: WhatsApp-First Onboarding (Pakistan)
1. Owner clicks "Connect WhatsApp" in dashboard
2. Redirected to Meta embedded signup → verifies business → connects phone number
3. Brainly syncs as WhatsApp Business API provider
4. Owner tests: sends "Hi" to their WhatsApp number → bot replies in Urdu
5. Customer messages business on WhatsApp → bot answers → lead captured
6. Complex query → owner gets notification on their WhatsApp → replies directly
**Features:** M5, M6, M7, M8, M15, M34, M46, M57

### Journey 3: Lead Capture → Qualification → Action
1. Visitor asks "Price for wedding package?" on widget
2. Bot answers from knowledge base + asks "Want a quote? Enter phone"
3. Visitor enters phone → lead captured → tagged "wedding" + "high intent"
4. Owner sees lead in dashboard → clicks "Send Quote" → custom action triggers
5. Quote sent via WhatsApp template → lead status updated to "quoted"
**Features:** M6, M13, M15, M25, M34, M49, M51

### Journey 4: Order Lookup Self-Serve
1. Customer asks "Where's my order #12345?"
2. Bot calls Shopify API → returns status + TCS tracking link
3. Customer clicks tracking → sees live location
4. No human involved → resolution rate++
**Features:** M6, M9, M13, M51, M54

### Journey 5: Human Escalation with Context
1. Customer asks complex legal question → bot triggers "I don't know" fallback
2. Offers "Talk to human" → customer accepts
3. Owner gets WhatsApp notification: "Escalation: [summary] [transcript link]"
4. Owner replies on WhatsApp → customer sees reply in widget/WhatsApp
5. Conversation marked "escalated" → analytics track handoff
**Features:** M5, M7, M10, M15, M21, M34, M46

### Journey 6: Continuous Improvement Loop
1. Weekly digest email: "12 unanswered questions this week"
2. Owner clicks "View gaps" → sees clustered topics (e.g., "refund policy", "delivery time")
3. Clicks "Add to FAQ" → Brainly generates answer from site content → owner approves
4. Knowledge base updated → widget re-indexed → future visitors get answer
**Features:** M2, M14, M24, M48, M49, M58

---

## Plans and Limits Table

| Tier | Monthly Credits | Price (Global) | Price (PKR) | Includes |
|------|-----------------|----------------|-------------|----------|
| **Free** | 500 | $0 | PKR 0 | 1 agent, website widget, 5 knowledge sources, basic analytics, email support |
| **Starter** | 5,000 | $29/mo | ~PKR 8,000/mo | + WhatsApp channel, 20 knowledge sources, actions (booking, order lookup), lead capture, priority email |
| **Growth** | 25,000 | $79/mo | ~PKR 22,000/mo | + 5 team seats, 100 knowledge sources, custom actions, webhooks, API access, Slack alerts, phone support |

**Credit Costs (Assumption):**
- 1 AI message = 1 credit
- 1 action execution (booking, order lookup, ticket) = 5 credits
- 1 WhatsApp message = 2 credits
- 1 voice minute (STT/TTS, Phase 2) = 20 credits

**Overage:** Soft limit with email warning → top-up packs (10K credits for $15)

---

## External Services List

| Service | Purpose | Cost | Free Tier | Status |
|---------|---------|------|-----------|--------|
| **OpenAI GPT-4o-mini** | Primary LLM for Growth tier | $0.15/1M in, $0.60/1M out | $5 credit | ✅ Verified |
| **Groq (Llama-3.1-70B/8B)** | Primary LLM for Free tier, fallback for Starter/Growth | Free tier: 10 req/min, 100 req/day per model (cutting Dec 14, 2026) | ✅ But shrinking | ⚠️ Monitor |
| **NVIDIA NIM** | Primary LLM for Starter tier ($29/mo) | Per $29/mo plan | — | — |
| **sentence-transformers (all-MiniLM-L6-v2)** | Embeddings (self-hosted CPU) | $0 | ✅ Free | ✅ Verified (~150-250 texts/sec/core) |
| **Neon Postgres + pgvector** | Primary DB + Vector search | $19/mo paid | ✅ 1 GB storage, 100 CU-hours/project/mo | ✅ Verified |
| **Meta Cloud API (WhatsApp)** | WhatsApp channel | ~$0.005-0.008/convo after 1,000 free service convos/mo | ✅ 1,000 free service convos/mo/number | ✅ Verified (Nov 2024 model) |
| **Resend** | Email (magic links, notifications) | $1/10K emails | ✅ 3K/mo free | ✅ Verified |
| **Cloudflare R2** | File storage (PDFs, uploads) | $0.023/GB/mo | ✅ 10 GB/mo, no egress | ✅ Verified |
| **fastapi-users** | Auth (email/password, OAuth, magic link, 2FA, RBAC) | Self-hosted | ✅ Free | ✅ Verified |
| **arq + Upstash Redis** | Task queue + cache + rate limiting | Serverless Redis | ✅ 10K req/day, 256 MB | ✅ Verified |
| **Polar.sh** | Global MoR (cards, Apple Pay, tax) | Starter: 5% + $0.50/txn (no monthly fee) | ✅ No monthly fee | ✅ Pakistan individual onboarding via Stripe Connect Express |
| **XPay by PostEx** | Local PKR (JazzCash, Easypaisa, Raast, Cards, Bank) | ~0.3% platform + MDR (~2-3% total) | ❌ No free tier | ✅ Individual onboarding (requires NTN), subscriptions |
| **PostHog (self-hosted on Neon)** | Product analytics + feature flags | Self-hosted | ✅ Unlimited | ✅ Verified |
| **Sentry + Logfire** | Error tracking + performance monitoring | Free tiers | ✅ 5K errors, 10K traces | ✅ Verified |
| **pg_cron (on Neon)** | Scheduled jobs (sync, retrain, digests) | Runs on Neon compute | ✅ Free | ✅ Verified |
| **Google Cloud Run** | API hosting (Python/FastAPI containers) | Always Free: 2M req/mo, 360K GB-sec, 180K vCPU-sec | ✅ Generous always-free | ✅ Recommended for API |
| **Cloudflare Pages** | Dashboard hosting (React/Vite) | Free | ✅ Unlimited sites, 500 builds/mo | ✅ Verified |
| **Cloudflare Workers** | Widget hosting (Vanilla TS) | Free | ✅ 100K req/day, 1 KV namespace | ✅ Verified |

---

## Unit Economics (Assumption — Per Starter Org/Month)

| Component | Monthly Cost (at 5K credits usage) |
|-----------|-----------------------------------|
| GPT-4o-mini (3K msgs × ~500 tok) | ~$0.50 |
| Groq fallback (10%) | $0 (free tier, but monitor limits) |
| Embeddings (self-hosted, CPU) | $0 (runs on API server) |
| Neon (shared across orgs) | ~$0.10 |
| WhatsApp (500 convos) | $0 (first 1K free) |
| Resend (100 emails) | $0 (free tier: 3K/mo) |
| Cloudflare R2 (1 GB) | $0 (free tier: 10 GB) |
| Upstash Redis (queue + cache) | $0 (free tier: 10K req/day) |
| Google Cloud Run (API hosting) | $0 (always-free tier covers ~50 orgs) |
| Cloudflare Pages (Dashboard) | $0 (free) |
| Cloudflare Workers (Widget) | $0 (free tier: 100K req/day) |
| Sentry/Logfire | $0 (free tier) |
| **Total COGS** | **~$0.60/mo** |
| **Revenue (Starter $29)** | **$29** |
| **Gross Margin** | **~98%** |

> **Assumption**: Free tiers cover MVP + early customers (~50 orgs). First paid costs: Polar/XPay fees (on revenue), Google Cloud Run (beyond free tier at ~100+ orgs), Neon paid tier ($19/mo at ~100 orgs), WhatsApp beyond 1K convos/number.

---

## Success Metrics

| Metric | Target (90 Days) | Measurement |
|--------|------------------|-------------|
| Activation Rate | ≥ 40% | `widget_installed = true` + `knowledge_sources ≥ 1` |
| Weekly Retention | ≥ 60% | Org has ≥ 1 conversation/week |
| Resolution Rate | ≥ 50% | `escalated = false` + `user_feedback ≠ negative` |
| Lead Capture Rate | ≥ 20% | `lead_captured = true` |
| Time to Value | ≤ 10 min | Onboarding funnel timestamps |
| COGS per Org | ≤ $2/mo | Actual infra bills / active orgs |
| Paying Orgs | ≥ 10 | Polar/XPay webhooks |
| NPS | ≥ 40 | In-app microsurvey Day 30/60/90 |

---

## Constraints (Every Account & Key You Must Create)

### Immediate (Day 1, $0)
- [ ] **GitHub Student Pack** (student email) → $100 DigitalOcean, $150 AWS, free .me domain
- [ ] **`brainly@` email** (Gmail or custom domain from Namecheap via GitHub Student Pack)
- [ ] **Neon** (Postgres + pgvector) — `brainly@`
- [ ] **Cloudflare** (R2, Workers, Pages) — `brainly@`
- [ ] **Resend** (email) — `brainly@`
- [ ] **Upstash** (Redis) — `brainly@`
- [ ] **Sentry + Logfire** (observability) — `brainly@`
- [ ] **PostHog** (analytics) — `brainly@`
- [ ] **Groq** (LLM fallback) — `brainly@`
- [ ] **NVIDIA** (LLM primary for Starter tier) — `brainly@`
- [ ] **OpenAI** (LLM primary for Growth tier, $5 credit) — `brainly@`
- [ ] **GitHub** (3 repos: brainly-api, brainly-dashboard, brainly-widget) — `brainly@`
- [ ] **Google Cloud** (Cloud Run for API hosting) — `brainly@` (needs credit card for verification, but always-free tier)

### Week 1
- [ ] **Meta Business Manager** → WhatsApp Business Account (Cloud API) — `brainly@`

### Week 2-4 (Phase 0)
- [ ] **Polar.sh** (Global MoR) — `brainly@` — Individual onboarding via Stripe Connect Express, 30 min, free to try ⚠️ Verify Pakistan individual approval
- [ ] **FBR NTN Registration** (Free, prerequisite for XPay) — `iris.fbr.gov.pk` — CNIC + SIM registered to CNIC + email, 15-25 min, select "Business Income - IT Export"
- [ ] **XPay by PostEx** (Local PKR) — `brainly@` — Individual track: NTN certificate + CNIC + bank statement + business description, 1-3 days after NTN

### Month 2-3 (After Revenue — Optional Upgrade)
- [ ] **Pakistani Pvt Ltd registration** (~PKR 10-20K) — for lower XPay rates, alternative local gateways (SwichPay, Safepay), local compliance
- [ ] **Pakistani business bank account** — for business-grade payouts

### Blockers & Workarounds

| Blocker | Workaround |
|---------|------------|
| Dodo Payments: NO Pakistan founder onboarding (even with US LLC) | Use Polar.sh instead — supports Pakistan individuals via Stripe Connect Express |
| Mercury/Relay/Wise Business: NO Pakistan-resident founders | Use Polar.sh payouts to Pakistani bank (via Stripe Express) OR Payoneer |
| US LLC + US Bank: Not needed for Polar.sh | Polar.sh onboards individuals/entities in Pakistan directly |
| Cloudflare Workers Python: NO external packages (requirements.txt) yet | Deploy API on Google Cloud Run (containers, full Python support) |
| Railway/Render free tier: NOT enough for 24/7 API | Google Cloud Run always-free tier covers 2M req/mo |
| Groq free tier: CUTTING to 100 req/day Dec 14, 2026 | Monitor; fallback to GPT-4o-mini only if needed |
| Pakistan PDPA 2023 (draft): Data localization may require PK-hosted data | Neon US regions may violate future law; plan for PK-hosted Postgres fallback |
| XPay: Individual track requires NTN (free, 15-25 min on FBR IRIS) | Register NTN first → then XPay individual track → Phase 1: Pvt Ltd for lower rates |
| Polar.sh: Pakistan individual approval not guaranteed | Test onboarding Week 1; have PK Pvt Ltd backup; Paddle as alternative |

---

## Parking Lot (Post-MVP Ideas)

- Voice messages (STT/TTS) in widget
- Custom LLM fine-tuning per org
- Marketplace for pre-built actions
- White-label reseller program
- SOC2/ISO27001 compliance
- A/B testing widget variants
- Mobile apps for agents
- Advanced human agent workspace
- Developer platform (REST API, SDKs, CLI)

---

## Open Questions (Each with Owner)

| Question | Owner | Status |
|----------|-------|--------|
| Exact pilot offer (price, duration, support level) for 3-5 Pakistani businesses? | Founder | 🔄 Define this week |
| Which 3 pilot customers to approach first? | Founder | 🔄 Identify this week |
| Urdu/Roman Urdu transliteration library choice (custom vs existing)? | AI Engineer | 🔄 Research |
| WhatsApp template approval timeline for common use cases (lead, booking, order)? | Founder | 🔄 Submit Week 1 |
| Brand detection accuracy on Pakistani sites (often messy HTML)? | AI Engineer | 🔄 Test Week 1 |
| Polar.sh: Pakistan individual onboarding approval test | Founder | 🔄 Week 1 — apply & test with own card |
| FBR NTN: Register on IRIS (iris.fbr.gov.pk) — verify SIM on own CNIC | Founder | 🔄 Week 1 — prerequisite for XPay |
| XPay: Individual track approval timeline after NTN | Founder | 🔄 Week 2 — apply immediately after NTN |
| Google Cloud Run: verify always-free tier covers FastAPI + pgvector + arq | AI Engineer | 🔄 Week 1 |

---

## 5-Line Summary

1. **Problem:** Pakistani SMBs lose leads/waste time — no 24/7 support, existing bots expensive, hallucinate, don't speak Urdu/Roman Urdu natively.

2. **Solution:** Brainly = zero-setup FAQ bot in Urdu/Roman Urdu. Upload website/PDFs → live widget in 5 min via JS snippet. Answers with sources, captures leads, books appointments, looks up orders, escalates to WhatsApp with full context.

3. **Stack:** 3 repos — FastAPI (SQLAlchemy 2.0, pgvector, fastapi-users, arq, sentence-transformers) on **Google Cloud Run**; React/Vite dashboard on Cloudflare Pages; Vanilla TS widget on Cloudflare Workers. All free tiers to ~50 orgs.

4. **Business:** Credit-based pricing ($29/$79, PKR ~8K/22K). **Polar.sh (global MoR, supports Pakistan) + XPay by PostEx (local PKR, needs NTN)**. Zero-budget launch: GitHub Student Pack → free tiers → 3 pilots at PKR 8K/mo → revenue funds PK incorporation → automate.

5. **Success (90 days):** 40% activation, 60% retention, 50% resolution, 20% lead capture, 10 paying orgs, ≤$2 COGS/org, NPS ≥40.

---

**What would you change?**