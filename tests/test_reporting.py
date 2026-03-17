from pathlib import Path

from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app


def _client(tmp_path: Path) -> TestClient:
    db_path = tmp_path / "reporting.db"
    settings = Settings(db_path=str(db_path), model_runtime_priority=["foundry_local", "ollama"])
    return TestClient(create_app(settings))


def _create_report(client: TestClient) -> int:
    client.post(
        "/api/ingest/observation",
        json={
            "child_id": "child-1",
            "teacher_id": "teacher-1",
            "category": "social",
            "note": "Reach parent at mom@example.com, contact 0123456789 if needed.",
            "observed_at": "2026-03-11T10:00:00",
        },
    )
    run = client.post(
        "/api/pipeline/run",
        json={
            "child_id": "child-1",
            "period_start": "2026-03-01",
            "period_end": "2026-03-31",
        },
    )
    return int(run.json()["report_id"])


def test_report_export_requires_approval(tmp_path: Path) -> None:
    client = _client(tmp_path)
    report_id = _create_report(client)
    response = client.post(
        f"/api/reports/{report_id}/export",
        json={"export_format": "pdf"},
    )
    assert response.status_code == 400
    assert "must be approved" in response.json()["detail"]


def test_report_approve_and_export(tmp_path: Path) -> None:
    client = _client(tmp_path)
    report_id = _create_report(client)
    approve = client.post(
        f"/api/reports/{report_id}/approve",
        json={"approved_by": "teacher-1"},
    )
    assert approve.status_code == 200

    export = client.post(
        f"/api/reports/{report_id}/export",
        json={"export_format": "docx"},
    )
    assert export.status_code == 201
    payload = export.json()
    assert payload["format"] == "docx"
    assert payload["path"].endswith(".docx")
