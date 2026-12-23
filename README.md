# Brainly

Brainly turns a business's website, documents, FAQs, products, and policies into a branded AI agent that answers customers in Urdu, Roman Urdu, and English, captures and qualifies leads, performs actions (booking, order lookup, ticket creation), and escalates to humans with full context — all via one JavaScript snippet.

## Features

- Knowledge ingestion: website crawl, PDF, DOCX, CSV, FAQs, product catalog, policies with auto-sync and status tracking
- Branded chat widget with auto-detected logo, colors, fonts, theme from website + universal JS snippet
- Multi-channel: Website widget + WhatsApp Business (Cloud API)
- Action execution: Lead capture, Booking (Calendly), Order lookup, Ticket creation, Payment links, Custom API actions
- Multi-language: English, Urdu, Roman Urdu (native, not translation) with auto-detection and AI answer grounding with source citations

## Tech stack

FastAPI (Python 3.11+) · React 18 + Vite 5 + TypeScript 5 + Tailwind 3 · Neon Postgres + pgvector (HNSW) · Google Cloud Run / Cloudflare Pages / Cloudflare Workers

## Quick start

1. Clone: `git clone <repo-url> && cd <repo>`
2. Create the venv in `brainly-api/`: `python -m venv .venv` (or `uv venv`)
3. Activate it: `source .venv/bin/activate` (Windows: `.venv\Scripts\activate`)
4. Install: `pip install -r brainly-api/requirements.txt` (or `uv pip install -r brainly-api/requirements.txt`)
5. Fill `.env` (it already lists every name) using `docs/ENV_GUIDE.md`
6. Run: `cd brainly-api && ../.venv/bin/uvicorn app.main:app --reload`, then open `http://localhost:8000/healthz`

## Tests

- Fast tests: `brainly-api/.venv/bin/python -m pytest`
- Live checks (needs real keys): `brainly-api/.venv/bin/python -m pytest -m live`

## Project structure

```
brainly-api/          # FastAPI service (requirements.txt → venv)
brainly-dashboard/    # React + Vite + TypeScript dashboard
brainly-widget/       # Vanilla TS + Vite widget → Cloudflare Workers
docs/                 # PRD, TECH_DESIGN, DESIGN, TASKS, STATUS, ENV_GUIDE
design/               # Widget and dashboard mockups
.opencode/skills/     # Agent skills
```

## Docs

`docs/PRD.md` (what) · `docs/TECH_DESIGN.md` (how) · `docs/DESIGN.md` (look) · `docs/TASKS.md` (plan) · `docs/STATUS.md` (progress)

## License

MIT