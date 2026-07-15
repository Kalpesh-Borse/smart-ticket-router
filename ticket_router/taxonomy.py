"""The single source of truth for the router's taxonomy.

Everything about *what values are allowed* and *how a category maps to a team*
lives here, so the schema, the prompt, and the code can never drift apart.

See docs/design.md (sections 3-5) and docs/decisions.md (D-008, D-010..D-013).
"""

from enum import Enum


class Category(str, Enum):
    """The 8 problem-type categories plus a safety-net value.

    We inherit from `str` so each member is also a plain string
    (e.g. `Category.SECURITY_PRIVACY == "Security & Privacy"`), which makes
    JSON serialization and comparisons simple.
    """

    INTEGRATION_SDK = "Integration & SDK"
    MEMORY_EXTRACTION = "Memory Extraction"
    RETRIEVAL_SEARCH = "Retrieval & Search Quality"
    PERFORMANCE_AVAILABILITY = "Performance & Availability"
    SECURITY_PRIVACY = "Security & Privacy"
    BILLING_ACCOUNT = "Billing & Account"
    DOCUMENTATION = "Documentation"
    FEATURE_REQUEST = "Feature Request"
    OTHER = "Other / Needs Review"          # a real Memsy issue that fits no category → human review
    INSUFFICIENT = "Insufficient / Irrelevant"  # off-topic / vague / not a real ticket → bounce to user


class Priority(str, Enum):
    """The only three priority values the mission allows."""

    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"


class Team(str, Enum):
    """The five teams a ticket can be routed to."""

    DEVELOPER_SUPPORT = "Developer Support"
    MEMORY_DATA_ENGINEERING = "Memory & Data Engineering"
    CORE_INFRASTRUCTURE = "Core Infrastructure"
    BILLING_ACCOUNTS = "Billing & Accounts"
    TRIAGE = "Triage / Escalation"


# Informational only: a rough "usual" level per category, kept for reference.
# NOT used to decide priority — the model judges priority directly from business
# impact (impact-first; see the prompt and decision D-014).
BASELINE_PRIORITY = {
    Category.SECURITY_PRIVACY: Priority.HIGH,
    Category.INTEGRATION_SDK: Priority.MEDIUM,
    Category.MEMORY_EXTRACTION: Priority.MEDIUM,
    Category.RETRIEVAL_SEARCH: Priority.MEDIUM,
    Category.PERFORMANCE_AVAILABILITY: Priority.MEDIUM,
    Category.BILLING_ACCOUNT: Priority.LOW,
    Category.DOCUMENTATION: Priority.LOW,
    Category.FEATURE_REQUEST: Priority.LOW,
    Category.OTHER: Priority.LOW,
    Category.INSUFFICIENT: Priority.LOW,
}

# Straightforward category -> team mapping. Performance & Availability is the one
# exception (it depends on severity) and is handled in `derive_team`.
_CATEGORY_TO_TEAM = {
    Category.INTEGRATION_SDK: Team.DEVELOPER_SUPPORT,
    Category.DOCUMENTATION: Team.DEVELOPER_SUPPORT,
    Category.FEATURE_REQUEST: Team.DEVELOPER_SUPPORT,
    Category.MEMORY_EXTRACTION: Team.MEMORY_DATA_ENGINEERING,
    Category.RETRIEVAL_SEARCH: Team.MEMORY_DATA_ENGINEERING,
    Category.SECURITY_PRIVACY: Team.CORE_INFRASTRUCTURE,
    Category.BILLING_ACCOUNT: Team.BILLING_ACCOUNTS,
    Category.OTHER: Team.TRIAGE,
    Category.INSUFFICIENT: Team.TRIAGE,
}


def derive_team(category: Category, priority: Priority) -> Team:
    """Decide the owning team from the category (and priority).

    The team is a deterministic consequence of the category, so we compute it
    in code instead of trusting the model (D-013, Option 2). The only branch is
    Performance & Availability: a full outage (High) is a platform emergency and
    goes to Core Infrastructure; anything less goes to Memory & Data Engineering.
    """
    if category == Category.PERFORMANCE_AVAILABILITY:
        if priority == Priority.HIGH:
            return Team.CORE_INFRASTRUCTURE
        return Team.MEMORY_DATA_ENGINEERING
    return _CATEGORY_TO_TEAM[category]
