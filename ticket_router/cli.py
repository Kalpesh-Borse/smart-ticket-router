"""A tiny command-line interface for the router.

Usage:
    python -m ticket_router.cli "Ingestion is returning 502s and our app is down"

Prints the 4-field JSON to stdout. Handy for quick tests and for piping into
other tools (M4C3: a CLI fits a developer audience).
"""

import json
import sys

from . import config
from .router import has_real_content, route_ticket, within_size_limit


def main(argv: list[str] | None = None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    if not argv:
        print('Usage: python -m ticket_router.cli "<ticket text>"', file=sys.stderr)
        return 1
    text = " ".join(argv)

    # Reject clearly-invalid input (empty / too short / punctuation only) instead
    # of routing it — a ticket needs real content to be classified.
    if not has_real_content(text):
        print("Invalid ticket: please provide a real support message with more detail.", file=sys.stderr)
        return 2

    if not within_size_limit(text):
        print(f"Ticket too long: exceeds the {config.MAX_TICKET_TOKENS}-token limit. Please shorten it.", file=sys.stderr)
        return 2

    result = route_ticket(text)
    print(json.dumps(result.to_output_dict(), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
