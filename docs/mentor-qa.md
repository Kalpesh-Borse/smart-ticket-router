# Mentor Q&A — plain-English answers

Practice these out loud in your own words. They cover the "explain it" parts of
the rubric (M4A = 21%, M4D = 11%). Keep answers short and honest.

---

## AI Concept & Understanding (M4A)

**Q (M4A1): "Explain prompt engineering / JSON schema like I'm a product manager."**
> An LLM is like a smart new hire who does exactly what you ask — but only if you
> ask clearly. Prompt engineering is writing those instructions well: which
> categories exist, how to judge urgency, and to ignore rude tone. A JSON schema
> is a strict form: instead of letting the AI write a paragraph, we force it to
> fill in exactly these boxes — category, priority, reasoning — using only allowed
> values. So the answer is always machine-readable and never messy.

**Q (M4A2): "Why this approach — few-shot vs zero-shot? Why compute the team in code?"**
> - Few-shot: I show the model a few *tricky* examples (angry, vague, injection)
>   because examples teach behaviour better than rules alone. I didn't add one per
>   category — that wastes space and biases it; the rules cover the normal cases.
> - Structured Outputs: I force a strict schema so the output is always valid JSON
>   with only allowed values — I don't just *ask* for JSON, because models sometimes
>   add extra text.
> - Team in code: the team is a fixed rule per category, not a judgment, so I
>   compute it in code — that makes it impossible for the model to get wrong.
> - Impact-first priority: I judge urgency by business impact, not tone, so an
>   angry "slow search" stays Medium and a calm "data leak" is High.

**Q (M4A3): "Walk me through what happens from submit to answer."**
> You paste a ticket and hit Route. First my code checks if it's empty or junk — if
> so it returns "Needs Review" without even calling the AI. It also rejects tickets
> over 8,000 tokens (too long — please shorten). Otherwise it sends the ticket plus
> my instructions and examples to the model,
> which returns category, priority, and a reason as strict JSON. My code validates
> it, looks up the team from the category, and shows all four fields. If the AI or
> network fails, it returns a safe fallback instead of crashing.

**Q (M4A4): "Where is your system most likely to give a wrong answer?"**
> Two places. First, ambiguous tickets that could fit two categories — the model
> might pick the less-ideal one; that's why the reasoning field exists, so a human
> can see and correct it. Second, borderline priority (is it "degraded" = Medium or
> "down" = High?) when the ticket is vague. I handle uncertainty by routing unclear
> tickets to "Needs Review" instead of guessing.

**Q (M4A5): "Who uses this and what problem does it solve?"**
> A support team at a company like Memsy. Today a human reads every ticket and
> decides who handles it and how urgent it is — slow and inconsistent. This routes
> each ticket in about a second with a clear reason, so urgent ones (like a data
> leak) reach the right team fast instead of sitting in a queue.

---

## Integration & reliability (M4B)

**Q: "Same input twice — will it match?"**
> I set temperature 0 and a fixed seed, so it's near-identical each time. It's not
> a 100% guarantee — LLMs have a little randomness — but it's very stable.

**Q: "What if the API key is wrong or the network drops?"**
> My code catches the error and returns a safe "Needs Review" result instead of
> crashing. You can test it by putting a wrong key in `.env`.

**Q (M4S6): "Why is THIS ticket that priority?"**
> Because I judge business impact, not tone. For example: this one says data is
> exposed to another customer — that's a breach, so High. This one is just a how-to
> question with no impact, so Low. The reasoning field states the exact signal used.

---

## Learning demonstrated (M4D)

**Q (M4D1): "What was hardest?"**
> The design was harder than the code — especially turning Memsy's 13 feature areas
> into clean, non-overlapping categories, and deciding to compute the team in code
> instead of trusting the model. I'm also new to GenAI, so learning OpenAI's
> Structured Outputs took time.

**Q (M4D2): "What would you do differently?"**
> With more time I'd build a labelled test set (tickets with expected answers) and
> measure accuracy properly, instead of eyeballing 20 tickets. I'd also log the
> model's confidence to auto-flag uncertain tickets for review.

**Q (M4D4): "What are you least confident about?"**
> Prompt tuning — knowing exactly how wording changes shift the model's decisions.
> I leaned on clear rules and examples, but I know there's more depth to learn.

**Q (M4D5): "What did you figure out beyond the brief?"**
> Three things: I added prompt-injection defence (tickets that try to hijack the
> AI), I designed my own support taxonomy because Memsy doesn't publish one, and I
> compute the team deterministically in code for reliability. A future idea: the
> router could use Memsy itself to remember how past tickets were routed.

---

## Honest one-liners to keep ready

- "Structured Outputs guarantees the *format*; my prompt handles the *decisions*."
- "The biggest gap is real accuracy measurement — I verified behaviour, not metrics."
- "temperature 0 + seed makes it consistent, not perfectly identical — that's honest."
