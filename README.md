# KinderConnect MVP (Local-First)

KinderConnect is a local-first progress reporting system for kindergarten stakeholders. This MVP is designed for low-spec Windows 10 hardware (CPU-only, limited RAM, no GPU).

## Runtime Priorities

1. Foundry Local (primary)
2. Ollama (fallback)

## Phase 1 Scope

- Python FastAPI backend
- Local SQLite database
- Ingestion APIs for observations and attendance
- Simple browser dashboard (`/`)

## Phase 2 Additions

- Sequential report pipeline endpoint: `POST /api/pipeline/run`
- Pipeline contracts: `teacher -> planner -> parent`
- Runtime routing: Foundry Local first, Ollama fallback

## KinderSort Integration (Current)

- Asset ingestion endpoint: `POST /api/assets/ingest`
- Accepts absolute `source_dir` path from KinderSort output
- Indexes image files (`.jpg`, `.jpeg`, `.png`, `.webp`) into local SQLite

## Safety + Reporting Gates (Current)

- PII masking is applied before pipeline prompts (email/phone redaction)
- Report approval required before export
- Reporting endpoints:
  - `GET /api/reports/{id}/preview`
  - `POST /api/reports/{id}/approve`
  - `POST /api/reports/{id}/export` (`pdf` or `docx`)

## Quick Start

```powershell
.\scripts\setup.ps1
.\scripts\run.ps1
```

Open `http://127.0.0.1:8000`.

## Test

```powershell
.\scripts\test.ps1
```

This includes:
- automated unit tests (services/API behavior)
- system test (end-to-end local workflow)

## Phase 7 Release Readiness

- Windows scripts:
  - `.\scripts\setup.ps1` (venv + dependencies)
  - `.\scripts\run.ps1` (start local app)
  - `.\scripts\test.ps1` (run full test suite)
  - `.\scripts\package.ps1` (build zip package)
- CI workflow:
  - `.github\workflows\ci.yml` runs tests on pushes and pull requests

## Demo Checklist

- Run `.\scripts\setup.ps1`
- Start app with `.\scripts\run.ps1`
- Ingest one observation and one attendance record
- Run pipeline via `POST /api/pipeline/run`
- Approve report via `POST /api/reports/{id}/approve`
- Export report via `POST /api/reports/{id}/export`
- Validate tests with `.\scripts\test.ps1`
