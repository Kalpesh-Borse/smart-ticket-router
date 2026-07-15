"""Smart Ticket Router for Memsy — classifies a support ticket into
category, priority, assigned_team, and a one-line reasoning (as JSON).

Public entry point: `route_ticket(text) -> RoutedTicket`.
"""

from .preprocess import extract_text_from_file
from .router import has_real_content, route_ticket, within_size_limit
from .schema import RoutedTicket

__all__ = [
    "route_ticket",
    "has_real_content",
    "within_size_limit",
    "extract_text_from_file",
    "RoutedTicket",
]
