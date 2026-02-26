from __future__ import annotations

from dataclasses import dataclass, field

from .domain_event import DomainEvent
from .entity import AuditableEntity


@dataclass
class AggregateRoot(AuditableEntity):
    """Base class for aggregate roots. Collects domain events for later dispatch."""

    _events: list[DomainEvent] = field(default_factory=list, init=False, repr=False, compare=False)

    def register_event(self, event: DomainEvent) -> None:
        self._events.append(event)

    def collect_events(self) -> list[DomainEvent]:
        """Return and clear all pending domain events."""
        events = list(self._events)
        self._events.clear()
        return events

    @property
    def pending_events(self) -> list[DomainEvent]:
        return list(self._events)
