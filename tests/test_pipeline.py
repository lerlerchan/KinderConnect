from pathlib import Path

from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app


def _client(tmp_path: Path) -> TestClient:
    db_path = tmp_path / "pipeline.db"
    settings = Settings(db_path=str(db_path), model_runtime_priority=["foundry_local", "ollama"])
    return TestClient(create_app(settings))


def test_pipeline_runs_sequential_stages(tmp_path: Path) -> None:
    client = _client(tmp_path)
    client.post(
        "/api/ingest/observation",
        json={
            "child_id": "child-1",
            "teacher_id": "teacher-1",
            "category": "academic",
            "note": "Recognized letters A to D.",
            "observed_at": "2026-03-10T09:30:00",
        },
    )
    client.post(
        "/api/ingest/attendance",
        json={
            "child_id": "child-1",
            "attendance_date": "2026-03-10",
            "status": "present",
        },
    )

    response = client.post(
        "/api/pipeline/run",
        json={
            "child_id": "child-1",
            "period_start": "2026-03-01",
            "period_end": "2026-03-31",
        },
    )

    assert response.status_code == 201
    payload = response.json()
    assert payload["status"] == "done"
    assert payload["runtime_used"] == "foundry_local"
    assert payload["stages"] == ["teacher", "planner", "parent"]
    assert isinstance(payload["report_id"], int)
