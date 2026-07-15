# Decision Log

A lightweight record of significant decisions — technical and process — with the
reasoning behind them. Inspired by Architecture Decision Records (ADRs), kept
deliberately simple. The point is that a reviewer (or future us) can see *why* a
choice was made, not just *what* was chosen.

Each entry: **date · decision · context · rationale · status.**

---

## D-001 · Build as an independent project (not inside the `api` repo)

- **Date:** 2026-07-13 · **Status:** Accepted
- **Decision:** Standalone project at
  `/Users/kalpesh.borse/Projects/smart-ticket-router`, separate from `api`.
- **Rationale:** `api` is unrelated; independence avoids coupling and keeps the
  work self-contained for evaluation.

## D-002 · `api` repository is out of scope

- **Date:** 2026-07-13 · **Status:** Accepted
- **Decision:** `api` will not be used or referenced unless explicitly requested.

## D-003 · Domain = HR Management Software (HRMS)

- **Date:** 2026-07-13 · **Status:** ~~Accepted~~ **SUPERSEDED by D-007.**
- **Decision (original):** Route tickets for an HRMS product.
- **Why superseded:** The owner obtained a comprehensive Memsy research document
  (official docs / site / GitHub), which removes the main risk that had made us
  avoid Memsy. See D-007.

## D-003a · Memsy rejected as the domain

- **Date:** 2026-07-13 · **Status:** ~~Accepted~~ **SUPERSEDED by D-007.**
- **Why superseded:** The rejection assumed we had no reliable Memsy ground
  truth. The research document now provides a documented support taxonomy,
  priorities, teams, and 100 example tickets — so routing can be defended from
  the document rather than guessed.

## D-004 · Model provider = OpenAI

- **Date:** 2026-07-13 · **Status:** Accepted
- **Decision:** Build on the OpenAI API (key provided for the internship).
- **Rationale:** Structured Outputs (schema-guaranteed JSON) + `seed` directly
  serve reliability/consistency rubric items (M4S1, M4S2, M4B1).

## D-005 · Timeline = 2 working days → compressed plan, honest commits

- **Date:** 2026-07-13 · **Status:** Accepted
- **Decision:** ~2 days available (2026-07-13 & 2026-07-14). Converge-and-build;
  small honest commits; **no backdating** to fake a longer history.
- **Rationale:** The 2-week commit-spread item (M4D3) can't be honestly met in 2
  days; it is a tiny fraction of the grade and faking it risks trust.

## D-006 · Git initialized on `main`

- **Date:** 2026-07-13 · **Status:** Accepted
- **Decision:** Repo initialized; design docs are the first commits.

## D-007 · Domain = Memsy (organizational memory infrastructure)

- **Date:** 2026-07-13 · **Status:** Accepted (supersedes D-003 / D-003a)
- **Decision:** Build the Smart Ticket Router for **Memsy** — a hosted memory
  layer for AI apps/agents. Owner's explicit choice.
- **Context:** Owner provided a detailed research document, now saved as the
  project knowledge base: `docs/knowledge-base/memsy-research.md`.
- **Rationale:** The document supplies a documented support taxonomy (13
  categories), 4 priority levels with SLAs, 4 team buckets, an escalation flow,
  100 example tickets, edge cases, and failure modes. This shared ground truth
  lets the owner defend routing decisions to an expert mentor, and Memsy's own
  "Smart Router Agent" use case aligns the project with a real product scenario.
- **Rules for using the knowledge base:** treat it as the primary reference;
  clearly separate **documented facts** vs **reasonable inferences** vs
  **assumptions**; never invent product behaviour; if something is unknown, say
  it is "not publicly documented."
- **Consequences:** The earlier HRMS design package (categories/priority/teams/
  schema) must be **redesigned** around Memsy's taxonomy.

---

## D-008 · Router category set = 8 problem-type categories + a safety net

- **Date:** 2026-07-13 · **Status:** Accepted
- **Decision:** Categorize by **problem type**, not feature area. Final set:
  1. Integration & SDK · 2. Memory Extraction · 3. Retrieval & Search Quality ·
  4. Performance & Availability · 5. Security & Privacy · 6. Billing & Account ·
  7. Documentation · 8. Feature Request · plus **Other / Needs Review** (catch-all).
- **Context:** Consolidated from the doc's 13 categories (which mix feature areas
  and problem types). Only the worst overlaps were merged (retrieval+search,
  security+privacy); write-vs-read (extraction vs retrieval) kept distinct.
- **Rationale:** Fewer, cleaner, problem-type buckets improve consistency
  (M4B1) while staying recognizable to an expert mentor.
- **Deferred:** merge levers — (A) extraction+retrieval → "Memory Quality";
  (B) docs+feature request → "Docs & Product Feedback". Pull only if the model
  confuses those categories in testing.
- **Provenance (2026-07-13):** the research doc's support-taxonomy section (13
  categories, P1–P4 SLAs, team buckets, 100 sample tickets) is **AI-generated**,
  not official Memsy documentation — treat it as inference, not fact. Our 8
  categories are therefore **our own engineering design**, grounded in Memsy's
  genuinely documented feature areas (SDK/API/auth, extraction, semantic search,
  security/privacy/tenancy, billing/usage). Memsy publishes no official support
  taxonomy, so designing one is a defensible "beyond the brief" decision (M4D5).

## D-009 · Output contract = exactly 4 fields, nothing else

- **Date:** 2026-07-13 · **Status:** Accepted
- **Decision:** The returned JSON contains **only** `category`, `priority`,
  `assigned_team`, `reasoning`. No extra fields, ever. (Overrides the earlier
  Part-D proposal that included `confidence`/`needs_human_review`/etc.)
- **Rationale:** Mission requirement. Reliability signals (confidence, review
  flags) live in **internal logs/telemetry**, never in the response.

## D-010 · Priority model = Option B (impact-first), 3 levels

- **Date:** 2026-07-13 · **Status:** Accepted
- **Decision:** Three levels, defined by **business impact only** (never tone):
  - **High** = the product is *down* or *data is at risk*.
  - **Medium** = *degraded or broken, but still working*.
  - **Low** = *no real functional impact* (questions, docs, requests).
- **4→3 mapping (from the AI-generated draft):** P1→High, P2→Medium, P3→Medium, P4→Low.
- **How it's applied:** category **baseline** priority, then two content overrides —
  bump **up to High** on outage/security-exposure signals; set **to Low** for
  no-impact questions/requests. Reasoning must cite the deciding signal.
- **Rationale:** keeps "High" meaningful and easy to defend (M4S6), simple enough
  to stay consistent (M4B1), and easy to explain in one sentence (M4A). A touch of
  "content-aware" (Option C) can be layered later if time allows.

## D-011 · Category baseline priorities + override rules

- **Date:** 2026-07-13 · **Status:** Accepted
- **Baselines:** Security & Privacy = **High**; Integration & SDK / Memory
  Extraction / Retrieval & Search Quality / Performance & Availability =
  **Medium**; Billing & Account / Documentation / Feature Request / Other =
  **Low**.
- **Override UP to High:** outage / product unusable / many-or-all users affected
  / any security-or-data exposure (leak, PII, cross-tenant, exposed credentials).
- **Override DOWN to Low:** pure question / how-to / docs / feature request with
  no functional impact.
- **Reasoning must cite the deciding signal** (e.g., "cross-tenant exposure → High").

## D-012 · Assigned teams (5) + mapping + tie-breaks

- **Date:** 2026-07-13 · **Status:** Accepted
- **Teams:** Developer Support · Memory & Data Engineering · Core Infrastructure ·
  Billing & Accounts · Triage / Escalation.
- **Mapping:** Integration & SDK / Documentation / Feature Request → Developer
  Support · Memory Extraction / Retrieval & Search Quality → Memory & Data
  Engineering · Security & Privacy → Core Infrastructure · Billing & Account →
  Billing & Accounts · Other / Needs Review → Triage / Escalation ·
  **Performance & Availability → severity-based** (outage/High → Core
  Infrastructure; degraded/Medium → Memory & Data Engineering).
- **Tie-breaks (ordered):** (1) problem type beats feature area (data-at-risk →
  Security & Privacy → Core Infrastructure); (2) severity re-routes availability;
  (3) if two categories genuinely fit → higher-severity owner; (4) still unclear
  → Triage / Escalation.
- **Feature Request → Developer Support** (no separate Product team).

## D-013 · Output JSON schema + team derived in code (Option 2)

- **Date:** 2026-07-13 · **Status:** Accepted
- **Schema:** object, `additionalProperties: false`, all 4 fields required.
  - `category` — enum of 9 values (the 8 categories + "Other / Needs Review").
  - `priority` — enum `["High","Medium","Low"]`.
  - `assigned_team` — enum of the 5 teams.
  - `reasoning` — string, one sentence, `minLength 10` / `maxLength 200`, justifies
    category **and** priority by naming the deciding signal, never mentions tone.
- **Option 2 (chosen):** the LLM returns **only** `category`, `priority`,
  `reasoning`. The app **derives `assigned_team` in code** from the category
  (+ priority for Performance & Availability) using the D-012 mapping. The final
  response still contains all 4 fields.
- **Rationale:** the team is a deterministic consequence of category — no
  judgment — so computing it makes it impossible to get wrong (reliability +
  strong M4A2 talking point).
- **Reliability:** enums + strict Structured Outputs + `additionalProperties:false`
  make invalid values / extra fields impossible on the happy path; code-side
  validation is the second layer (defense in depth).

---

The full, consolidated design now lives in **`docs/design.md`**.

## D-014 · Priority is impact-first (supersedes the "baseline" framing in D-010/D-011)

- **Date:** 2026-07-13 · **Status:** Accepted
- **Decision:** Judge priority DIRECTLY from the business impact described — do not
  "start from the category's baseline and override." The High/Medium/Low
  definitions are unchanged; only the baseline step was removed.
- **Why:** the baseline step caused awkward reasoning (Feature Request → Low →
  upgrade to High for a leak) and could mis-rate a *security question* (no data at
  risk) that a "Security = High" baseline would over-rate.
- **Also added to the prompt:** messy/mixed-ticket rules — multiple issues →
  classify by the single highest-impact issue (one category) at the highest
  applicable priority; conflicting info → strongest objective signal; ignore
  logs/formatting noise unless it signals the issue; too little info → Other /
  Needs Review at Low. Reasoning tightened to one sentence (~15-30 words).
- **Note:** `taxonomy.BASELINE_PRIORITY` is now informational only.

## D-015 · Prompt finalized and implemented

- **Date:** 2026-07-13 · **Status:** Accepted
- **Decision:** Owner-approved system prompt + 5 behaviour-teaching few-shot
  examples written into `ticket_router/prompts.py`.

---

## D-016 · Priority tuning after the first live run

- **Date:** 2026-07-13 · **Status:** Accepted
- **Context:** The first live run over the 20 samples was strong (18/20 as
  expected). Two were slightly over-rated: a docs issue came out Medium, and a
  usage-limit issue came out High.
- **Decision:** Added two impact clarifications to the prompt — Documentation is
  **Low** unless the product itself is broken; a usage/billing limit is **Medium**
  at most unless the service is fully halted.
- **Why:** keeps priorities defensible (M4S6) by tying them to real functional
  impact. Demonstrates the "verify then tune" loop (good for M4D).

## D-017 · Invalid input vs. unclassifiable ticket (handled at the interface)

- **Date:** 2026-07-13 · **Status:** Accepted
- **Distinction:** *Invalid input* (empty, whitespace, punctuation/emoji only,
  too short) is **not a ticket** → reject it. A *real but ambiguous* ticket →
  "Other / Needs Review" → Triage.
- **Decision:** The JSON API (`route_ticket`) always returns the 4-field contract
  (invalid → safe fallback) for programmatic callers. The **interfaces** add the
  split: `app.py` and `cli.py` reject clearly-invalid input up front (a
  clarification message, no routing, no API call — aligns with M4S4's "clarification
  request"); and the web app flags any "Other / Needs Review" result as "needs
  human review / may be invalid."
- **Why here and not a 5th field / new category:** the output must stay exactly 4
  fields, and reliably detecting gibberish *words* in code is unsafe (would reject
  real error codes / product names). So deterministic junk is rejected at the UI,
  and word-gibberish is caught by the model → Other / Needs Review, shown with a
  warning. Shared rule: `router.has_real_content()`.

## D-018 · Long-ticket handling: reject over 8,000 tokens (no trim, no summarization)

- **Date:** 2026-07-13 · **Status:** Accepted
- **Decision:** measure ticket size in **tokens** (tiktoken; character-budget
  fallback at ~4 chars/token if the tokenizer can't load). Tickets over **8,000
  tokens** are rejected up front with a "please shorten" message and never reach
  the model — no trimming, no summarization.
- **Why 8,000:** far larger than any real ticket (~6,000 words), well inside
  gpt-4o-mini's 128k window, and it bounds cost / latency / abuse.
- **Why reject, not trim:** plain truncation can drop the real issue (often at the end).
- **Why no summarization:** it adds an LLM call and does *not* reduce cost (the
  extractor still reads the whole ticket) while adding a failure mode — a poor
  trade for a case real tickets almost never hit. Considered and rejected after a
  cost/benefit analysis.
- **Where:** `router.within_size_limit()` (shared); enforced in `route_ticket`
  and rejected up front by the web form and CLI.

## D-019 · Tiered size handling + document upload (no chunking, no summarization)

- **Date:** 2026-07-13 · **Status:** Accepted
- **Decision:** handle large input in cheap→expensive tiers:
  1. ≤ 8,000 tokens → classify directly.
  2. larger → conservative regex cleanup (strip timestamps / IDs / duplicate lines);
     if it now fits, classify. No extra AI call.
  3. still larger, ≤ 30,000 tokens → structured extraction (`TicketDigest` template),
     then classify the digest. One extra AI call.
  4. over 30,000 tokens, or a raw-character abuse guard → reject ("please shorten").
- **Document upload:** the web form accepts a file (txt/log/md/csv/pdf) alongside
  text; PDFs are parsed with `pypdf`, others read as text.
- **Why not chunking/RAG:** regex has no size limit (no need to chunk before it),
  and the model's 128k context handles a single extraction call — so chunking is
  only needed beyond the context window, which we reject instead. RAG is a Q&A tool
  and risks missing a buried signal; for classification, reading everything is safer.
- **Why not summarization by default:** it adds a call and does not reduce cost;
  structured extraction is used only in tier 3, and the template preserves the
  security/impact signals.

## D-020 · Split the catch-all: Insufficient / Irrelevant vs Other / Needs Review

- **Date:** 2026-07-13 · **Status:** Accepted (refines D-008)
- **Decision:** two catch-all categories with **different actions**:
  - **Insufficient / Irrelevant** — off-topic, only venting, gibberish, or no stated
    problem → the interface **bounces it back to the user** asking for the real issue.
  - **Other / Needs Review** — a genuine Memsy issue that fits no category →
    **routed to a human** (Triage) to review.
- **Why:** these need opposite actions (return to sender vs. give to an agent), so
  they deserve distinct category values. Both still map to the Triage team; the
  category is what drives the interface message.
- **Category count is now 10** (8 problem-type + these 2 catch-alls).

---

## Open decisions

- None. Remaining work is pushing to a public GitHub repo and rehearsing the
  mentor Q&A (M4A/M4D).

_New decisions are appended as `D-00N`. Superseded decisions are marked, not deleted._
