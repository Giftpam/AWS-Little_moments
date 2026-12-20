
import pytest

from app.services.membership_service import MembershipService
from app.repositories.membership_repository import Membership_Repository
from app.repositories.capsule_repository import CapsuleRepository
from app.models.capsule import Capsule
from app.exceptions import CapsuleNotFoundError
import datetime


def create_capsule():
    return Capsule(
        capsule_id="cap-001",
        creator_id="user-001",
        name="Winter Memories",
        description="Our holiday memories",
        start_date=datetime.datetime(2026, 12, 1, tzinfo=datetime.timezone.utc),
        end_date=datetime.datetime(2027, 1, 1, tzinfo=datetime.timezone.utc),
        cover_image=None
    )


def setup_service():
    membership_repository = Membership_Repository()
    capsule_repository = CapsuleRepository()

    capsule = create_capsule()
    capsule_repository.save(capsule)

    service = MembershipService(
        membership_repository,
        capsule_repository
    )

    return service, capsule


def test_add_member():
    service, capsule = setup_service()

    membership = service.add_member(capsule.capsule_id, "user-002")

    assert membership.user_id == "user-002"
    assert membership.capsule_id == capsule.capsule_id
    assert membership.role == "member"


def test_prevent_duplicate_membership():
    service, capsule = setup_service()

    service.add_member(capsule.capsule_id, "user-002")

    with pytest.raises(ValueError):
        service.add_member(capsule.capsule_id, "user-002")


def test_capsule_must_exist():
    service, capsule = setup_service()

    with pytest.raises(CapsuleNotFoundError):
        service.add_member("unknown-capsule", "user-002")


def test_cannot_join_closed_capsule():
    service, capsule = setup_service()
    capsule.status = "closed"

    with pytest.raises(ValueError):
        service.add_member(capsule.capsule_id, "user-002")


def test_get_capsule_members():
    service, capsule = setup_service()

    service.add_member(capsule.capsule_id, "user-002")
    service.add_member(capsule.capsule_id, "user-003")

    members = service.get_capsule_members(capsule.capsule_id)

    assert len(members) == 2


def test_get_user_memberships():
    service, capsule = setup_service()

    service.add_member(capsule.capsule_id, "user-002")

    memberships = service.get_user_memberships("user-002")

    assert len(memberships) == 1
