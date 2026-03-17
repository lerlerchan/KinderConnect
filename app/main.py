from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

from app.config import Settings, get_settings
from app.db import init_db
from app.schemas import (
    AssetIngestIn,
    AttendanceIn,
    ObservationIn,
    PipelineRunIn,
    ReportApproveIn,
    ReportExportIn,
)
from app.services.assets import AssetIngestService
from app.services.ingest import IngestService
from app.services.model_adapter import ModelAdapter
from app.services.pipeline import PipelineOrchestrator
from app.services.reports import ReportService
from app.services.safety import SafetyGuard


def create_app(settings: Settings | None = None) -> FastAPI:
    resolved = settings or get_settings()
    init_db(resolved.db_path)
    asset_service = AssetIngestService(resolved.db_path)
    ingest_service = IngestService(resolved.db_path)
    model_adapter = ModelAdapter(resolved.model_runtime_priority)
    safety_guard = SafetyGuard()
    orchestrator = PipelineOrchestrator(resolved.db_path, model_adapter, safety_guard)
    report_service = ReportService(resolved.db_path)
    app = FastAPI(title="KinderConnect Local MVP")

    @app.get("/health")
    def health() -> dict:
        return {"status": "ok"}

    @app.get("/api/runtime")
    def runtime() -> dict:
        return {"priority": resolved.model_runtime_priority}

    @app.post("/api/ingest/observation", status_code=201)
    def ingest_observation(payload: ObservationIn) -> dict:
        return ingest_service.create_observation(payload)

    @app.post("/api/ingest/attendance", status_code=201)
    def ingest_attendance(payload: AttendanceIn) -> dict:
        return ingest_service.create_attendance(payload)

    @app.post("/api/pipeline/run", status_code=201)
    def run_pipeline(payload: PipelineRunIn) -> dict:
        try:
            return orchestrator.run(
                child_id=payload.child_id,
                period_start=payload.period_start,
                period_end=payload.period_end,
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        except RuntimeError as exc:
            raise HTTPException(status_code=500, detail=str(exc)) from exc

    @app.post("/api/assets/ingest", status_code=201)
    def ingest_assets(payload: AssetIngestIn) -> dict:
        try:
            return asset_service.import_kindersort_folder(
                child_id=payload.child_id,
                source_dir=payload.source_dir,
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.get("/api/reports/{report_id}/preview")
    def preview_report(report_id: int) -> FileResponse:
        try:
            path = report_service.get_preview_path(report_id)
            return FileResponse(path)
        except ValueError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    @app.post("/api/reports/{report_id}/approve", status_code=200)
    def approve_report(report_id: int, payload: ReportApproveIn) -> dict:
        try:
            return report_service.approve(report_id=report_id, approved_by=payload.approved_by)
        except ValueError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    @app.post("/api/reports/{report_id}/export", status_code=201)
    def export_report(report_id: int, payload: ReportExportIn) -> dict:
        try:
            return report_service.export(report_id=report_id, export_format=payload.export_format)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.get("/")
    def dashboard() -> FileResponse:
        dashboard_path = Path(__file__).resolve().parents[1] / "static" / "index.html"
        if not dashboard_path.exists():
            raise HTTPException(status_code=404, detail="Dashboard file not found.")
        return FileResponse(dashboard_path)

    return app
