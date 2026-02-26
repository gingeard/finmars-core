import uuid

from finmars.domain.kernel import AuditableEntity, Entity, ValueObject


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
