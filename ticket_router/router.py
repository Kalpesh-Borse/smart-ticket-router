"""The core service: turn a raw ticket into a validated, 4-field decision.

The reliability pipeline (docs/design.md section 7), in order:
  1. input guard   -> empty / gibberish never reaches the model
  2. size check     -> tickets over the token limit are rejected (not trimmed)
  3. LLM call       -> Structured Outputs (strict schema), temperature 0 + seed
  4. validate+retry -> one retry on any failure
  5. derive team    -> deterministic, from the category
  6. assemble       -> the 4-field RoutedTicket
Any API error is caught and turned into a safe fallback — the router never crashes.
"""

import logging
import time

from . import config
from .prompts import build_messages
from .schema import ModelDecision, RoutedTicket
from .taxonomy import Category, Priority, Team, derive_team

logger = logging.getLogger("ticket_router")

# The OpenAI client is created lazily so importing this module never requires a key.
_client = None

# The tokenizer is loaded lazily and cached. If it can't load (e.g. offline), we
# fall back to a character-based size estimate — see within_size_limit().
_encoding = None
_encoding_tried = False


def _get_client():
    global _client
    if _client is None:
        from openai import OpenAI  # imported here to keep import-time light

        _client = OpenAI(api_key=config.OPENAI_API_KEY)
    return _client


def route_ticket(text: str) -> RoutedTicket:
    """Classify one support ticket. Always returns a valid RoutedTicket."""
    # 1. Input guard — handle "no real content" before spending a model call.
    if not has_real_content(text):
        logger.info("input_guard: ticket has no readable content -> fallback")
        return _fallback("The ticket has no readable content, so it needs human review at Low priority.")

    # 2. Size check — reject (do not trim) tickets over the token limit.
    ticket = text.strip()
    if not within_size_limit(ticket):
        logger.info("input_guard: ticket exceeds the size limit -> fallback")
        return _fallback(
            f"The ticket is too long (over {config.MAX_TICKET_TOKENS} tokens); please shorten it and resubmit."
        )

    # 3-4. Classify with one retry.
    decision = _classify_with_retry(ticket)
    if decision is None:
        return _fallback("The classifier could not process this ticket, so it needs human review.")

    # 5. Derive the team in code (never trust the model for a deterministic value).
    team = derive_team(decision.category, decision.priority)

    # 6. Assemble the final 4-field result.
    return RoutedTicket(
        category=decision.category,
        priority=decision.priority,
        assigned_team=team,
        reasoning=_clean_reasoning(decision.reasoning),
    )


def has_real_content(text: str) -> bool:
    """True only if the ticket has enough letters/digits to be worth classifying.

    Public so the interfaces (web form, CLI) can reject clearly-invalid input
    up front — using the exact same rule the router uses internally.
    """
    if not text or not text.strip():
        return False
    stripped = text.strip()
    if len(stripped) < config.MIN_TICKET_CHARS:
        return False
    # reject punctuation / emoji / whitespace-only input
    return any(ch.isalnum() for ch in stripped)


def _count_tokens(text: str) -> int | None:
    """Count tokens with tiktoken, or return None if the tokenizer is unavailable."""
    global _encoding, _encoding_tried
    if not _encoding_tried:
        _encoding_tried = True
        try:
            import tiktoken

            try:
                _encoding = tiktoken.encoding_for_model(config.MODEL)
            except Exception:  # noqa: BLE001 - unknown model name -> use a default
                _encoding = tiktoken.get_encoding("o200k_base")
        except Exception:  # noqa: BLE001 - tiktoken missing or can't download vocab
            _encoding = None
    if _encoding is None:
        return None
    try:
        return len(_encoding.encode(text))
    except Exception:  # noqa: BLE001
        return None


def within_size_limit(text: str) -> bool:
    """True if the ticket is within the size limit.

    Measures **tokens** (what the model actually consumes) via tiktoken, because
    tokens are the model's real constraint (cost + context window). If the
    tokenizer can't load, it falls back to a **character budget** (~4 chars per
    token). Public so the web form and CLI can reject oversized input up front.
    """
    text = (text or "").strip()
    tokens = _count_tokens(text)
    if tokens is not None:
        return tokens <= config.MAX_TICKET_TOKENS
    return len(text) <= config.MAX_TICKET_CHARS_FALLBACK


def _classify_with_retry(ticket: str) -> ModelDecision | None:
    """Call the model, retrying once on any error. Returns None if all attempts fail."""
    for attempt in range(1, config.MAX_ATTEMPTS + 1):
        started = time.perf_counter()
        try:
            decision = _classify_with_llm(ticket)
            elapsed = time.perf_counter() - started
            logger.info("classified in %.2fs on attempt %d", elapsed, attempt)
            return decision
        except Exception as exc:  # noqa: BLE001 - we intentionally catch everything
            logger.warning("classify attempt %d failed: %s", attempt, exc)
    return None


def _classify_with_llm(ticket: str) -> ModelDecision:
    """One model call using Structured Outputs; returns a validated ModelDecision."""
    client = _get_client()
    completion = client.chat.completions.parse(
        model=config.MODEL,
        messages=build_messages(ticket),
        response_format=ModelDecision,  # forces the strict schema + enums
        temperature=config.TEMPERATURE,
        seed=config.SEED,
    )
    message = completion.choices[0].message
    if message.refusal:
        raise ValueError(f"model refused: {message.refusal}")
    if message.parsed is None:
        raise ValueError("model returned no parsed output")
    return message.parsed


def _clean_reasoning(text: str, max_len: int = 200) -> str:
    """Collapse whitespace and enforce the one-sentence length limit in code."""
    cleaned = " ".join((text or "").split())
    if len(cleaned) > max_len:
        cleaned = cleaned[: max_len - 1].rstrip() + "…"  # add an ellipsis
    if len(cleaned) < 10:
        cleaned = "Routed based on the ticket content; details were unclear."
    return cleaned


def _fallback(reason: str) -> RoutedTicket:
    """A safe, valid result for empty input or a model/API failure."""
    return RoutedTicket(
        category=Category.OTHER,
        priority=Priority.LOW,
        assigned_team=Team.TRIAGE,
        reasoning=reason,
    )
