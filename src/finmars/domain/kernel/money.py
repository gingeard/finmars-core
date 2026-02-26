from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

from .exceptions import BusinessRuleViolationError
from .value_object import ValueObject

VALID_CURRENCIES = frozenset({
    "USD", "EUR", "GBP", "JPY", "CHF", "CAD", "AUD", "NZD",
    "SEK", "NOK", "DKK", "SGD", "HKD", "KRW", "CNY", "INR",
    "BRL", "MXN", "ZAR", "TRY", "PLN", "CZK", "HUF", "ILS",
    "THB", "MYR", "PHP", "IDR", "TWD", "RUB", "AED", "SAR",
})


@dataclass(frozen=True)
class Money(ValueObject):
    """Value object representing a monetary amount with currency."""

    amount: Decimal
    currency: str

    def __post_init__(self) -> None:
        if not isinstance(self.amount, Decimal):
            object.__setattr__(self, "amount", Decimal(str(self.amount)))
        if self.currency not in VALID_CURRENCIES:
            raise BusinessRuleViolationError(f"Invalid currency: {self.currency}")

    def _check_same_currency(self, other: Money) -> None:
        if self.currency != other.currency:
            raise BusinessRuleViolationError(
                f"Cannot operate on different currencies: {self.currency} and {other.currency}"
            )

    def __add__(self, other: object) -> Money:
        if not isinstance(other, Money):
            return NotImplemented
        self._check_same_currency(other)
        return Money(amount=self.amount + other.amount, currency=self.currency)

    def __sub__(self, other: object) -> Money:
        if not isinstance(other, Money):
            return NotImplemented
        self._check_same_currency(other)
        return Money(amount=self.amount - other.amount, currency=self.currency)

    def __mul__(self, factor: object) -> Money:
        if not isinstance(factor, int | float | Decimal):
            return NotImplemented
        return Money(amount=self.amount * Decimal(str(factor)), currency=self.currency)

    def __neg__(self) -> Money:
        return Money(amount=-self.amount, currency=self.currency)

    def __abs__(self) -> Money:
        return Money(amount=abs(self.amount), currency=self.currency)

    def __gt__(self, other: object) -> bool:
        if not isinstance(other, Money):
            return NotImplemented
        self._check_same_currency(other)
        return self.amount > other.amount

    def __ge__(self, other: object) -> bool:
        if not isinstance(other, Money):
            return NotImplemented
        self._check_same_currency(other)
        return self.amount >= other.amount

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, Money):
            return NotImplemented
        self._check_same_currency(other)
        return self.amount < other.amount

    def __le__(self, other: object) -> bool:
        if not isinstance(other, Money):
            return NotImplemented
        self._check_same_currency(other)
        return self.amount <= other.amount

    @property
    def is_zero(self) -> bool:
        return self.amount == Decimal("0")

    @property
    def is_positive(self) -> bool:
        return self.amount > Decimal("0")

    @property
    def is_negative(self) -> bool:
        return self.amount < Decimal("0")

    def round(self, places: int = 2) -> Money:
        quantize_str = Decimal(10) ** -places
        return Money(
            amount=self.amount.quantize(quantize_str, rounding=ROUND_HALF_UP),
            currency=self.currency,
        )

    @classmethod
    def zero(cls, currency: str) -> Money:
        return cls(amount=Decimal("0"), currency=currency)

    def __repr__(self) -> str:
        return f"Money({self.amount}, '{self.currency}')"
