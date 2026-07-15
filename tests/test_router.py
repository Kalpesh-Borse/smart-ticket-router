"""Tests for the router that run WITHOUT a real API key.

The live model call is replaced (monkeypatched) with a fake, so we can test the
whole pipeline — input guard, team derivation, retry, fallback, and the output
contract — deterministically and for free.
"""

import pytest

from ticket_router import cli, has_real_content, route_ticket, within_size_limit
from ticket_router import router as router_module
from ticket_router.preprocess import clean_text
from ticket_router.schema import ModelDecision
from ticket_router.taxonomy import Category, Priority, Team, derive_team


# --- shared input-validity check (used by the web form and CLI) ---

@pytest.mark.parametrize("bad", ["", "   ", "\n\t", "!!!", "🙂🙂", "..", "a"])
def test_has_real_content_rejects_junk(bad):
    assert has_real_content(bad) is False


@pytest.mark.parametrize("good", ["SDK import fails", "broken today", "ihefoiwhcwc test"])
def test_has_real_content_accepts_real_text(good):
    assert has_real_content(good) is True


# --- CLI rejects invalid input up front (no routing) ---

def test_cli_rejects_invalid_input():
    assert cli.main(["!!!"]) == 2      # invalid -> exit code 2, not routed


def test_cli_usage_when_no_args():
    assert cli.main([]) == 1


# --- size limit: reject over-long tickets (do not trim) ---

def test_within_size_limit_accepts_normal_and_rejects_huge():
    assert within_size_limit("a normal short support ticket about the SDK") is True
    huge = "word " * 30000  # far over the 6000-token limit
    assert within_size_limit(huge) is False


def test_route_ticket_rejects_over_length_without_calling_model(monkeypatch):
    def must_not_call(_text):
        raise AssertionError("no model call is allowed for over-length input")

    # guard BOTH model calls so an over-length test can never hit the real API
    monkeypatch.setattr(router_module, "_classify_with_llm", must_not_call)
    monkeypatch.setattr(router_module, "_extract_with_llm", must_not_call)
    result = route_ticket("word " * 40000)  # ~40k tokens, clearly over the 30k ceiling
    assert result.category == Category.INSUFFICIENT  # too long -> bounce back to user
    assert result.assigned_team == Team.TRIAGE
    assert len(result.reasoning) >= 10


def test_clean_text_removes_noise_keeps_signal():
    raw = (
        "Our app crashed. Here are the logs:\n"
        "[2024-11-15T04:21:00Z] INFO starting up worker\n"
        "[2024-11-15T04:21:01Z] DEBUG retrying connection\n"
        "[2024-11-15T04:21:01Z] DEBUG retrying connection\n"
        "[2024-11-15T04:21:02Z] ERROR httpx.PoolTimeout: pool timeout on client.search()\n"
    )
    cleaned = clean_text(raw)
    assert "Our app crashed" in cleaned                     # human lead kept
    assert "httpx.PoolTimeout" in cleaned                    # signal kept
    assert "2024-11-15T04:21:00" not in cleaned              # timestamp removed
    assert cleaned.count("DEBUG retrying connection") == 1   # consecutive duplicate collapsed
    assert len(cleaned) < len(raw)                           # overall shrink


# --- team derivation (pure logic) ---

def test_derive_team_basic():
    assert derive_team(Category.SECURITY_PRIVACY, Priority.HIGH) == Team.CORE_INFRASTRUCTURE
    assert derive_team(Category.BILLING_ACCOUNT, Priority.LOW) == Team.BILLING_ACCOUNTS
    assert derive_team(Category.INTEGRATION_SDK, Priority.LOW) == Team.DEVELOPER_SUPPORT
    assert derive_team(Category.OTHER, Priority.LOW) == Team.TRIAGE


def test_derive_team_performance_depends_on_severity():
    assert derive_team(Category.PERFORMANCE_AVAILABILITY, Priority.HIGH) == Team.CORE_INFRASTRUCTURE
    assert derive_team(Category.PERFORMANCE_AVAILABILITY, Priority.MEDIUM) == Team.MEMORY_DATA_ENGINEERING
    assert derive_team(Category.PERFORMANCE_AVAILABILITY, Priority.LOW) == Team.MEMORY_DATA_ENGINEERING


def test_catch_all_categories_go_to_triage():
    assert derive_team(Category.OTHER, Priority.LOW) == Team.TRIAGE
    assert derive_team(Category.INSUFFICIENT, Priority.LOW) == Team.TRIAGE


# --- input guard: no real content never reaches the model ---

@pytest.mark.parametrize("bad", ["", "   ", "\n\t", "!!!", "🙂🙂", "..", "a"])
def test_input_guard_returns_safe_fallback(bad):
    result = route_ticket(bad)
    assert result.category == Category.INSUFFICIENT  # no content -> bounce back to user
    assert result.priority == Priority.LOW
    assert result.assigned_team == Team.TRIAGE
    assert len(result.reasoning) >= 10


# --- full pipeline with a faked model ---

def test_team_is_derived_not_taken_from_model(monkeypatch):
    def fake_llm(_ticket):
        return ModelDecision(
            category=Category.PERFORMANCE_AVAILABILITY,
            priority=Priority.HIGH,
            reasoning="An outage brought the production service down, so High.",
        )

    monkeypatch.setattr(router_module, "_classify_with_llm", fake_llm)
    result = route_ticket("ingestion is returning 502s and our app is down")
    assert result.priority == Priority.HIGH
    # High + Performance -> Core Infrastructure, computed in code
    assert result.assigned_team == Team.CORE_INFRASTRUCTURE


def test_api_failure_falls_back_without_crashing(monkeypatch):
    def boom(_ticket):
        raise RuntimeError("simulated API failure (e.g., invalid key)")

    monkeypatch.setattr(router_module, "_classify_with_llm", boom)
    result = route_ticket("a genuine ticket about the SDK failing to import")
    assert result.category == Category.OTHER
    assert result.assigned_team == Team.TRIAGE


def test_output_contract_is_exactly_four_fields(monkeypatch):
    def fake_llm(_ticket):
        return ModelDecision(
            category=Category.DOCUMENTATION,
            priority=Priority.LOW,
            reasoning="A broken docs link with no functional impact, so Low.",
        )

    monkeypatch.setattr(router_module, "_classify_with_llm", fake_llm)
    output = route_ticket("your documentation link is broken").to_output_dict()
    assert set(output.keys()) == {"category", "priority", "assigned_team", "reasoning"}


def test_reasoning_is_length_capped(monkeypatch):
    def fake_llm(_ticket):
        return ModelDecision(category=Category.OTHER, priority=Priority.LOW, reasoning="x" * 500)

    monkeypatch.setattr(router_module, "_classify_with_llm", fake_llm)
    result = route_ticket("some real content to classify")
    assert len(result.reasoning) <= 200
