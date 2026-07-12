# Smart Ticket Router (HRMS)

An AI service that reads a support ticket for an **HR Management Software**
product and returns a structured decision — **category, priority, assigned team,
and a one-line reason** — as reliable JSON.

> **Status:** early build (2-day sprint). Design is being finalized; sections
> marked _in progress_ will be filled as the code lands.

---

## Problem Statement

HR support teams receive a high volume of tickets — payroll problems, access
issues, benefits questions, bugs, and more. Reading and manually routing each one
to the right team is slow and inconsistent, and the urgent ones (like "salaries
weren't paid") can get lost in the queue.

This project builds a **Smart Ticket Router**: paste in any support message and
it returns, as JSON, which **category** it belongs to, how urgent it is
(**priority**), which **team** should handle it, and a short **reason** for the
decision — in seconds, consistently.

## Objectives

- Design prompts that **consistently** return valid, schema-correct JSON.
- **Enforce a JSON schema** on the model's output.
- **Handle unreliable AI output** gracefully (malformed JSON, missing fields, API
  failures) without crashing.
- Handle realistic **edge cases** (angry tone, very short/vague messages,
  ambiguous tickets, empty input, other languages, and more).
- Provide a **simple interface** to test it (web form).
- Package the logic as a **reusable service/function**.

## Deliverables

1. A prompt that consistently generates valid structured JSON.
2. Graceful handling of edge cases.
3. A simple interface (web form) to test the router.
4. A **before/after** comparison: manual routing time vs. AI routing time.
5. A demo over **20 sample tickets**.

## Evaluation Criteria

The mentor scores the demo across six areas (weights approximate):

| Area | Weight | Focus |
|---|---|---|
| Mission-Specific | 30% | Valid JSON every time, all fields present, edge cases |
| AI Concept & Understanding | 21% | Explaining the AI concepts in plain English |
| Integration Quality | 18% | Consistency, graceful failure, no secrets |
| Problem-Solution Fit | 14% | Solves a real problem; a non-technical user can operate it |
| Learning Demonstrated | 11% | Honest reflection; steady progress |
| Code/Built Quality | 7% | Readable code, working README, no secrets |

A mapping from each rubric item to how this project satisfies it lives in
[`docs/`](docs/) _(in progress)_.

## Proposed Architecture

_In progress._ High level: **UI (web form) → Router service → OpenAI (Structured
Outputs) → Validation & repair → JSON result.** Diagram and component breakdown
to follow.

## Tech Stack

- **Python** (chosen for OpenAI SDK support and readability; follows PEP 8).
- **OpenAI API** with **Structured Outputs** for schema-guaranteed JSON and a
  fixed `seed` + `temperature=0` for consistent output.
- **Pydantic** for schema validation.
- **Streamlit** for a simple, non-technical-friendly web form.
- **python-dotenv** — the API key lives in `.env`, never in code.

## Setup Instructions

_In progress — will include prerequisites, install steps, `.env` configuration,
and how to run the web form._

## Usage

_In progress._

## Testing

_In progress._

## Documentation

- [`docs/decisions.md`](docs/decisions.md) — decision log (why each choice was made).

---

_Last updated: 2026-07-13._
