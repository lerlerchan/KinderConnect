from pathlib import Path

from app.db import get_connection


class ReportService:
    def __init__(self, db_path: str) -> None:
        self.db_path = db_path

    def approve(self, report_id: int, approved_by: str) -> dict:
        with get_connection(self.db_path) as conn:
            report = conn.execute(
                "SELECT id FROM reports WHERE id = ?",
                (report_id,),
            ).fetchone()
            if report is None:
                raise ValueError("Report not found.")
            conn.execute(
                """
                UPDATE reports
                SET approved_by = ?, approved_at = datetime('now')
                WHERE id = ?
                """,
                (approved_by, report_id),
            )
            conn.execute(
                """
                INSERT INTO audit_logs (actor_id, action, entity_type, entity_id)
                VALUES (?, 'report_approved', 'report', ?)
                """,
                (approved_by, str(report_id)),
            )
        return {"report_id": report_id, "approved_by": approved_by, "status": "approved"}

    def get_preview_path(self, report_id: int) -> str:
        with get_connection(self.db_path) as conn:
            row = conn.execute(
                "SELECT path FROM reports WHERE id = ?",
                (report_id,),
            ).fetchone()
        if row is None:
            raise ValueError("Report not found.")
        path = Path(row["path"])
        if not path.exists():
            raise ValueError("Report file path does not exist.")
        return str(path)

    def export(self, report_id: int, export_format: str) -> dict:
        if export_format not in {"pdf", "docx"}:
            raise ValueError("export_format must be 'pdf' or 'docx'.")
        with get_connection(self.db_path) as conn:
            row = conn.execute(
                """
                SELECT id, child_id, period_start, period_end, path, approved_by, approved_at
                FROM reports
                WHERE id = ?
                """,
                (report_id,),
            ).fetchone()
            if row is None:
                raise ValueError("Report not found.")
            if row["approved_by"] is None:
                raise ValueError("Report must be approved before export.")

            source_path = Path(row["path"])
            if not source_path.exists():
                raise ValueError("Source report file does not exist.")

            export_path = source_path.with_suffix(f".{export_format}")
            content = source_path.read_text(encoding="utf-8")
            export_path.write_text(
                f"[{export_format.upper()} export placeholder]\n{content}",
                encoding="utf-8",
            )

            cursor = conn.execute(
                """
                INSERT INTO reports (child_id, period_start, period_end, format, path, approved_by, approved_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    row["child_id"],
                    row["period_start"],
                    row["period_end"],
                    export_format,
                    str(export_path),
                    row["approved_by"],
                    row["approved_at"],
                ),
            )
            export_id = int(cursor.lastrowid)
            conn.execute(
                """
                INSERT INTO audit_logs (actor_id, action, entity_type, entity_id)
                VALUES (?, 'report_exported', 'report', ?)
                """,
                (row["approved_by"], str(export_id)),
            )
        return {"report_id": export_id, "format": export_format, "path": str(export_path)}
