
import datetime

import pytest
from app.exceptions import CapsuleNotFoundError

from app.models.capsule import Capsule
from app.services.capsule_service import CapsuleService
from app.repositories.capsule_repository import CapsuleRepository


def test_create_capsule_and_save():
    repository = CapsuleRepository()
    service = CapsuleService(repository)

    capsule = service.create_capsule(
        creator_id="user-001",
        name="Christmas Memories",
        description="Our holiday moments",
        start_date=datetime.datetime(
            2026, 12, 20, tzinfo=datetime.timezone.utc
        ),
        end_date=datetime.datetime(
            2026, 12, 27, tzinfo=datetime.timezone.utc
        ),
        cover_image=None
    )

    assert isinstance(capsule, Capsule)
    assert capsule.creator_id == "user-001"
    assert capsule.name == "Christmas Memories"

    retrieved = repository.get_by_id(capsule.capsule_id)

    assert retrieved == capsule
    
def test_get_existing_capsule():
    repository = CapsuleRepository()
    service = CapsuleService(repository)

    capsule = service.create_capsule(
        creator_id="user-001",
        name="Christmas Memories",
        description="Holiday moments",
        start_date=datetime.datetime(
            2026, 12, 20, tzinfo=datetime.timezone.utc
        ),
        end_date=datetime.datetime(
            2026, 12, 27, tzinfo=datetime.timezone.utc
        ),
        cover_image=None
    )

    retrieved = service.get_capsule(capsule.capsule_id)

    assert retrieved == capsule


def test_get_missing_capsule():
    repository = CapsuleRepository()
    service = CapsuleService(repository)

    with pytest.raises(CapsuleNotFoundError):
        service.get_capsule("does-not-exist")
