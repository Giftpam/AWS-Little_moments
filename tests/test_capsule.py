import pytest
import datetime
from app.models.capsule import Capsule
UTC = datetime.timezone.utc

start = datetime.datetime(2026, 12, 20, 0, 0, tzinfo=UTC)
end = datetime.datetime(2026, 12, 27, 0, 0, tzinfo=UTC)
def test_invalid_timeline():
    with pytest.raises(ValueError):
        Capsule(
            "cap-001",
            "user-001",
            "Christmas Together",
            "Our holiday memories",
            end,
            start,
            None
        )

def create_test_capsule():
    return Capsule(
        "cap-001",
        "user-001",
        "Christmas Together",
        "Our holiday memories",
        start,
        end,
        None
    )


# 1. Valid capsule creation
def test_valid_capsule_creation():
    capsule = create_test_capsule()

    assert capsule.name == "Christmas Together"
    assert capsule.creator_id == "user-001"
    assert capsule.status == "upcoming"


# 2. Capsule is upcoming before start
def test_capsule_upcoming():
    capsule = create_test_capsule()

    current_time = start - datetime.timedelta(days=1)
    capsule.update_status(current_time)

    assert capsule.status == "upcoming"


# 3. Capsule becomes active exactly at start
def test_capsule_active_at_start():
    capsule = create_test_capsule()

    capsule.update_status(start)

    assert capsule.status == "active"


# 4. Capsule remains active during its period
def test_capsule_active_during_period():
    capsule = create_test_capsule()

    current_time = start + datetime.timedelta(days=2)
    capsule.update_status(current_time)

    assert capsule.status == "active"


# 5. Capsule closes exactly at end
def test_capsule_closed_at_end():
    capsule = create_test_capsule()

    capsule.update_status(end)

    assert capsule.status == "closed"


# 6. Memories cannot be accepted at or after the deadline
def test_memories_rejected_after_deadline():
    capsule = create_test_capsule()

    assert capsule.can_accept_memories(end) is False


# 7. Closed capsule cannot reopen
def test_closed_capsule_cannot_reopen():
    capsule = create_test_capsule()

    capsule.update_status(end)
    capsule.update_status(start + datetime.timedelta(days=2))

    assert capsule.status == "closed"
