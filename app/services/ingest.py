from app.db import get_connection
from app.schemas import AttendanceIn, ObservationIn


class IngestService:
    def __init__(self, db_path: str) -> None:
        self.db_path = db_path

    def create_observation(self, payload: ObservationIn) -> dict:
        with get_connection(self.db_path) as conn:
            cursor = conn.execute(
                """
                INSERT INTO observations (child_id, teacher_id, category, note, observed_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    payload.child_id,
                    payload.teacher_id,
                    payload.category,
                    payload.note,
                    payload.observed_at,
                ),
            )
        return {"id": cursor.lastrowid, "type": "observation"}

    def create_attendance(self, payload: AttendanceIn) -> dict:
        with get_connection(self.db_path) as conn:
            cursor = conn.execute(
                """
                INSERT INTO attendance (child_id, attendance_date, status)
                VALUES (?, ?, ?)
                """,
                (
                    payload.child_id,
                    payload.attendance_date,
                    payload.status,
                ),
            )
        return {"id": cursor.lastrowid, "type": "attendance"}
