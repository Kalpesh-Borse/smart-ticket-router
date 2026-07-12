# Decision Log

A lightweight record of significant decisions — technical and process — with the
reasoning behind them. Inspired by Architecture Decision Records (ADRs), kept
deliberately simple. The point is that a reviewer (or future us) can see *why* a
choice was made, not just *what* was chosen.

Each entry: **date · decision · context · rationale · status.**

---

## D-001 · Build as an independent project (not inside the `api` repo)

- **Date:** 2026-07-13
- **Status:** Accepted
- **Decision:** The Smart Ticket Router is developed as a standalone project at
  `/Users/kalpesh.borse/Projects/smart-ticket-router`, separate from the
  existing `api` repository.
- **Rationale:** The `api` repo is unrelated to this internship project. Keeping
  it independent avoids coupling and keeps the work self-contained for evaluation.

## D-002 · `api` repository is out of scope

- **Date:** 2026-07-13
- **Status:** Accepted
- **Decision:** The `api` repository will not be used or referenced unless
  explicitly requested.

## D-003 · Domain = HR Management Software (HRMS)

- **Date:** 2026-07-13
- **Status:** Accepted
- **Decision:** The router classifies support tickets for an **HR Management
  Software** product (payroll, benefits & leave, access, onboarding, etc.).
- **Context:** We compared Payroll & HR, HRMS, and an AI-infrastructure product
  (Memsy). Memsy was rejected as the domain — see D-003a.
- **Rationale:** HRMS is realistic, has clean and mostly non-overlapping
  categories, and its priority logic is intuitive to everyone (unpaid staff =
  High). The project owner can write authentic tickets from lived experience and
  fully own/defend the domain — keeping all learning energy on the AI work.

## D-003a · Memsy rejected as the domain (kept as future-work inspiration)

- **Date:** 2026-07-13
- **Status:** Accepted
- **Decision:** Memsy (a memory-infrastructure product) is **not** the domain.
- **Rationale:** The mentor is a Memsy expert while the project owner is a
  beginner in it. Demoing an evaluator's specialty as a beginner maximizes
  exposure with no rubric benefit — the mission grades AI engineering, not domain
  expertise. Memsy stays as a future-work talking point ("the router could use
  Memsy to remember past routing decisions").

## D-004 · Model provider = OpenAI

- **Date:** 2026-07-13
- **Status:** Accepted
- **Decision:** Build on the OpenAI API (key provided for the internship).
- **Rationale:** OpenAI offers Structured Outputs (schema-guaranteed JSON) and a
  `seed` parameter, both of which directly serve the reliability and consistency
  rubric items (M4S1, M4S2, M4B1).

## D-005 · Timeline = 2 working days → compressed plan, honest commits

- **Date:** 2026-07-13
- **Status:** Accepted
- **Decision:** Only 2 days are available (2026-07-13 and 2026-07-14). We shift
  from long design rounds to **converge-and-build**. We will commit in small,
  honest steps across both days. We will **not** backdate/fake commits to
  simulate a 2-week history.
- **Rationale:** The rubric's 2-week commit-spread item (M4D3) cannot be honestly
  met in 2 days; it is a tiny fraction of the grade. Faking timestamps is easily
  caught by an expert mentor and risks trust worth far more than the point. We
  invest instead in the ~80% of the grade that is reliability + explanation.

## D-006 · Git initialized on `main`

- **Date:** 2026-07-13
- **Status:** Accepted
- **Decision:** Repository initialized; design docs are the first commit.
- **Rationale:** Start the real (honest) commit history immediately.

---

## Open decisions (being finalized this session)

- **Ticket categories** — the clean, mostly non-overlapping set (Topic 2).
- **Priority rules** — defensible High/Medium/Low logic (Topic 3).
- **Assigned teams** — realistic teams + category→team mapping (Topic 4).
- **Output JSON schema** — required + metadata fields (Topic 5).
- **Prompt strategy** — system prompt, few-shot, determinism (Topic 6).
- **Interface** — web form vs CLI (leaning Streamlit web form).

_New decisions are appended as `D-00N`. Superseded decisions are marked as such._
