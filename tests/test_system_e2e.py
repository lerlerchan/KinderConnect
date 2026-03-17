from pathlib import Path

from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app


def _client(tmp_path: Path) -> TestClient:
    db_path = tmp_path / "system.db"
    settings = Settings(db_path=str(db_path), model_runtime_priority=["foundry_local", "ollama"])
    return TestClient(create_app(settings))


def test_end_to_end_local_flow(tmp_path: Path) -> None:
    source_dir = tmp_path / "kindersort-output"
    source_dir.mkdir(parents=True, exist_ok=True)
    (source_dir / "img1.png").write_text("fake image", encoding="utf-8")

    client = _client(tmp_path)

    assets = client.post(
        "/api/assets/ingest",
        json={"child_id": "child-e2e", "source_dir": str(source_dir.resolve())},
    )
    assert assets.status_code == 201
    assert assets.json()["imported_count"] == 1

    observation = client.post(
        "/api/ingest/observation",
        json={
            "child_id": "child-e2e",
            "teacher_id": "teacher-e2e",
            "category": "behavioral",
            "note": "Shows better turn-taking this week.",
            "observed_at": "2026-03-12T09:00:00",
        },
    )
    assert observation.status_code == 201

    attendance = client.post(
        "/api/ingest/attendance",
        json={
            "child_id": "child-e2e",
            "attendance_date": "2026-03-12",
            "status": "present",
        },
    )
    assert attendance.status_code == 201

    pipeline = client.post(
        "/api/pipeline/run",
        json={
            "child_id": "child-e2e",
            "period_start": "2026-03-01",
            "period_end": "2026-03-31",
        },
    )
    assert pipeline.status_code == 201
    report_id = int(pipeline.json()["report_id"])

    preview = client.get(f"/api/reports/{report_id}/preview")
    assert preview.status_code == 200

    approve = client.post(
        f"/api/reports/{report_id}/approve",
        json={"approved_by": "teacher-e2e"},
    )
    assert approve.status_code == 200

    export = client.post(
        f"/api/reports/{report_id}/export",
        json={"export_format": "pdf"},
    )
    assert export.status_code == 201
    assert export.json()["path"].endswith(".pdf")
