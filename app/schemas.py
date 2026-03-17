from typing import Literal

from pydantic import BaseModel, Field


class ObservationIn(BaseModel):
    child_id: str = Field(min_length=1, max_length=64)
    teacher_id: str = Field(min_length=1, max_length=64)
    category: Literal["academic", "social", "emotional", "behavioral", "general"] = "general"
    note: str = Field(min_length=1, max_length=2000)
    observed_at: str = Field(
        min_length=10,
        max_length=32,
        description="ISO-like datetime string, e.g. 2026-03-17T09:00:00",
    )


class AttendanceIn(BaseModel):
    child_id: str = Field(min_length=1, max_length=64)
    attendance_date: str = Field(min_length=10, max_length=10, description="YYYY-MM-DD")
    status: Literal["present", "absent", "late", "excused"]


class PipelineRunIn(BaseModel):
    child_id: str = Field(min_length=1, max_length=64)
    period_start: str = Field(min_length=10, max_length=10, description="YYYY-MM-DD")
    period_end: str = Field(min_length=10, max_length=10, description="YYYY-MM-DD")


class AssetIngestIn(BaseModel):
    child_id: str = Field(min_length=1, max_length=64)
    source_dir: str = Field(min_length=1, max_length=500, description="Absolute path to KinderSort output folder")


class ReportApproveIn(BaseModel):
    approved_by: str = Field(min_length=1, max_length=64)


class ReportExportIn(BaseModel):
    export_format: Literal["pdf", "docx"]
