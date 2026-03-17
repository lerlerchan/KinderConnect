import sqlite3
from pathlib import Path

from app.db import get_connection
from app.pipeline_contracts import PIPELINE_CONTRACTS, StageContract
from app.services.model_adapter import ModelAdapter
from app.services.safety import SafetyGuard


class PipelineOrchestrator:
    def __init__(self, db_path: str, model_adapter: ModelAdapter, safety_guard: SafetyGuard) -> None:
        self.db_path = db_path
        self.model_adapter = model_adapter
        self.safety_guard = safety_guard

    def run(self, child_id: str, period_start: str, period_end: str) -> dict:
        run_id = self._create_run(child_id, period_start, period_end)
        self._set_run_status(run_id, "in_progress")
        try:
            context = self._load_context(child_id, period_start, period_end)
            stage_outputs: list[dict] = []
            previous_output = ""
            runtime_used = ""
            for contract in PIPELINE_CONTRACTS:
                prompt = self._build_prompt(contract, context, previous_output)
                result = self.model_adapter.generate(
                    prompt=prompt,
                    stage_name=contract.name,
                    max_response_chars=contract.max_response_chars,
                )
                self.safety_guard.validate_output(result.text)
                stage_outputs.append(
                    {
                        "stage": contract.name,
                        "runtime": result.runtime,
                        "output": result.text,
                    }
                )
                previous_output = result.text
                runtime_used = result.runtime

            report_path = self._write_html_report(child_id, period_start, period_end, stage_outputs)
            report_id = self._create_report(child_id, period_start, period_end, report_path)
            self._set_run_status(run_id, "done", runtime_used=runtime_used)
            return {
                "run_id": run_id,
                "report_id": report_id,
                "status": "done",
                "runtime_used": runtime_used,
                "stages": [s["stage"] for s in stage_outputs],
            }
        except (sqlite3.DatabaseError, RuntimeError, ValueError, OSError):
            self._set_run_status(run_id, "failed")
            raise

    def _create_run(self, child_id: str, period_start: str, period_end: str) -> int:
        with get_connection(self.db_path) as conn:
            cursor = conn.execute(
                """
                INSERT INTO pipeline_runs (child_id, period_start, period_end, status)
                VALUES (?, ?, ?, 'pending')
                """,
                (child_id, period_start, period_end),
            )
            return int(cursor.lastrowid)

    def _set_run_status(self, run_id: int, status: str, runtime_used: str | None = None) -> None:
        with get_connection(self.db_path) as conn:
            conn.execute(
                """
                UPDATE pipeline_runs
                SET status = ?, runtime_used = COALESCE(?, runtime_used)
                WHERE id = ?
                """,
                (status, runtime_used, run_id),
            )

    def _load_context(self, child_id: str, period_start: str, period_end: str) -> dict:
        with get_connection(self.db_path) as conn:
            notes = conn.execute(
                """
                SELECT category, note, observed_at
                FROM observations
                WHERE child_id = ? AND date(observed_at) BETWEEN ? AND ?
                ORDER BY observed_at
                LIMIT 50
                """,
                (child_id, period_start, period_end),
            ).fetchall()
            attendance = conn.execute(
                """
                SELECT attendance_date, status
                FROM attendance
                WHERE child_id = ? AND attendance_date BETWEEN ? AND ?
                ORDER BY attendance_date
                LIMIT 50
                """,
                (child_id, period_start, period_end),
            ).fetchall()

        return {
            "notes": [dict(row) for row in notes],
            "attendance": [dict(row) for row in attendance],
        }

    def _build_prompt(self, contract: StageContract, context: dict, previous_output: str) -> str:
        note_lines = [
            f"- {item['observed_at']} [{item['category']}] {item['note']}"
            for item in context["notes"]
        ]
        attendance_lines = [
            f"- {item['attendance_date']}: {item['status']}"
            for item in context["attendance"]
        ]
        prompt = (
            f"Stage: {contract.name}\n"
            f"Notes:\n{chr(10).join(note_lines) if note_lines else '- none'}\n"
            f"Attendance:\n{chr(10).join(attendance_lines) if attendance_lines else '- none'}\n"
            f"Previous stage output:\n{previous_output or '- none'}"
        )
        masked = self.safety_guard.mask_pii(prompt)
        return masked[: contract.max_prompt_chars]

    def _write_html_report(
        self, child_id: str, period_start: str, period_end: str, stage_outputs: list[dict]
    ) -> str:
        reports_dir = Path(self.db_path).resolve().parent / "reports"
        reports_dir.mkdir(parents=True, exist_ok=True)
        filename = f"{child_id}_{period_start}_{period_end}.html"
        report_path = reports_dir / filename
        sections = "\n".join(
            f"<h2>{entry['stage'].title()} Stage</h2><p>{entry['output']}</p>"
            for entry in stage_outputs
        )
        html = (
            "<!DOCTYPE html><html><body>"
            f"<h1>KinderConnect Report: {child_id}</h1>"
            f"<p>Period: {period_start} to {period_end}</p>"
            f"{sections}"
            "</body></html>"
        )
        report_path.write_text(html, encoding="utf-8")
        return str(report_path)

    def _create_report(self, child_id: str, period_start: str, period_end: str, path: str) -> int:
        with get_connection(self.db_path) as conn:
            cursor = conn.execute(
                """
                INSERT INTO reports (child_id, period_start, period_end, format, path)
                VALUES (?, ?, ?, 'html', ?)
                """,
                (child_id, period_start, period_end, path),
            )
            conn.execute(
                """
                INSERT INTO audit_logs (actor_id, action, entity_type, entity_id)
                VALUES ('system', 'pipeline_report_generated', 'report', ?)
                """,
                (str(cursor.lastrowid),),
            )
            return int(cursor.lastrowid)
