"""Smart Ticket Router for Memsy — classifies a support ticket into
category, priority, assigned_team, and a one-line reasoning (as JSON).

Public entry point: `route_ticket(text) -> RoutedTicket`.
"""

from .router import route_ticket
from .schema import RoutedTicket

__all__ = ["route_ticket", "RoutedTicket"]
