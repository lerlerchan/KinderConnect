from pathlib import Path

from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app


def _client(tmp_path: Path) -> TestClient:
    db_path = tmp_path / "assets.db"
    settings = Settings(db_path=str(db_path), model_runtime_priority=["foundry_local", "ollama"])
    return TestClient(create_app(settings))


def test_ingest_kindersort_assets(tmp_path: Path) -> None:
    source_dir = tmp_path / "kindersort-output"
    source_dir.mkdir(parents=True, exist_ok=True)
    (source_dir / "photo1.jpg").write_text("fake image", encoding="utf-8")
    (source_dir / "note.txt").write_text("not an image", encoding="utf-8")

    client = _client(tmp_path)
    response = client.post(
        "/api/assets/ingest",
        json={"child_id": "child-1", "source_dir": str(source_dir.resolve())},
    )
    assert response.status_code == 201
    payload = response.json()
    assert payload["source"] == "kindersort"
    assert payload["imported_count"] == 1
