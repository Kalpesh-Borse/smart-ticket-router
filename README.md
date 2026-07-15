# Smart Ticket Router (Memsy)

An AI service that reads a support ticket for **Memsy** (a hosted memory
infrastructure product for AI apps) and routes it — returning **valid JSON** with
exactly four fields: `category`, `priority`, `assigned_team`, and a one-line
`reasoning`.

```json
{
  "category": "Security & Privacy",
  "priority": "High",
  "assigned_team": "Core Infrastructure",
  "reasoning": "Cross-tenant data is exposed to the wrong customer, a data-protection breach, so Security & Privacy at High."
}
```

---

## What it does

Support teams get flooded with tickets. This router reads any ticket and decides,
in about a second, **what kind of problem it is, how urgent it is, and which team
owns it** — with a short reason you can audit. The output is structured JSON, so
it can plug straight into an automated support workflow.

- **10 categories** (problem-type based): Integration & SDK · Memory Extraction ·
  Retrieval & Search Quality · Performance & Availability · Security & Privacy ·
  Billing & Account · Documentation · Feature Request · Other / Needs Review ·
  Insufficient / Irrelevant (off-topic / no real issue → bounced back to the user).
- **3 priorities** (business impact only, never tone): High / Medium / Low.
- **5 teams**: Developer Support · Memory & Data Engineering · Core Infrastructure
  · Billing & Accounts · Triage / Escalation.

Full design and the reasoning behind every choice: [`docs/design.md`](docs/design.md)
and [`docs/decisions.md`](docs/decisions.md).

## How it works (reliability first)

The output format is guaranteed by **OpenAI Structured Outputs** with a strict
JSON schema (enums for category/priority, no extra fields, nothing missing). The
prompt focuses on the *decisions*, not the format. The full pipeline:

```
input guard → size handling (cleanup → extract → or reject) → LLM (strict schema, temp 0 + seed)
            → validate + retry once → derive team in code → 4-field JSON
```

Anything unexpected — empty input, a bad API key, a network error — returns a safe
"Needs Review" fallback instead of crashing.

## Architecture

The routing logic is a reusable Python package (`ticket_router/`). Two things sit
on top of it, and neither changes the logic:

- **`api_server.py`** — a thin **FastAPI** HTTP layer that exposes the router over
  the web. This is what the web dashboard talks to.
- **Two interfaces** — a **Next.js dashboard** (`frontend/`, the primary UI) and a
  **Streamlit app** (`app.py`, a quick single-file alternative).

```
Browser (Next.js)  ── HTTP ──►  FastAPI (api_server.py)  ── calls ──►  route_ticket()   [core]
Streamlit / CLI    ───────────────────────  call route_ticket() directly  ─────────────►
```

## Setup

**Prerequisites:** Python 3.10+ and an OpenAI API key (plus Node.js 18+ if you
want to run the Next.js dashboard).

```bash
# 1. clone, then from the project root:
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 2. add your API key
cp .env.example .env
# open .env and set OPENAI_API_KEY=sk-...
```

That's it. Your key lives in `.env`, which is git-ignored — it never gets committed.

## Usage

### Web dashboard (Next.js — recommended)

This runs as **two services**.

**Terminal 1 — the API** (from the project root):
```bash
source .venv/bin/activate
uvicorn api_server:app --reload --port 8000
```

**Terminal 2 — the frontend** (from the `frontend/` folder; needs Node 18+):
```bash
cp .env.local.example .env.local     # points at http://localhost:8000
npm install
npm run dev                          # open http://localhost:3000
```

The dashboard has a ticket form, a sample-ticket picker, document upload, an
animated result card with a raw-JSON view, and a **Benchmark** page (manual-vs-AI
timing over all samples). Dark mode included.

### Streamlit UI (quick alternative)
```bash
streamlit run app.py
```
Paste a ticket or attach a document; the sidebar loads samples and the expander
runs the before/after benchmark.

### Command line
```bash
python -m ticket_router.cli "Ingestion is returning 502s and our app is down"
```

### Use it in your own code
```python
from ticket_router import route_ticket

result = route_ticket("How do I set a custom base_url in the Python SDK?")
print(result.to_output_dict())
```

### Run all 20 samples + before/after timing
```bash
python scripts/run_samples.py
```

## Testing

```bash
pytest
```
The tests mock the LLM call, so they run **without an API key** and verify the
input guard, team derivation, retry, graceful fallback, the 4-field contract, and
the reasoning length cap.

## Project structure

```
ticket_router/    # the reusable routing engine (the core — unchanged by the UI)
  taxonomy.py   # categories, priorities, teams, and the category→team rule
  schema.py     # the LLM output model + the 4-field output contract
  prompts.py    # system prompt + few-shot + extraction template
  config.py     # env-based config (.env), temperature 0 + seed
  router.py     # the service: guard → cleanup → LLM → validate → derive team
  preprocess.py # regex cleanup + document (PDF/text) parsing
  cli.py        # command-line interface
  samples.py    # 20 sample tickets (incl. edge cases)
api_server.py     # FastAPI HTTP layer (what the Next.js dashboard calls)
app.py            # Streamlit web form (quick alternative UI)
frontend/         # Next.js + TypeScript + Tailwind dashboard
scripts/run_samples.py   # batch run + before/after timing
tests/            # tests that run without an API key
docs/             # design spec, decision log, EDD, knowledge base
```

## Edge cases handled

Empty / whitespace / punctuation-only / emoji-only (handled before any API call),
off-topic or no-real-issue messages (bounced back to the user), very short or
vague ("broken"), ambiguous tickets (reasoning explains the choice), angry tone
(judged by impact, not emotion), prompt injection (ticket text is data, never
instructions), pasted stack traces/logs, non-English, and very long tickets or
uploaded documents (regex cleanup → structured extraction → rejected if truly huge).

## Before / after

Routing a ticket by hand (reading, deciding category/priority/team) takes a human
roughly ~45 seconds. The router does it in about a second — see
`scripts/run_samples.py` or the batch demo in the web app for a live comparison
over 20 tickets.

## Limitations & future work (honest notes)

- `temperature=0` + a fixed `seed` make output *near*-deterministic, not 100%
  identical every time.
- No ticket history, so duplicate detection is out of scope.
- The category/priority/team taxonomy is our own design (Memsy publishes no
  official support taxonomy) — grounded in Memsy's documented feature areas.
- Future: the router could use Memsy itself to *remember* how similar tickets were
  routed before, improving consistency over time.

## Documentation

- [`docs/engineering-design-document.md`](docs/engineering-design-document.md) — the full engineering story: every decision, alternative, trade-off, risk, and mentor Q&A.
- [`docs/design.md`](docs/design.md) — the short, current design spec.
- [`docs/decisions.md`](docs/decisions.md) — the decision log (D-001…D-020).
- [`docs/mentor-qa.md`](docs/mentor-qa.md) — quick mentor Q&A cheat-sheet.
- [`docs/knowledge-base/memsy-research.md`](docs/knowledge-base/memsy-research.md) — the Memsy research used as reference.
