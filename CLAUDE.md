# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

KinderConnect — a platform for connecting kindergarten stakeholders (parents, teachers, and educational institutions). The project is in early initialization; no source code has been added yet.

## Development Setup

This section should be updated once the tech stack is established (e.g., `npm install`, `composer install`, environment variables needed, etc.).

## Architecture

KinderConnect uses a lightweight multi-agent pipeline to generate child progress reports for parents.

**Hardware constraint:** Must run on a low-spec refurbished Windows 10 PC (limited RAM, CPU-only, no GPU). Designed for TzuChi kindergarten — an NGO serving B40 families.

### Data Input Layer
- Teachers enter notes, observations, and activity logs into **SQLite** (local, zero-cost, no server needed)
- Attendance and performance data stored securely on-device

### Foundry Local Agents (CPU-only, small models)
- **Teacher Agent** — ingests raw notes and classroom data
- **Planner Agent** — structures data into categories: academic, social, emotional, behavioral
- **Parent Agent** — converts structured data into clear, supportive language for parents
- Models: prefer CPU-friendly small LLMs (e.g., Microsoft Phi-3-mini, Mistral 7B Q4 via Ollama) — no GPU required

### Processing & Reasoning
- Agents collaborate to produce consistent, personalized reports
- Built-in safety checks: no PII leakage, sensitive data masked
- Sequential agent pipeline (not parallel) to minimize peak RAM usage

### Output Layer
- Generates individualized **PDF / HTML / DOCX** reports per child
- Teacher dashboard for preview before sending
- Parents receive simplified summaries (e.g., "Ali is improving in group play and enjoys art activities")
- Reads and embeds sorted images produced by **KinderSort** (github.com/lerlerchan/KinderSort) — KinderSort pre-organizes child photos before KinderConnect ingests them into reports

### Optional Azure Integration (cloud-optional, not required for core operation)
- **Azure AI Search** — index past reports for retrieval
- **Azure Functions** — automate scheduled report generation
- **App Service** — host a simple web interface for teachers

## Hackathon Submission

KinderConnect is being developed as a hackathon entry. Prize money, if won, will be donated to the **TzuChi Education Fund**.

### Submission Requirements
- **Live Prototype / MVP URL** — a working deployed instance
- **GitHub Link** — public repo with code, README, deployment files, and testing instructions
- **YouTube Pitch Video (4 min)** — covers: problem, solution, features, and judging criteria
- **Solution Architecture** *(optional)* — technical components, technologies used, scalability
- **Demo Link** *(optional)* — live environment URL

### Judging Criteria
| Criterion | Weight |
|---|---|
| Technical Merit | 35% |
| Feasibility | 25% |
| Innovation & Creativity | 20% |
| Potential Impact | 10% |
| Pitch Quality | 5% |
| Check-In Submission | 5% |

> Prioritize **technical merit** and **feasibility** — together they account for 60% of the score. Architecture decisions should be justifiable and implementable within the hackathon timeline.

### Available Azure Resources
> **Note:** Azure for Students credits are currently exhausted and will renew next year. Azure features are blocked until then — all core functionality must work without cloud resources.

- Azure AI Tools (code-first, automated ML, visual ML)
- Pre-built Models: computer vision, NLP, speech, decision APIs
- Azure Open Datasets: weather, safety, satellite imagery, socioeconomic data
- Cognitive Services: OCR, object detection, audio transcription, NLP, recommendations, TTS
- Azure for Students: free cloud credits *(unavailable until next year)*
