
import datetime
from app.models.capsule import Capsule
from app.repositories.capsule_repository import CapsuleRepository


def create_test_capsule():
    return Capsule(
        capsule_id="cap-001",
        creator_id="user-001",
        name="Christmas Memories",
        description="Memories with friends",
        start_date=datetime.datetime(
            2026, 12, 20, tzinfo=datetime.timezone.utc
        ),
        end_date=datetime.datetime(
            2026, 12, 27, tzinfo=datetime.timezone.utc
        ),
        cover_image=None
    )


def test_save_capsule():
    repository = CapsuleRepository()
    capsule = create_test_capsule()

    repository.save(capsule)

    assert "cap-001" in repository.capsules


def test_get_capsule_by_id():
    repository = CapsuleRepository()
    capsule = create_test_capsule()

    repository.save(capsule)

    retrieved_capsule = repository.get_by_id("cap-001")

    assert retrieved_capsule == capsule


def test_get_unknown_capsule_returns_none():
    repository = CapsuleRepository()

    result = repository.get_by_id("unknown-id")

    assert result is None
