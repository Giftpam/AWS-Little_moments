
from types import SimpleNamespace
import pytest

from app.services.story_service import StoryService


def test_generate_story():
    service = StoryService()

    capsule = SimpleNamespace(name="Christmas 2026")

    memories = [
        {"caption": "Our first Christmas together"},
        {"caption": "Opening presents"},
        {"caption": "Dinner with friends"}
    ]

    story = service.generate_story(capsule, memories)

    assert "Christmas 2026" in story
    assert "Our first Christmas together" in story
    assert "Opening presents" in story
    assert "Dinner with friends" in story


def test_generate_story_without_memories():
    service = StoryService()

    capsule = SimpleNamespace(name="Christmas 2026")

    with pytest.raises(ValueError):
        service.generate_story(capsule, [])


def test_generate_story_without_valid_captions():
    service = StoryService()

    capsule = SimpleNamespace(name="Christmas 2026")

    memories = [
        {"caption": ""},
        {"caption": None}
    ]

    with pytest.raises(ValueError):
        service.generate_story(capsule, memories)
