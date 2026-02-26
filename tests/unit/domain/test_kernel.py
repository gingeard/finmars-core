import uuid
from datetime import date
from decimal import Decimal

import pytest

from finmars.domain.kernel import (
    AggregateRoot,
    AuditableEntity,
    BusinessRuleViolationError,
    DateRange,
    DomainEvent,
    Entity,
    Failure,
    Money,
    PageRequest,
    PageResponse,
    Specification,
    Success,
    ValueObject,
)

# === Entity ===


class TestEntity:
    def test_entity_has_uuid(self):
        e = Entity()
        assert isinstance(e.id, uuid.UUID)

    def test_entities_with_same_id_are_equal(self):
        uid = uuid.uuid4()
        e1 = Entity(id=uid)
        e2 = Entity(id=uid)
        assert e1 == e2

    def test_entities_with_different_id_are_not_equal(self):
        e1 = Entity()
        e2 = Entity()
        assert e1 != e2

    def test_entity_hash_is_based_on_id(self):
        uid = uuid.uuid4()
        e1 = Entity(id=uid)
        e2 = Entity(id=uid)
        assert hash(e1) == hash(e2)


class TestAuditableEntity:
    def test_has_timestamps(self):
        e = AuditableEntity()
        assert e.created_at is not None
        assert e.updated_at is not None


class TestValueObject:
    def test_value_object_is_frozen(self):
        vo = ValueObject()
        assert vo is not None


# === AggregateRoot ===


class TestAggregateRoot:
    def test_aggregate_root_is_entity(self):
        ar = AggregateRoot()
        assert isinstance(ar, Entity)
        assert isinstance(ar, AuditableEntity)

    def test_register_and_collect_events(self):
        ar = AggregateRoot()
        event = DomainEvent()
        ar.register_event(event)
        assert len(ar.pending_events) == 1
        collected = ar.collect_events()
        assert len(collected) == 1
        assert collected[0] is event
        assert len(ar.pending_events) == 0

    def test_collect_events_clears_list(self):
        ar = AggregateRoot()
        ar.register_event(DomainEvent())
        ar.register_event(DomainEvent())
        events = ar.collect_events()
        assert len(events) == 2
        assert ar.collect_events() == []

    def test_pending_events_returns_copy(self):
        ar = AggregateRoot()
        ar.register_event(DomainEvent())
        pending = ar.pending_events
        pending.clear()
        assert len(ar.pending_events) == 1


# === Result ===


class TestResult:
    def test_success(self):
        result = Success(value=42)
        assert result.is_success is True
        assert result.is_failure is False
        assert result.value == 42

    def test_failure(self):
        result = Failure(error="something went wrong")
        assert result.is_failure is True
        assert result.is_success is False
        assert result.error == "something went wrong"

    def test_success_with_none_value(self):
        result = Success(value=None)
        assert result.is_success is True
        assert result.value is None

    def test_success_equality(self):
        assert Success(value=1) == Success(value=1)
        assert Success(value=1) != Success(value=2)

    def test_failure_equality(self):
        assert Failure(error="a") == Failure(error="a")
        assert Failure(error="a") != Failure(error="b")


# === Specification ===


class _IsPositive(Specification[int]):
    def is_satisfied_by(self, candidate: int) -> bool:
        return candidate > 0


class _IsEven(Specification[int]):
    def is_satisfied_by(self, candidate: int) -> bool:
        return candidate % 2 == 0


class TestSpecification:
    def test_single_spec(self):
        spec = _IsPositive()
        assert spec.is_satisfied_by(5) is True
        assert spec.is_satisfied_by(-1) is False

    def test_and_composition(self):
        spec = _IsPositive().and_(_IsEven())
        assert spec.is_satisfied_by(4) is True
        assert spec.is_satisfied_by(3) is False
        assert spec.is_satisfied_by(-2) is False

    def test_or_composition(self):
        spec = _IsPositive().or_(_IsEven())
        assert spec.is_satisfied_by(3) is True
        assert spec.is_satisfied_by(-2) is True
        assert spec.is_satisfied_by(-3) is False

    def test_not_composition(self):
        spec = _IsPositive().not_()
        assert spec.is_satisfied_by(-1) is True
        assert spec.is_satisfied_by(1) is False

    def test_complex_composition(self):
        # Positive AND NOT Even = positive odd numbers
        spec = _IsPositive().and_(_IsEven().not_())
        assert spec.is_satisfied_by(3) is True
        assert spec.is_satisfied_by(4) is False
        assert spec.is_satisfied_by(-3) is False


# === Money ===


class TestMoney:
    def test_creation(self):
        m = Money(amount=Decimal("100.50"), currency="USD")
        assert m.amount == Decimal("100.50")
        assert m.currency == "USD"

    def test_creation_from_int(self):
        m = Money(amount=100, currency="USD")
        assert m.amount == Decimal("100")

    def test_invalid_currency(self):
        with pytest.raises(BusinessRuleViolationError, match="Invalid currency"):
            Money(amount=Decimal("10"), currency="XYZ")

    def test_addition(self):
        m1 = Money(amount=Decimal("10"), currency="USD")
        m2 = Money(amount=Decimal("20"), currency="USD")
        result = m1 + m2
        assert result.amount == Decimal("30")
        assert result.currency == "USD"

    def test_subtraction(self):
        m1 = Money(amount=Decimal("30"), currency="EUR")
        m2 = Money(amount=Decimal("10"), currency="EUR")
        result = m1 - m2
        assert result.amount == Decimal("20")

    def test_multiplication(self):
        m = Money(amount=Decimal("10"), currency="USD")
        result = m * 3
        assert result.amount == Decimal("30")

    def test_negation(self):
        m = Money(amount=Decimal("10"), currency="USD")
        result = -m
        assert result.amount == Decimal("-10")

    def test_abs(self):
        m = Money(amount=Decimal("-10"), currency="USD")
        result = abs(m)
        assert result.amount == Decimal("10")

    def test_different_currency_addition_raises(self):
        m1 = Money(amount=Decimal("10"), currency="USD")
        m2 = Money(amount=Decimal("10"), currency="EUR")
        with pytest.raises(BusinessRuleViolationError, match="different currencies"):
            m1 + m2

    def test_comparison(self):
        m1 = Money(amount=Decimal("10"), currency="USD")
        m2 = Money(amount=Decimal("20"), currency="USD")
        assert m1 < m2
        assert m2 > m1
        assert m1 <= m2
        assert m2 >= m1

    def test_comparison_different_currency_raises(self):
        m1 = Money(amount=Decimal("10"), currency="USD")
        m2 = Money(amount=Decimal("10"), currency="EUR")
        with pytest.raises(BusinessRuleViolationError):
            _ = m1 < m2

    def test_is_zero(self):
        assert Money.zero("USD").is_zero is True
        assert Money(amount=Decimal("1"), currency="USD").is_zero is False

    def test_is_positive(self):
        assert Money(amount=Decimal("10"), currency="USD").is_positive is True
        assert Money(amount=Decimal("-10"), currency="USD").is_positive is False

    def test_is_negative(self):
        assert Money(amount=Decimal("-10"), currency="USD").is_negative is True
        assert Money(amount=Decimal("10"), currency="USD").is_negative is False

    def test_round(self):
        m = Money(amount=Decimal("10.555"), currency="USD")
        rounded = m.round(2)
        assert rounded.amount == Decimal("10.56")

    def test_zero_factory(self):
        m = Money.zero("GBP")
        assert m.amount == Decimal("0")
        assert m.currency == "GBP"

    def test_immutable(self):
        m = Money(amount=Decimal("10"), currency="USD")
        with pytest.raises(AttributeError):
            m.amount = Decimal("20")


# === DateRange ===


class TestDateRange:
    def test_creation(self):
        dr = DateRange(start=date(2024, 1, 1), end=date(2024, 12, 31))
        assert dr.start == date(2024, 1, 1)
        assert dr.end == date(2024, 12, 31)

    def test_invalid_range(self):
        with pytest.raises(BusinessRuleViolationError, match="must not be after"):
            DateRange(start=date(2024, 12, 31), end=date(2024, 1, 1))

    def test_days(self):
        dr = DateRange(start=date(2024, 1, 1), end=date(2024, 1, 10))
        assert dr.days == 10

    def test_single_day_range(self):
        dr = DateRange(start=date(2024, 1, 1), end=date(2024, 1, 1))
        assert dr.days == 1

    def test_contains(self):
        dr = DateRange(start=date(2024, 1, 1), end=date(2024, 12, 31))
        assert dr.contains(date(2024, 6, 15)) is True
        assert dr.contains(date(2023, 6, 15)) is False
        assert dr.contains(date(2024, 1, 1)) is True
        assert dr.contains(date(2024, 12, 31)) is True

    def test_overlaps(self):
        dr1 = DateRange(start=date(2024, 1, 1), end=date(2024, 6, 30))
        dr2 = DateRange(start=date(2024, 6, 1), end=date(2024, 12, 31))
        dr3 = DateRange(start=date(2024, 7, 1), end=date(2024, 12, 31))
        assert dr1.overlaps(dr2) is True
        assert dr1.overlaps(dr3) is False

    def test_gap(self):
        dr1 = DateRange(start=date(2024, 1, 1), end=date(2024, 3, 31))
        dr2 = DateRange(start=date(2024, 5, 1), end=date(2024, 6, 30))
        gap = dr1.gap(dr2)
        assert gap is not None
        assert gap.start == date(2024, 4, 1)
        assert gap.end == date(2024, 4, 30)

    def test_gap_none_when_overlapping(self):
        dr1 = DateRange(start=date(2024, 1, 1), end=date(2024, 6, 30))
        dr2 = DateRange(start=date(2024, 6, 1), end=date(2024, 12, 31))
        assert dr1.gap(dr2) is None

    def test_gap_none_when_abutting(self):
        dr1 = DateRange(start=date(2024, 1, 1), end=date(2024, 3, 31))
        dr2 = DateRange(start=date(2024, 4, 1), end=date(2024, 6, 30))
        assert dr1.gap(dr2) is None

    def test_merge(self):
        dr1 = DateRange(start=date(2024, 1, 1), end=date(2024, 6, 30))
        dr2 = DateRange(start=date(2024, 6, 1), end=date(2024, 12, 31))
        merged = dr1.merge(dr2)
        assert merged.start == date(2024, 1, 1)
        assert merged.end == date(2024, 12, 31)

    def test_merge_abutting(self):
        dr1 = DateRange(start=date(2024, 1, 1), end=date(2024, 3, 31))
        dr2 = DateRange(start=date(2024, 4, 1), end=date(2024, 6, 30))
        merged = dr1.merge(dr2)
        assert merged.start == date(2024, 1, 1)
        assert merged.end == date(2024, 6, 30)

    def test_merge_non_overlapping_raises(self):
        dr1 = DateRange(start=date(2024, 1, 1), end=date(2024, 3, 31))
        dr2 = DateRange(start=date(2024, 5, 1), end=date(2024, 6, 30))
        with pytest.raises(BusinessRuleViolationError, match="non-overlapping"):
            dr1.merge(dr2)

    def test_intersection(self):
        dr1 = DateRange(start=date(2024, 1, 1), end=date(2024, 6, 30))
        dr2 = DateRange(start=date(2024, 4, 1), end=date(2024, 12, 31))
        inter = dr1.intersection(dr2)
        assert inter is not None
        assert inter.start == date(2024, 4, 1)
        assert inter.end == date(2024, 6, 30)

    def test_intersection_none(self):
        dr1 = DateRange(start=date(2024, 1, 1), end=date(2024, 3, 31))
        dr2 = DateRange(start=date(2024, 5, 1), end=date(2024, 6, 30))
        assert dr1.intersection(dr2) is None


# === Pagination ===


class TestPageRequest:
    def test_defaults(self):
        pr = PageRequest()
        assert pr.page == 1
        assert pr.size == 20

    def test_offset_and_limit(self):
        pr = PageRequest(page=3, size=10)
        assert pr.offset == 20
        assert pr.limit == 10

    def test_page_clamped_to_1(self):
        pr = PageRequest(page=0)
        assert pr.page == 1

    def test_size_clamped_to_default(self):
        pr = PageRequest(size=0)
        assert pr.size == 20

    def test_size_clamped_to_max(self):
        pr = PageRequest(size=500)
        assert pr.size == 100


class TestPageResponse:
    def test_total_pages(self):
        resp = PageResponse(items=("a", "b"), total=10, page=1, size=3)
        assert resp.total_pages == 4

    def test_total_pages_zero(self):
        resp = PageResponse(items=(), total=0, page=1, size=10)
        assert resp.total_pages == 0

    def test_has_next(self):
        resp = PageResponse(items=("a",), total=10, page=1, size=5)
        assert resp.has_next is True

    def test_has_no_next(self):
        resp = PageResponse(items=("a",), total=10, page=2, size=5)
        assert resp.has_next is False

    def test_has_previous(self):
        resp = PageResponse(items=("a",), total=10, page=2, size=5)
        assert resp.has_previous is True

    def test_has_no_previous(self):
        resp = PageResponse(items=("a",), total=10, page=1, size=5)
        assert resp.has_previous is False

    def test_empty_factory(self):
        pr = PageRequest(page=1, size=10)
        resp = PageResponse.empty(pr)
        assert resp.items == ()
        assert resp.total == 0

    def test_from_items(self):
        pr = PageRequest(page=1, size=10)
        resp = PageResponse.from_items(["a", "b", "c"], total=100, request=pr)
        assert resp.items == ("a", "b", "c")
        assert resp.total == 100
        assert resp.page == 1
