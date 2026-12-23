# Brainly

Turn a business's website, documents, FAQs, products, and policies into a branded AI agent that answers customers in Urdu, Roman Urdu, and English, captures and qualifies leads, performs actions, and escalates to humans — all via one JavaScript snippet.

## Stack

| Component | Technology |
|-----------|------------|
| **API** | Python 3.11+, FastAPI 0.115, SQLAlchemy 2.0, pgvector |
| **Dashboard** | React 18, Vite 5, TypeScript 5, Tailwind 3 |
| **Widget** | Vanilla TypeScript, Vite 5 → Cloudflare Workers |
| **Database** | Neon Postgres + pgvector (HNSW index) |
| **Queue** | arq + Upstash Redis |
| **Email** | Resend |
| **Storage** | Cloudflare R2 |
| **LLM (Paid)** | OpenAI GPT-4o-mini |
| **LLM (Free)** | Groq Llama-3.1 |
| **Embeddings** | sentence-transformers/all-MiniLM-L6-v2 (CPU, self-hosted) |
| **Auth** | fastapi-users (email/password, OAuth, magic link, 2FA) |
| **Billing** | Polar.sh (global) + XPay by PostEx (PKR) |
| **Analytics** | PostHog (self-hosted on Neon) |
| **Observability** | Sentry + Logfire |

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 20+
- Git

### Backend (brainly-api)

```bash
# 1. Create virtual environment in brainly-api/.venv
cd brainly-api
python -m venv .venv

# 2. Activate and install dependencies
.venv/bin/pip install -r requirements.txt
.venv/bin/pip install -r requirements-dev.txt

# 3. Copy .env and fill in required values (see docs/ENV_GUIDE.md)
cp .env.example .env  # or use the existing .env with empty values
# Edit .env with your keys

# 4. Run database migrations (requires DATABASE_URL)
.venv/bin/python -m alembic upgrade head

# 5. Start development server
.venv/bin/uvicorn app.main:app --reload
```

API will be at `http://localhost:8000` with docs at `http://localhost:8000/docs`.

### Frontend (brainly-dashboard)

```bash
cd brainly-dashboard
npm create vite@latest . -- --template react-ts
npm install
npm run dev
```

### Widget (brainly-widget)

```bash
cd brainly-widget
npm create vite@latest . -- --template vanilla-ts
npm install
npm run dev
```

## Testing

```bash
# Fast tests (no external services)
cd brainly-api
.venv/bin/python -m pytest

# Live tests (require real API keys in .env)
.venv/bin/python -m pytest -m live

# Lint and format
.venv/bin/ruff check .
.venv/bin/ruff format .
```

## Project Structure

```
brainly-api/           # FastAPI backend
├── app/
│   ├── main.py        # FastAPI app factory
│   ├── core/          # Config, security, database, RLS
│   ├── api/v1/        # API routes
│   ├── models/        # SQLAlchemy models
│   ├── schemas/       # Pydantic schemas
│   ├── services/      # Business logic
│   ├── workers/       # arq background jobs
│   └── utils/         # Utilities
├── migrations/        # Alembic migrations
├── tests/             # Unit, integration, live tests
├── scripts/           # Utility scripts
├── requirements.txt   # Production dependencies
├── requirements-dev.txt # Dev dependencies
└── .env              # Environment variables (gitignored)

brainly-dashboard/     # React dashboard (to be scaffolded)
brainly-widget/        # Vanilla TS widget (to be scaffolded)
```

## Environment Variables

See `brainly-api/docs/ENV_GUIDE.md` for complete documentation on every variable.

**Never commit real secrets.** The `.env` file is gitignored.

## Documentation

- `docs/PRD.md` — Product Requirements
- `docs/TECH_DESIGN.md` — Technical Design
- `docs/DESIGN.md` — Design System
- `docs/TASKS.md` — Task Board
- `docs/STATUS.md` — Project Status
- `brainly-api/docs/ENV_GUIDE.md` — Environment Variables Guide

## Deployment

| Component | Target | Pipeline |
|-----------|--------|----------|
| API | Google Cloud Run | GitHub Actions |
| Dashboard | Cloudflare Pages | GitHub Actions |
| Widget | Cloudflare Workers | GitHub Actions |
| Migrations | Neon (init container) | Cloud Run deploy |

## License

Proprietary — Brainly Team