"""Configuration, loaded from the environment (never hard-coded).

The API key lives in a `.env` file (see `.env.example`) which is git-ignored,
satisfying "no hardcoded secrets" (M4B5 / M4E3).
"""

import os

from dotenv import load_dotenv

load_dotenv()  # read a local .env file into environment variables, if present

# Secret — provided by the user, read from the environment only.
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Which model to call. gpt-4o-mini is cheap, fast, and supports Structured
# Outputs. Override via the MEMSY_ROUTER_MODEL env var if needed.
MODEL = os.getenv("MEMSY_ROUTER_MODEL", "gpt-4o-mini")

# Consistency settings (M4B1). temperature=0 removes most randomness; a fixed
# seed makes runs reproducible. Together they make output near-deterministic
# (not a 100% guarantee — an honest caveat).
TEMPERATURE = 0.0
SEED = 42

# Input guards (handled before the model is called).
MIN_TICKET_CHARS = 3                    # below this = treat as "no real content"
MAX_RAW_CHARS = 400000                  # absolute abuse guard on raw input (before any processing)

# Tier 1 — classify directly at or below this many tokens (also the size we try
# to shrink down to with regex cleanup).
MAX_TICKET_TOKENS = 8000
MAX_TICKET_CHARS_FALLBACK = 32000       # ~4 chars/token; used only if the tokenizer can't load

# Tier 3 ceiling — structured extraction handles inputs up to this size; above it
# we reject and ask the user to shorten.
MAX_EXTRACTION_TOKENS = 30000
MAX_EXTRACTION_CHARS_FALLBACK = 120000

# How many times to try the model before falling back.
MAX_ATTEMPTS = 2
