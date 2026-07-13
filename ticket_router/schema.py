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
