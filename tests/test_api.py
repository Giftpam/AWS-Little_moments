
from datetime import datetime, timezone

from fastapi.testclient import TestClient

from app.main import app, capsule_repository

class FakeStoryClient:
    def generate(self, title, captions):
        return (
            f"Our Little Moments: {title}\n\n"
            + "\n".join(captions)
        )

client = TestClient(app)


def setup_function():
    capsule_repository.capsules.clear()


def create_sample_capsule():
    response = client.post(
        "/capsules",
        json={
            "creator_id": "user001",
            "name": "Christmas Memories",
            "description": "Our holiday memories",
            "start_date": "2026-12-01T00:00:00Z",
            "end_date": "2027-01-01T00:00:00Z",
            "cover_image": "cover.jpg"
        }
    )
    return response


def test_home():
    response = client.get("/")
    assert response.status_code == 200


def test_create_capsule():
    response = create_sample_capsule()

    assert response.status_code == 200
    assert response.json()["name"] == "Christmas Memories"
    assert "capsule_id" in response.json()


def test_get_capsule():
    created = create_sample_capsule()
    capsule_id = created.json()["capsule_id"]

    response = client.get(f"/capsules/{capsule_id}")

    assert response.status_code == 200
    assert response.json()["capsule_id"] == capsule_id


def test_get_missing_capsule():
    response = client.get("/capsules/does-not-exist")

    assert response.status_code == 404

def test_generate_wrap():
    from app.main import story_service

    original_client = story_service.ai_client
    story_service.ai_client = FakeStoryClient()

    try:
        created = create_sample_capsule()
        capsule_id = created.json()["capsule_id"]

        response = client.post(
            f"/capsules/{capsule_id}/wrap",
            json={
                "memories": [
                    {"caption": "Our first Christmas together"},
                    {"caption": "Opening presents"},
                    {"caption": "Dinner with friends"}
                ]
            }
        )

        assert response.status_code == 200
        assert "Christmas Memories" in response.json()["story"]
        assert "Opening presents" in response.json()["story"]

    finally:
        story_service.ai_client = original_client

    assert response.status_code == 200
    assert "Christmas Memories" in response.json()["story"]
    assert "Opening presents" in response.json()["story"]


def test_generate_wrap_without_memories():
    created = create_sample_capsule()
    capsule_id = created.json()["capsule_id"]

    response = client.post(
        f"/capsules/{capsule_id}/wrap",
        json={"memories": []}
    )

    assert response.status_code == 400
