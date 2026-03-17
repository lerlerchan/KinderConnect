from pathlib import Path

from app.db import get_connection


class AssetIngestService:
    def __init__(self, db_path: str) -> None:
        self.db_path = db_path

    def import_kindersort_folder(self, child_id: str, source_dir: str) -> dict:
        folder = Path(source_dir)
        if not folder.is_absolute():
            raise ValueError("source_dir must be an absolute path.")
        if not folder.exists() or not folder.is_dir():
            raise ValueError("source_dir must point to an existing directory.")

        allowed_ext = {".jpg", ".jpeg", ".png", ".webp"}
        image_files = [p for p in folder.iterdir() if p.is_file() and p.suffix.lower() in allowed_ext]

        inserted = 0
        with get_connection(self.db_path) as conn:
            for image in image_files:
                conn.execute(
                    """
                    INSERT INTO assets (child_id, source, original_path, file_name)
                    VALUES (?, 'kindersort', ?, ?)
                    """,
                    (child_id, str(image), image.name),
                )
                inserted += 1
            conn.execute(
                """
                INSERT INTO audit_logs (actor_id, action, entity_type, entity_id)
                VALUES ('system', 'kindersort_assets_imported', 'child', ?)
                """,
                (child_id,),
            )
        return {"child_id": child_id, "source": "kindersort", "imported_count": inserted}
