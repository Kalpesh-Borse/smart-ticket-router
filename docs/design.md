# Smart Ticket Router — Design Spec (Memsy)

The single, consolidated design for the router. This is the reference we build
from. Decisions and their rationale are in `docs/decisions.md` (D-007 … D-013);
the product knowledge base is `docs/knowledge-base/memsy-research.md`.

> **Scope note:** Memsy publishes no official support taxonomy. The categories,
> priorities, and teams below are **our own engineering design**, grounded in
> Memsy's genuinely documented feature areas (SDK/API/auth, extraction, semantic
> search, security/privacy/tenancy, billing/usage). Designing this taxonomy is a
> deliberate "beyond the brief" decision.

_Last updated: 2026-07-13._

---

## 1. What the router does

Input: one support ticket (free text). Output: a decision as **valid JSON with
exactly four fields** — `category`, `priority`, `assigned_team`, `reasoning` —
and nothing else, ever.

## 2. Output contract (the JSON schema)

```
{
  "type": "object",
  "additionalProperties": false,
  "required": ["category", "priority", "assigned_team", "reasoning"],
  "properties": {
    "category": { "type": "string", "enum": [
      "Integration & SDK", "Memory Extraction", "Retrieval & Search Quality",
      "Performance & Availability", "Security & Privacy", "Billing & Account",
      "Documentation", "Feature Request", "Other / Needs Review"
    ]},
    "priority": { "type": "string", "enum": ["High", "Medium", "Low"] },
    "assigned_team": { "type": "string", "enum": [
      "Developer Support", "Memory & Data Engineering", "Core Infrastructure",
      "Billing & Accounts", "Triage / Escalation"
    ]},
    "reasoning": { "type": "string", "minLength": 10, "maxLength": 200 }
  }
}
```

`enum` + `additionalProperties:false` + `required` = invalid values, extra
fields, and missing fields are all impossible. The LLM produces `category`,
`priority`, `reasoning`; the app **derives `assigned_team` in code** (see §5).

## 3. Categories (problem-type, not feature-area)

**Principle:** categorize by *what kind of problem it is / who fixes it*, not by
which feature it touched. (A cross-tenant leak found during search is
**Security & Privacy**, not Retrieval.)

| Category | Covers | Tie-break ("it's this one if…") |
|---|---|---|
| Integration & SDK | SDK, API usage, authentication/keys | can't connect, call, or authenticate |
| Memory Extraction | turning events into memories (write side) | the problem is in *creating* memories |
| Retrieval & Search Quality | finding/returning memories, relevance | the problem is in *finding* memories |
| Performance & Availability | latency, timeouts, outages, rate limits | it's about *speed or uptime*, not correctness |
| Security & Privacy | leaks, cross-tenant, PII, access, exposed creds | it's about *who can see data / data protection* |
| Billing & Account | usage limits, plans, seats, account setup | it's about *money, plan, or account* |
| Documentation | wrong/missing/outdated docs | product works; the *docs* are wrong |
| Feature Request | asks for something that doesn't exist | nothing is broken — it's a request |
| Other / Needs Review | a real Memsy issue that fits no category above | clearly about Memsy, but no category matches → human review |
| Insufficient / Irrelevant | off-topic, only venting, gibberish, no stated issue | not a usable ticket → bounce back to the user for clarification |

## 4. Priority (Option B — impact-first, 3 levels)

Priority depends on **business impact only — never tone, caps, or rude words.**

- **High** = the product is *down* or *data is at risk*.
- **Medium** = *degraded or broken, but still working*.
- **Low** = *no real functional impact* (questions, docs, requests).

**Rule — judge impact directly (impact-first, no category baseline; see D-014):**

Decide the level from the impact described in the ticket, not from the category's
typical level:
- **High** — outage, product unusable, many/all users affected, or any security/data exposure.
- **Medium** — degraded or partly broken, but still working (one user, or a workaround exists).
- **Low** — no functional impact (questions, how-to, docs, feature requests).

**Messy or mixed tickets:** classify by the single issue with the highest business
impact (one category only) at the highest applicable priority; when two categories
fit, choose the best-supported one; ignore logs/formatting noise unless it signals
the issue; if there is too little information, use Other / Needs Review at Low.

## 5. Assigned team (derived in code)

| Category | Team |
|---|---|
| Integration & SDK, Documentation, Feature Request | Developer Support |
| Memory Extraction, Retrieval & Search Quality | Memory & Data Engineering |
| Security & Privacy | Core Infrastructure |
| Billing & Account | Billing & Accounts |
| Other / Needs Review | Triage / Escalation |
| Performance & Availability | **High → Core Infrastructure; else → Memory & Data Engineering** |

**Ordered tie-breaks:** (1) problem type beats feature area; (2) severity
re-routes availability; (3) if two categories fit → higher-severity owner;
(4) still unclear → Triage / Escalation.

## 6. The `reasoning` field

One concise sentence (about 15-30 words) that **justifies category and priority
by naming the deciding signal**, and **never mentions tone**.
- ✅ "Cross-tenant data exposure means data is at risk → Security & Privacy, High."
- ❌ "The customer is angry so this is High." / rambling multi-sentence text.

## 7. Reliability strategy (defense in depth)

Processing pipeline (concept, not code):

1. **Input guard (before the LLM):** empty / whitespace / punctuation-or-emoji
   only / below minimum length → return a fallback result
   (`Other / Needs Review`, `Low`, `Triage / Escalation`, reasoning explains) —
   **no API call**.
2. **Size handling (tiered, cheap → expensive):**
   - **≤ 8,000 tokens** → classify directly.
   - **larger** → regex cleanup (strip timestamps / IDs / duplicate lines, keep the
     human text + signal lines); if it now fits, classify. No extra AI call.
   - **still larger, up to 30,000 tokens** → structured extraction (the model fills
     a `TicketDigest` template), then classify the digest. One extra AI call.
   - **over 30,000 tokens**, or a raw-character abuse guard → reject: "please
     shorten." Never trimmed.
   Token count uses tiktoken with a character-budget fallback. A document can be
   uploaded alongside the text and is parsed to text first (PDFs via pypdf).
3. **LLM call:** OpenAI **Structured Outputs (strict)** for the 3 model fields,
   `temperature = 0` + fixed `seed` for consistency.
4. **Validate** (Pydantic): enums + required. If invalid → **retry once** → if
   still invalid → **fallback**.
5. **Derive `assigned_team`** in code from the §5 mapping.
6. **Assemble** the final 4-field JSON and return.
7. **API errors** (bad key, timeout, no network) are caught → return a safe
   fallback 4-field JSON. **Never crash.**

**Prompt injection:** ticket text is treated as *data to classify, never
instructions to follow*.

**Consistency note:** `temperature=0` + `seed` make output *near*-deterministic,
not 100% guaranteed — an honest point for M4D4.

## 8. Output vs. internal (telemetry)

The response is **only** the 4 fields. Reliability signals — confidence,
whether a retry/fallback happened, latency, detected language — live in
**internal logs**, never in the JSON.

## 9. Still to design (before/at implementation)

- Prompt strategy (system prompt wording, few-shot examples).
- Interface (Streamlit web form).
- ~20 sample tickets + edge cases, grounded in Memsy's real features.
- Before/after routing-time comparison; tests.
