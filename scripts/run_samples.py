"""Run all 20 sample tickets and print a before/after time comparison.

Usage (needs a valid OPENAI_API_KEY in .env):
    python scripts/run_samples.py

This is the evidence for deliverable #4 (manual vs AI routing time) and a quick
way to eyeball all 20 results for the demo (deliverable #5).
"""

import json
import sys
import time
from pathlib import Path

# make the project root importable when run as a script
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ticket_router import route_ticket  # noqa: E402
from ticket_router.samples import SAMPLE_TICKETS  # noqa: E402

MANUAL_SECONDS_PER_TICKET = 45  # rough estimate for a human triager


def main() -> None:
    total_ai = 0.0
    print(f"Routing {len(SAMPLE_TICKETS)} sample tickets...\n")
    for t in SAMPLE_TICKETS:
        started = time.perf_counter()
        result = route_ticket(t["text"])
        elapsed = time.perf_counter() - started
        total_ai += elapsed
        # Print the ACTUAL JSON the router returns, so it's visibly parseable JSON.
        print(f"[{t['id']}]  ({elapsed:.2f}s)")
        print(json.dumps(result.to_output_dict(), ensure_ascii=False, indent=2))
        print()

    n = len(SAMPLE_TICKETS)
    manual_total = n * MANUAL_SECONDS_PER_TICKET
    print("\n--- Before / After (deliverable #4) ---")
    print(f"Tickets routed:                 {n}")
    print(f"Manual estimate (@ {MANUAL_SECONDS_PER_TICKET}s each):  {manual_total}s  (~{manual_total/60:.1f} min)")
    print(f"AI total:                       {total_ai:.1f}s  (avg {total_ai/n:.2f}s/ticket)")
    if total_ai > 0:
        print(f"Speed-up:                       ~{manual_total/total_ai:.0f}x faster")


if __name__ == "__main__":
    main()
