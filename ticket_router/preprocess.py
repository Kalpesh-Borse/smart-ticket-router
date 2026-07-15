"""Preparing raw input before classification.

Two jobs:
  1. clean_text()             — conservative regex noise removal (Tier 2)
  2. extract_text_from_file() — turn an uploaded document into plain text

Design note (conservative cleanup): we only remove noise that follows a strict,
predictable shape — timestamps, UUIDs, long hex/blobs — and collapse duplicate
lines and whitespace. We NEVER decide that a line is "unimportant" and drop it,
because that risks removing the one line that mattered. If the result is still
too big, the caller escalates (it does not force a bad result through).
"""

import io
import re

# --- patterns that are safe to strip (they carry no classification signal) ---
_TIMESTAMP_ISO = re.compile(r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:?\d{2})?")
_TIMESTAMP_CLOCK = re.compile(r"\b\d{1,2}:\d{2}:\d{2}(?:\.\d+)?\b")
_UUID = re.compile(r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b")
_LONG_HEX = re.compile(r"\b[0-9a-f]{16,}\b")           # long hash/id strings
_LONG_BLOB = re.compile(r"[A-Za-z0-9+/=]{60,}")         # base64-ish blobs
_EMPTY_BRACKETS = re.compile(r"[\[\(]\s*[\]\)]")        # leftover "[]" / "()" after stripping
_MULTISPACE = re.compile(r"[ \t]{2,}")


def clean_text(text: str) -> str:
    """Conservatively shrink noisy text (logs, dumps) while keeping the meaning."""
    if not text:
        return ""

    # 1. Remove noise tokens (order matters: strip timestamps before empty brackets).
    text = _TIMESTAMP_ISO.sub("", text)
    text = _TIMESTAMP_CLOCK.sub("", text)
    text = _UUID.sub("", text)
    text = _LONG_HEX.sub("", text)
    text = _LONG_BLOB.sub("", text)
    text = _EMPTY_BRACKETS.sub("", text)

    # 2. Line-level cleanup: trim, collapse blank runs, drop consecutive duplicates.
    cleaned_lines: list[str] = []
    prev_nonblank = None
    for raw_line in text.splitlines():
        line = _MULTISPACE.sub(" ", raw_line).strip()
        if line == "":
            if cleaned_lines and cleaned_lines[-1] == "":
                continue  # collapse runs of blank lines
            cleaned_lines.append("")
            continue
        if line == prev_nonblank:
            continue  # skip a line identical to the previous non-blank line
        cleaned_lines.append(line)
        prev_nonblank = line

    return "\n".join(cleaned_lines).strip()


def extract_text_from_file(filename: str, data: bytes) -> str:
    """Turn an uploaded file's bytes into plain text.

    Supports plain-text formats directly and PDFs via pypdf. Any other type is
    read as best-effort UTF-8 text.
    """
    name = (filename or "").lower()
    if name.endswith(".pdf"):
        from pypdf import PdfReader  # imported lazily so the dep is only needed for PDFs

        reader = PdfReader(io.BytesIO(data))
        return "\n".join((page.extract_text() or "") for page in reader.pages).strip()
    # .txt / .log / .md / .csv / anything else -> decode as text
    return data.decode("utf-8", errors="replace")
