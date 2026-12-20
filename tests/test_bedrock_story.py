from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from app import main
from app.main import app, capsule_repository
from app.services.bedrock_client import BedrockStoryClient
from app.services.story_service import StoryService


client = TestClient(app)


class FakeRuntime:
    """Stands in for the boto3 bedrock-runtime client. No AWS calls."""

    def __init__(self, text="A warm Christmas story.", error=None):
        self.text = text
        self.error = error
        self.calls = []

    def converse(self, **kwargs):
        self.calls.append(kwargs)
        if self.error:
            raise self.error
        return {"output": {"message": {"content": [{"text": self.text}]}}}


def sample_capsule():
    return SimpleNamespace(name="Christmas 2026")


def sample_memories():
    return [
        {"caption": "Our first Christmas together"},
        {"caption": "Opening presents"},
    ]


def test_bedrock_story_is_used_when_client_is_configured():
    runtime = FakeRuntime(text="Our Christmas Story\n\nA lovely evening.")
    service = StoryService(
        BedrockStoryClient("test-model", "ap-south-1", runtime_client=runtime)
    )

    story = service.generate_story(sample_capsule(), sample_memories())

    assert story == "Our Christmas Story\n\nA lovely evening."
    assert len(runtime.calls) == 1
    assert runtime.calls[0]["modelId"] == "test-model"
    # The captions must be part of the prompt sent to the model.
    prompt = runtime.calls[0]["messages"][0]["content"][0]["text"]
    assert "Opening presents" in prompt


def test_falls_back_to_template_when_bedrock_fails():
    runtime = FakeRuntime(error=RuntimeError("AWS is unavailable"))
    service = StoryService(
        BedrockStoryClient("test-model", "ap-south-1", runtime_client=runtime)
    )

    story = service.generate_story(sample_capsule(), sample_memories())

    assert "Christmas 2026" in story
    assert "Opening presents" in story


def test_falls_back_to_template_when_bedrock_returns_empty_text():
    runtime = FakeRuntime(text="   ")
    service = StoryService(
        BedrockStoryClient("test-model", "ap-south-1", runtime_client=runtime)
    )

    story = service.generate_story(sample_capsule(), sample_memories())

    assert "Our Little Moments: Christmas 2026" in story


def test_no_client_uses_template():
    service = StoryService()

    story = service.generate_story(sample_capsule(), sample_memories())

    assert "Our Little Moments: Christmas 2026" in story


def test_wrap_endpoint_returns_500_with_friendly_message_on_unexpected_error(
    monkeypatch,
):
    capsule_repository.capsules.clear()
    created = client.post(
        "/capsules",
        json={
            "creator_id": "user001",
            "name": "Christmas Memories",
            "description": "",
            "start_date": "2026-12-01T00:00:00Z",
            "end_date": "2027-01-01T00:00:00Z",
        },
    )
    capsule_id = created.json()["capsule_id"]

    def broken_generate(*args, **kwargs):
        raise RuntimeError("something unexpected")

    monkeypatch.setattr(main.story_service, "generate_story", broken_generate)

    response = client.post(
        f"/capsules/{capsule_id}/wrap",
        json={"memories": [{"caption": "Opening presents"}]},
    )

    assert response.status_code == 500
    assert response.json()["detail"] == (
        "Story generation failed. Please try again."
    )
