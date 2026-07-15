"""The data shapes the router uses.

- `ModelDecision`: what we ask the LLM to return (3 fields). The team is NOT here
  because we derive it in code (D-013, Option 2).
- `RoutedTicket`: the final 4-field output contract the caller receives.

Note on `reasoning` length: OpenAI's strict Structured Outputs does not reliably
support string min/max-length constraints, so we deliberately keep those OUT of
the model schema and enforce the one-sentence length in code instead
(see router._clean_reasoning). This is defense in depth: don't rely on a schema
feature that may not be honored.
"""

from pydantic import BaseModel, ConfigDict, Field

from .taxonomy import Category, Priority, Team


class ModelDecision(BaseModel):
    """The LLM's answer. Enums make invalid category/priority values impossible."""

    # forbid any extra field -> becomes additionalProperties:false in the schema
    model_config = ConfigDict(extra="forbid")

    category: Category
    priority: Priority
    reasoning: str = Field(description="One short sentence justifying the category and priority.")


class TicketDigest(BaseModel):
    """A structured summary of a long ticket/document, produced before classifying.

    Used in the extraction tier. The fields are chosen so the important
    classification signals (impact, security) cannot be silently dropped.
    """

    model_config = ConfigDict(extra="forbid")

    main_problem: str = Field(description="One line: what the user is reporting.")
    affected_area: str = Field(description="Which part of the product (SDK, retrieval, security, billing, ...) or 'unclear'.")
    impact: str = Field(description="Is the product down, degraded, or no functional impact? How many users? Any deadline?")
    security_or_data_risk: str = Field(description="Any mention of data exposure, leak, PII, or access control — 'none' if absent.")
    key_signals: str = Field(description="Error codes, symptoms, or specific messages that help classification.")


class RoutedTicket(BaseModel):
    """The final, 4-field result returned to the caller — the output contract."""

    model_config = ConfigDict(extra="forbid")

    category: Category
    priority: Priority
    assigned_team: Team
    reasoning: str

    def to_output_dict(self) -> dict:
        """Return the plain dict/JSON the mission asks for (values as strings)."""
        return {
            "category": self.category.value,
            "priority": self.priority.value,
            "assigned_team": self.assigned_team.value,
            "reasoning": self.reasoning,
        }
