
import datetime

from app.models.membership import Membership
from app.repositories.membership_repository import Membership_Repository


def create_membership(membership_id, capsule_id, user_id, role="member"):
    return Membership(
        membership_id=membership_id,
        capsule_id=capsule_id,
        user_id=user_id,
        role=role,
        joined_at=datetime.datetime.now(datetime.timezone.utc)
    )


def test_save_membership():
    repository = Membership_Repository()
    membership = create_membership("mem-001", "cap-001", "user-001")

    result = repository.save(membership)

    assert result == membership
    assert repository.membership_repository["mem-001"] == membership


def test_get_by_existing_id():
    repository = Membership_Repository()
    membership = create_membership("mem-001", "cap-001", "user-001")
    repository.save(membership)

    result = repository.get_by_id("mem-001")

    assert result == membership


def test_get_by_missing_id():
    repository = Membership_Repository()

    result = repository.get_by_id("unknown")

    assert result is None


def test_get_by_capsule():
    repository = Membership_Repository()

    first = create_membership("mem-001", "cap-001", "user-001")
    second = create_membership("mem-002", "cap-001", "user-002")
    third = create_membership("mem-003", "cap-002", "user-003")

    repository.save(first)
    repository.save(second)
    repository.save(third)

    result = repository.get_by_capsule("cap-001")

    assert len(result) == 2
    assert first in result
    assert second in result
    assert third not in result


def test_get_by_empty_capsule():
    repository = Membership_Repository()

    result = repository.get_by_capsule("cap-unknown")

    assert result == []


def test_get_by_user():
    repository = Membership_Repository()

    first = create_membership("mem-001", "cap-001", "user-001")
    second = create_membership("mem-002", "cap-002", "user-001")
    third = create_membership("mem-003", "cap-003", "user-002")

    repository.save(first)
    repository.save(second)
    repository.save(third)

    result = repository.get_by_user("user-001")

    assert len(result) == 2
    assert first in result
    assert second in result
    assert third not in result

