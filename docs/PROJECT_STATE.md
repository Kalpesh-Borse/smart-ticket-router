# Project State & Resume Guide — Smart Ticket Router (Memsy)

> **Purpose:** the single source of truth for this project. If we start a fresh
> session (usage-limit reset, new conversation, different machine), read this
> file first and we continue exactly where we left off — nothing lost.
>
> **How to resume next session:** open a new chat in this project and say:
> _"Read `docs/PROJECT_STATE.md`, `docs/decisions.md`, and
> `docs/knowledge-base/memsy-research.md`, then continue as my Staff AI Engineer
> mentor from where we left off."_
>
> _Last updated: 2026-07-13._
>
> **🔄 DOMAIN CHANGED (2026-07-13):** the domain is now **Memsy** (see D-007 in
> `docs/decisions.md`) and the knowledge base is
> `docs/knowledge-base/memsy-research.md`. Parts B–D below still describe the
> earlier **HRMS** framing — kept for history. The verbatim assignment brief in
> Part B is domain-independent and still valid. **The finalized Memsy router
> design now lives in `docs/design.md`** (categories, priority, teams, schema,
> reliability), backed by decisions D-007…D-013 in `docs/decisions.md`.

---

## Table of Contents

- [Part A — How we work together](#part-a--how-we-work-together)
- [Part B — The complete assignment brief (verbatim)](#part-b--the-complete-assignment-brief-verbatim)
- [Part C — Discussion journey & locked decisions](#part-c--discussion-journey--locked-decisions)
- [Part D — Proposed design package (pending approval)](#part-d--proposed-design-package-pending-approval)
- [Part E — Preliminary rubric → implementation map](#part-e--preliminary-rubric--implementation-map)
- [Part F — Edge-case master list](#part-f--edge-case-master-list)
- [Part G — Current status](#part-g--current-status)
- [Part H — Open questions](#part-h--open-questions)
- [Part I — Next steps](#part-i--next-steps)

---

## Part A — How we work together

Agreed working style (set by the project owner, Kalpesh):

- Claude acts as a **Staff AI Engineer, Prompt Engineer, Software Architect, and
  Technical Mentor.**
- **Challenge weak ideas.** Explain trade-offs. Ask clarifying questions. Never
  silently make important decisions. Do not just agree.
- Think about **scalability, maintainability, testing, reliability, business
  value.** Prioritize **reliability over cleverness.**
- **Language: simple to medium English** — no tricky or hard words.
- **Design first, build second.** Do **NOT** write code until the owner says the
  exact phrase: **"Architecture finalized. Start implementation."**
- **Honest commits only:** small, real commits across the available days. No
  backdating to fake a longer history.
- At the end of each discussion round, summarize: decisions finalized, open
  questions, risks, recommendations, next topic.

**Owner context that affects decisions:**
- Kalpesh is transitioning from a **Java background to GenAI**; learning in
  parallel. New to some AI concepts — keep explanations clear.
- The **mentor is a deep expert in Memsy** (a memory-infrastructure product) and
  knows Kalpesh is a learner.
- **Only 2 working days** are available: 2026-07-13 and 2026-07-14.

---

## Part B — The complete assignment brief (verbatim)

> This section reproduces the official mission as given, so no context is lost.

### Odyssey Task 4 — Mission Description

Support teams are drowning in tickets. Build a **Smart Ticket Router** that reads
any support message and outputs: **category, priority (High/Medium/Low),
assigned team, and a one-line reasoning**, all structured as **JSON**.

### Instructions — what everyone learns

- Prompt design for structured outputs
- JSON schema enforcement in LLM responses
- Handling AI unreliability (what if it returns malformed JSON?)
- Building a reusable function/service

### Deliverables (what you must hand in)

1. Design prompts that consistently return valid structured JSON.
2. Handle 3 edge cases: **angry tone, very short message, ambiguous ticket**.
3. Build a simple interface (web form, CLI, or ERP screen) to test it.
4. Show **before/after**: manual routing time vs. AI routing time.
5. Demo **20 sample tickets** to mentor.

### How you'll be evaluated (full rubric)

**M4A — AI Concept and Understanding — 21%**
- **M4A1** Explains the core AI concept in plain English — no code, no slides.
  _Ask: "Explain RAG / prompt engineering / JSON schema to me like I'm a Product Manager."_
- **M4A2** Knows why their technical approach was chosen.
  _Ask: "Why ChromaDB and not a simple keyword search?" / "Why few-shot vs zero-shot?"_
- **M4A3** Understands what the model is doing between input and output.
  _Ask: "Walk me through what happens after I submit the query until the answer appears."_
- **M4A4** Can identify where the AI is most likely to fail or be unreliable.
  _Ask: "Where is your system most likely to give a wrong answer?"_
- **M4A5** Connects the AI technique to a real business outcome.
  _Ask: "Who would use this and what specific problem does it solve for them?"_

**M4B — Integration Quality — 18%**
- **M4B1** AI output is consistent — same input produces equivalent output.
  _Run identical input twice, 5 minutes apart. Compare outputs._
- **M4B2** Edge cases handled gracefully — empty input, very long input, wrong language.
  _Test each: blank input → does it error or respond meaningfully?_
- **M4B3** API failure handled without crashing the system.
  _Use an invalid API key or disconnect. Does it crash or show a useful error?_
- **M4B4** Output is in a usable, readable format for the end user.
  _Is the output human-readable? Structured where structure is needed?_
- **M4B5** No hardcoded secrets — API keys in `.env` or secrets manager.
  _Ask them to show the repo root and config files._

**M4C — Problem Solution Fit — 14%**
- **M4C1** The output actually solves the stated business problem.
  _Run the real use case: route a real ticket._
- **M4C2** A non-technical user could operate it without explanation.
  _Ask a colleague unfamiliar with the project to use it unassisted._
- **M4C3** Interface / output format is appropriate for the context.
  _CLI for DevOps, dashboard for analytics, chat for doc Q&A — does the format fit?_
- **M4C4** Scope is complete — not a demo that promises more than it delivers.
  _Does it work end-to-end? Are there obvious missing pieces?_

**M4D — Learning Demonstrated — 11%**
- **M4D1** Can articulate what was hardest and why.
  _Ask: "What took you the longest? What broke that surprised you?"_
- **M4D2** Has a clear "what I'd do differently" answer.
  _Ask: "If you started today, what would you change?"_
- **M4D3** Commit history shows consistent progress over the 2-week sprint.
  _Check GitHub: 2-week spread vs. a single dump the night before._
- **M4D4** Knows what they don't know yet — honest self-awareness.
  _Ask: "What aspect are you least confident about?"_
- **M4D5** Researched beyond the brief — solved a problem independently.
  _Ask: "What did you figure out that wasn't in the instructions?"_

**M4E — Code/Built Quality — 7%**
- **M4E1** Code is readable — naming, structure, comments make intent clear.
- **M4E2** README or documentation allows another developer to run it.
- **M4E3** No obvious security issues — validated inputs, no secrets in code.
- **M4E4** Follows conventions for their own stack (Python → PEP 8).

**M4S — Mission-Specific ("The Translator") — 30%**
- **M4S1** JSON is valid on **10 consecutive** test inputs — no parse errors (binary per input).
- **M4S2** All required fields present in every response: **category, priority,
  assigned team, reasoning** — missing any deducts points.
- **M4S3** Edge case: angry / emotional tone handled correctly.
  _Input: "This is RIDICULOUS, nothing works and I've been waiting 3 days!!!"_
- **M4S4** Edge case: very short / vague message handled gracefully.
  _Input: "broken" — graceful fallback or clarification, not a crash._
- **M4S5** Edge case: ambiguous ticket — the **reasoning field explains the choice**.
  _Input that fits 2 categories — does reasoning justify which was chosen?_
- **M4S6** Priority assignment is defensible — test with **5 known-severity tickets**.
- **M4S7** Before/after time comparison is demonstrated with evidence.

### Submission requirement

Create a **public GitHub repository**. The README must include **setup
instructions and a working demo** so the mentor can evaluate it.

### Phase-1 design topics the owner asked us to work through

1. Domain selection · 2. Ticket categories · 3. Priority logic · 4. Assigned
teams · 5. JSON schema · 6. Prompt design (system/developer/user prompts,
few-shot, role prompting, output constraints, hallucination reduction,
temperature, determinism, token efficiency) · 7. Edge cases (comprehensive) ·
8. Failure handling (retry / repair / validate / fallback / reject / human
review) · 9. Consistency · 10. Evaluation mapping (rubric → implementation) ·
11. Architecture · 12. Predicted mentor questions + answers.

---

## Part C — Discussion journey & locked decisions

**How we reached the domain (so the reasoning is preserved):**
1. Agreed the project is standalone; the unrelated `api` repo is out of scope.
2. Explored domain families; ruled out e-commerce (excluded by brief).
   Recommended the SaaS/B2B family for clean categories and business value.
3. Narrowed to specific products (payroll, website builder, cloud storage,
   identity, accounting, e-signature, video, scheduling, LMS). Payroll & HR
   scored best on defensible priority + clarity + relatability.
4. Considered **Memsy** (owner's day-job product) for demo engagement. Found it
   is **developer infrastructure**, which improves priority-defensibility but is
   niche/technical. **Rejected as the domain** because the mentor is a Memsy
   expert and the owner is a beginner — demoing an expert's specialty as a
   beginner maximizes exposure with no rubric benefit. Kept only as a
   future-work talking point.
5. Landed on **HRMS** — a domain the owner can fully own from lived experience,
   with intuitive priority and clean categories.

**Locked decisions (full rationale in `docs/decisions.md`):**

| ID | Decision |
|----|----------|
| D-001 | Standalone project at `/Users/kalpesh.borse/Projects/smart-ticket-router`. |
| D-002 | `api` repo out of scope. |
| D-003 | **Domain = HR Management Software (HRMS).** |
| D-003a | Memsy rejected as domain; kept as future-work inspiration only. |
| D-004 | **Model provider = OpenAI** (Structured Outputs + `seed` aid reliability). |
| D-005 | **Timeline = 2 days**; converge-and-build; honest commits, no backdating. |
| D-006 | **Git initialized** on `main`; design docs committed. |

**Rubric strategy insight (drives where effort goes):**
- **M4S (30%) + M4B (18%) ≈ 48%** → reliable JSON + graceful failure. **Top priority.**
- **M4A (21%) + M4D (11%) ≈ 32%** → the owner *understanding and explaining* the
  work; steady honest commits. Docs and talking points matter here.
- **M4C 14%** → real problem solved; simple interface a non-technical person can use.
- **M4E 7%** → readable code, working README, no secrets. Keep code simple.
- **Note on M4D3:** true 2-week commit spread is impossible in 2 days; we take
  that small hit honestly rather than fake timestamps.

---

## Part D — Proposed design package (pending approval)

_Status: proposed by mentor; **not yet approved** by the owner. Confirm or tweak._

**Categories** (clean backbone + safety net):
Payroll · Benefits & Leave · Account & Access · Technical / Bug · Data &
Reporting · Onboarding & Offboarding · Billing & Subscription · Security &
Compliance · **Other / Needs Review** (catch-all for vague / ambiguous / edge).

**Priority rules** (the `reasoning` field must cite the driver):
- **High** — blocks pay or core work, security/data risk, hard deadline, or many
  users affected. _e.g. "Salaries weren't credited today."_
- **Medium** — important but has a workaround or affects one person. _e.g. "My
  leave balance looks wrong."_
- **Low** — how-to, cosmetic, no urgency. _e.g. "How do I download my payslip?"_

**Teams + category → team mapping:**
| Team | Handles |
|------|---------|
| Payroll Support | Payroll |
| Benefits Support | Benefits & Leave |
| Technical Support | Account & Access, Technical / Bug, Data & Reporting |
| Account Management | Billing & Subscription |
| Security & Compliance | Security & Compliance |
| Customer Success | Onboarding & Offboarding, How-to |
| Escalation / Human Review | Other / ambiguous / low-confidence |

**Output JSON schema** (4 required fields + reliability metadata):
```json
{
  "category": "Payroll",
  "priority": "High",
  "assigned_team": "Payroll Support",
  "reasoning": "Salaries not credited affects pay for many users — time-critical.",
  "confidence": 0.94,
  "needs_human_review": false,
  "detected_language": "en",
  "missing_information": false
}
```
- **Required (rubric):** `category`, `priority`, `assigned_team`, `reasoning`.
- **Metadata (reliability/quality):** `confidence`, `needs_human_review`,
  `detected_language`, `missing_information`. Optional later: `ticket_id`,
  `suggested_action`.

**Prompt strategy:**
- **System prompt** = role + category/priority/team definitions + strict output
  contract.
- **Few-shot** = 3–5 examples (one normal + angry + very-short + ambiguous).
- **Structured Outputs** (`response_format` json schema) to guarantee the shape.
- **`temperature=0` + fixed `seed`** for consistency (M4B1 / M4S1).
- When unsure → low `confidence` + `needs_human_review=true` instead of guessing
  (handles M4S4 / M4S5).

**Failure-handling strategy (layered):**
1. **Input guard** — empty / whitespace / too-short / only punctuation → return a
   clarification response, **do not call the API** (saves cost, handles M4S4).
2. **Structured Outputs** — valid JSON by default.
3. **Pydantic validation** — if it somehow fails, one **retry**, then attempt a
   **JSON repair**, then **fallback** to `Other / Needs Review`.
4. **API errors** (bad key, timeout, rate limit, no network) → caught; return a
   safe fallback JSON with `needs_human_review=true`. **Never crash** (M4B3).

**Stack / interface:**
- **Python** (PEP 8) · **OpenAI SDK** · **Pydantic v2** · **Streamlit** web form
  (simple for non-technical users — M4C2) · **python-dotenv** (`.env`, key never
  in code — M4B5/M4E3) · **pytest** for a few reliability tests.

---

## Part E — Preliminary rubric → implementation map

_(Topic 10. Draft — refined as we build. Every rubric item should trace to something.)_

| Rubric item | How we satisfy it |
|---|---|
| M4S1 valid JSON x10 | Structured Outputs + Pydantic validation + fallback |
| M4S2 all fields present | Schema marks the 4 fields required; validated every call |
| M4S3 angry tone | Few-shot angry example; classify by content, not tone |
| M4S4 short/vague | Input guard → clarification / low confidence, no crash |
| M4S5 ambiguous | `reasoning` explains the pick; `needs_human_review` if close |
| M4S6 defensible priority | Written High/Med/Low rules; reasoning cites the driver |
| M4S7 before/after time | Manual estimate vs. measured AI latency, shown in UI/README |
| M4B1 consistency | `temperature=0` + fixed `seed` |
| M4B2 edge cases | Input guard + language detection + long-input handling |
| M4B3 API failure | try/except → safe fallback JSON, never crash |
| M4B4 readable output | Structured JSON + human-friendly UI rendering |
| M4B5 no secrets | `.env` + `.gitignore` (already committed) |
| M4A1–A5 understanding | Plain-English docs + prepared talking points |
| M4C1–C4 fit | Real HRMS tickets; simple Streamlit form; complete end-to-end |
| M4D1–D5 learning | This doc + honest commits + a "reflections" note |
| M4E1–E4 code quality | Small readable modules, PEP 8, working README |

---

## Part F — Edge-case master list

Grouped for testing (brief requires angry / short / ambiguous; we go further):

1. **Empty / meaningless:** empty, only spaces, only punctuation, only emojis,
   random keyboard mash, one-word ("broken").
2. **Language:** another language, mixed language.
3. **Length:** extremely long ticket, pasted email thread.
4. **Tone / behavior:** angry, offensive, sarcasm, legal threats, "URGENT!!!"
   without real urgency, very polite but critical.
5. **Content quality:** typos, abbreviations, slang, repeated words,
   contradictory statements, missing details, AI-generated text.
6. **Multiple / ambiguous:** multiple issues in one ticket, ambiguous (fits two
   categories), duplicate, spam.
7. **Sensitive / data:** security-sensitive, PII (phone numbers, IDs), URLs,
   "attachment mentioned but missing."

Handling principle: never crash; if unclear, return valid JSON with low
`confidence` + `needs_human_review=true` and a helpful `reasoning`.

---

## Part G — Current status

Design fully locked (D-007…D-013, consolidated in `docs/design.md`).
Implementation is **built and committed**; only a live model run with the user's
key remains.

- [x] Full design: domain (Memsy), categories, priority, teams, schema, reliability.
- [x] Core service — `ticket_router/` (taxonomy, schema, prompts, config, router).
- [x] Interfaces — Streamlit `app.py`, `ticket_router/cli.py`, `scripts/run_samples.py`.
- [x] 20 sample tickets (`ticket_router/samples.py`) incl. angry/short/ambiguous/injection.
- [x] Tests — `tests/test_router.py` (13 passing, no key needed).
- [x] README with setup + usage + demo; `.env.example`.
- [ ] **Live verification** — run with a real `OPENAI_API_KEY` (guard + fallback
      paths already verified without a key).
- [ ] Prepare plain-English answers to predicted mentor questions.
- [ ] Push to a public GitHub repo (submission requirement).

## How to run (quick)

```
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env      # add OPENAI_API_KEY
streamlit run app.py      # or: python -m ticket_router.cli "..."   |   pytest
```

---

## Part H — Open questions

- None blocking. Next: live-test with the key, then push to public GitHub.

---

## Part I — Next steps

1. Add `OPENAI_API_KEY` to `.env` and run `python scripts/run_samples.py` to
   confirm live output + capture before/after timing evidence (M4S7).
2. Do the "run twice" consistency check (M4B1) and the "bad key" check (M4B3).
3. Prepare plain-English answers to predicted mentor questions (Topic 12).
4. Create a **public GitHub repo** and push; confirm README works cold (M4E2).
