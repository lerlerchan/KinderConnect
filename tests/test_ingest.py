from pathlib import Path

from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app


def _client(tmp_path: Path) -> TestClient:
    db_path = tmp_path / "test.db"
    settings = Settings(db_path=str(db_path), model_runtime_priority=["foundry_local", "ollama"])
    app = create_app(settings)
    return TestClient(app)


def test_ingest_observation(tmp_path: Path) -> None:
    client = _client(tmp_path)
    response = client.post(
        "/api/ingest/observation",
        json={
            "child_id": "c1",
            "teacher_id": "t1",
            "category": "social",
            "note": "Played well in group activity.",
            "observed_at": "2026-03-17T09:00:00",
        },
    )
    assert response.status_code == 201
    payload = response.json()
    assert payload["type"] == "observation"
    assert isinstance(payload["id"], int)


def test_runtime_priority_defaults_to_foundry_first(tmp_path: Path) -> None:
    client = _client(tmp_path)
    response = client.get("/api/runtime")
    assert response.status_code == 200
    assert response.json()["priority"][0] == "foundry_local"
