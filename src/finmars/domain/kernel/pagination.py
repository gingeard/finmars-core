from __future__ import annotations

from dataclasses import dataclass
from math import ceil
from typing import Generic, TypeVar

from .value_object import ValueObject

T = TypeVar("T")

DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100


@dataclass(frozen=True)
class PageRequest(ValueObject):
    """Request for a paginated set of results."""

    page: int = 1
    size: int = DEFAULT_PAGE_SIZE

    def __post_init__(self) -> None:
        if self.page < 1:
            object.__setattr__(self, "page", 1)
        if self.size < 1:
            object.__setattr__(self, "size", DEFAULT_PAGE_SIZE)
        if self.size > MAX_PAGE_SIZE:
            object.__setattr__(self, "size", MAX_PAGE_SIZE)

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.size

    @property
    def limit(self) -> int:
        return self.size


@dataclass(frozen=True)
class PageResponse(Generic[T]):
    """Paginated response containing items and pagination metadata."""

    items: tuple[T, ...]
    total: int
    page: int
    size: int

    @property
    def total_pages(self) -> int:
        if self.total == 0:
            return 0
        return ceil(self.total / self.size)

    @property
    def has_next(self) -> bool:
        return self.page < self.total_pages

    @property
    def has_previous(self) -> bool:
        return self.page > 1

    @classmethod
    def empty(cls, request: PageRequest) -> PageResponse[T]:
        return cls(items=(), total=0, page=request.page, size=request.size)

    @classmethod
    def from_items(cls, items: list[T], total: int, request: PageRequest) -> PageResponse[T]:
        return cls(items=tuple(items), total=total, page=request.page, size=request.size)
