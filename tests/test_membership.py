
import datetime
import pytest

from app.models.membership import Membership


def test_create_valid_creator_membership():
    joined_at = datetime.datetime.now(datetime.timezone.utc)

    membership = Membership(
        membership_id="mem-001",
        capsule_id="cap-001",
        user_id="user-001",
        role="creator",
        joined_at=joined_at
    )

    assert membership.membership_id == "mem-001"
    assert membership.capsule_id == "cap-001"
    assert membership.user_id == "user-001"
    assert membership.role == "creator"
    assert membership.joined_at == joined_at


def test_create_valid_member_membership():
    joined_at = datetime.datetime.now(datetime.timezone.utc)

    membership = Membership(
        "mem-002", "cap-001", "user-002", "member", joined_at
    )

    assert membership.role == "member"


def test_empty_membership_id():
    with pytest.raises(ValueError):
        Membership("", "cap-001", "user-001", "creator",
                   datetime.datetime.now(datetime.timezone.utc))


def test_empty_capsule_id():
    with pytest.raises(ValueError):
        Membership("mem-001", "", "user-001", "creator",
                   datetime.datetime.now(datetime.timezone.utc))


def test_empty_user_id():
    with pytest.raises(ValueError):
        Membership("mem-001", "cap-001", "", "creator",
                   datetime.datetime.now(datetime.timezone.utc))


def test_invalid_role():
    with pytest.raises(ValueError):
        Membership("mem-001", "cap-001", "user-001", "admin",
                   datetime.datetime.now(datetime.timezone.utc))


def test_joined_at_must_be_datetime():
    with pytest.raises(TypeError):
        Membership("mem-001", "cap-001", "user-001", "creator",
                   "2026-12-16")


def test_joined_at_must_be_timezone_aware():
    naive_datetime = datetime.datetime(2026, 12, 16, 10, 0)

    with pytest.raises(ValueError):
        Membership("mem-001", "cap-001", "user-001", "creator",
                   naive_datetime)
