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

## Open decisions (being finalized this session)

- **Router category granularity** — output the 13 fine categories, the 4 coarse
  team/priority buckets, or both?
- **Priority logic** — pure category→priority mapping (per the doc) vs. a hybrid
  where ticket content can raise/lower the baseline; reasoning must justify.
- **Output JSON schema** — required fields + reliability metadata.
- **Prompt strategy** — system prompt, few-shot, determinism.
- **Interface** — leaning Streamlit web form.

_New decisions are appended as `D-00N`. Superseded decisions are marked, not deleted._
