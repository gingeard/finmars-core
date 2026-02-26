from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

from .exceptions import BusinessRuleViolationError
from .value_object import ValueObject


@dataclass(frozen=True)
class DateRange(ValueObject):
    """Value object representing a date range (inclusive start, inclusive end)."""

    start: date
    end: date

    def __post_init__(self) -> None:
        if self.start > self.end:
            raise BusinessRuleViolationError(
                f"Start date ({self.start}) must not be after end date ({self.end})"
            )

    @property
    def days(self) -> int:
        return (self.end - self.start).days + 1

    def contains(self, d: date) -> bool:
        return self.start <= d <= self.end

    def overlaps(self, other: DateRange) -> bool:
        return self.start <= other.end and other.start <= self.end

    def gap(self, other: DateRange) -> DateRange | None:
        """Return the gap between two non-overlapping ranges, or None if they overlap/abut."""
        if self.overlaps(other):
            return None
        if self.end < other.start:
            gap_start = self.end + timedelta(days=1)
            gap_end = other.start - timedelta(days=1)
        else:
            gap_start = other.end + timedelta(days=1)
            gap_end = self.start - timedelta(days=1)
        if gap_start > gap_end:
            return None
        return DateRange(start=gap_start, end=gap_end)

    def merge(self, other: DateRange) -> DateRange:
        """Merge two overlapping or abutting ranges."""
        if not self.overlaps(other) and self.gap(other) is not None:
            raise BusinessRuleViolationError("Cannot merge non-overlapping, non-abutting date ranges")
        return DateRange(start=min(self.start, other.start), end=max(self.end, other.end))

    def intersection(self, other: DateRange) -> DateRange | None:
        """Return the overlapping portion, or None if no overlap."""
        if not self.overlaps(other):
            return None
        return DateRange(start=max(self.start, other.start), end=min(self.end, other.end))

    def __repr__(self) -> str:
        return f"DateRange({self.start}, {self.end})"
