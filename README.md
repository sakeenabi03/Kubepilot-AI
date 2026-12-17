
# Kubepilot-AI

> **Interactive web dashboard for Kubernetes upgrade AI-feasibility assessments.**  
> Kubepilot-AI wraps a 17-step Senior Platform Engineer review agent with a FastAPI backend and real-time browser UI, turning raw `kubectl` cluster telemetry and Google Gemini analysis into a structured, actionable upgrade report.

---

## Screenshots

### 1. Assessment Configuration & Live Step Progress (Steps 1–8)

![Kubepilot-AI Progress Part 1](docs/screenshots/screenshot-1.png)

### 2. Remaining Assessment Steps & Failure Isolation (Steps 9–17)

![Kubepilot-AI Progress Part 2](docs/screenshots/screenshot-2.png)

### 3. Final Assessment Summary & Readiness Scores

![Kubepilot-AI Summary](docs/screenshots/screenshot-3.png)

### Demo Video

[Watch the full working demo](docs/demo.webm)

---

## Description

Upgrading a Kubernetes cluster without knowing what will break is risky.

**Kubepilot-AI** answers the question:

*"Can I safely upgrade this cluster from vX.Y to vX.Z?"*

It connects to your live cluster via `kubectl`, gathers real state across 17 domains (Nodes, Workloads, CRDs, Controllers, Webhooks, Networking, Storage, Security, Runtime, Resource Pressure, etc.), and feeds each step to **Google Gemini** under strict no-fabrication rules.

The result is a complete Markdown report with:

- **Deterministic Readiness Score**
- **Confidence Score**
- **Risk Matrix**
- **Failure Scenario Analysis**
- **Executive Summary**

All assessment progress is streamed live to your browser.

---

## Features

- **17-Step Exhaustive Review:** Covers Cluster Info, Workloads, CRDs, Controllers, Release Notes, Removed/Deprecated APIs, CRD & Controller Compatibility, Webhooks, Networking, Storage, Security, Runtime, and Resource Pressure.

- **Real-Time Browser UI:** WebSocket progress updates with individual step cards showing what is checked and the exact `kubectl` command being run.

- **Failure Isolation & Single-Step Re-run:** If a `kubectl` command fails (e.g., `metrics-server` missing for `kubectl top nodes`), only that step is marked `FAILED` with the exact error and a **Re-run this step** button. The assessment continues for the remaining steps.

- **Strict No-Hallucination Prompting:** System rules force the LLM to report `UNKNOWN` or `[ERROR]` rather than inventing cluster versions or component names when data is missing.

- **Deterministic Scoring:** Confidence is computed from actual step success rate; Readiness is computed by deduplicated finding penalties in Python, ensuring scores don't drift between runs.

- **Markdown Report Generation:** Renders tables, blockquotes, and code blocks cleanly in the browser via `marked`, and saves `.md` files to `reports/`.

---

## Architecture

```text
┌─────────────────────────────────────────────────────────────────────────┐
│                         Browser (Frontend)                              │
│   index.html · app.js · style.css · marked.js (Markdown rendering)      │
│   • Config bar (source, target, kubeconfig)                             │
│   • 17 live step cards (checks + kubectl + status + Re-run button)      │
│   • Results panel (Readiness / Confidence / Decision badges + Report)   │
└───────────────────┬─────────────────────────────────┬───────────────────┘
                    │ REST (/api/assess, /api/steps)  │ WebSocket (/ws/progress)
                    ▼                                 ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                       FastAPI Backend (main.py)                         │
│   • In-memory job store + single-step rerun endpoint                    │
│   • Serves static frontend + streams progress events                    │
└───────────────────────────────────┬─────────────────────────────────────┘
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                     AssessmentRunner (runner.py)                        │
│   • Orchestrates 17 steps sequentially                                  │
│   • Emits ProgressEvent per step (running/done/failed)                  │
│   • Computes deterministic Readiness/Confidence/Decision                │
│   • Patches report scores & saves Markdown to reports/                  │
└───────────────┬───────────────────────────────────┬─────────────────────┘
                ▼                                   ▼
┌───────────────────────────────┐   ┌─────────────────────────────────────┐
│      K8sMCPClient             │   │         GeminiClient                │
│  (mcp_k8s_client.py)          │   │      (gemini_client.py)             │
│  • Async/Sync kubectl exec    │   │  • OpenAI-compatible endpoint       │
│  • Windows fallback thread    │   │  • Retry on 429/503                 │
│  • Error capture ([ERROR rc=])│   │  • Streaming for Step 17            │
└───────────────┬───────────────┘   └──────────────────┬──────────────────┘
                ▼                                      ▼
┌───────────────────────────────┐   ┌─────────────────────────────────────┐
│   assessment_steps.py         │   │          prompts.py                 │
│  • STEP_META (17 steps)       │   │  • SYSTEM_PROMPT (strict rules)     │
│  • Reuses prior kubectl data  │   │  • STEP_PROMPTS[1..17]              │
│  • Multi-command steps        │   │    (incl. verified v1.37 notes)     │
└───────────────────────────────┘   └─────────────────────────────────────┘
                │
                ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                   report_generator.py                                   │
│   • Assembles Markdown · strips duplicate headings · failed blockquotes │
│   • Saves to reports/upgrade_<src>_to_<tgt>_<timestamp>.md              │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend API | Python 3.10+ (tested on 3.14), FastAPI, Uvicorn |
| Real-time UI | WebSockets, Vanilla JS, CSS Grid, marked.js |
| LLM | Google Gemini (gemini-3.5-flash-lite) via OpenAI-compatible endpoint |
| Cluster Access | kubectl subprocess (async with Windows sync fallback) |
| Report | Markdown + regex score extraction + deterministic Python scoring |

---

## Prerequisites

Before installing, make sure you have:

- Python 3.10+ (`python --version`)
- `kubectl` installed and on your PATH (`kubectl version --client`)
- A reachable Kubernetes cluster (`kubectl get nodes` must succeed)
- Google Gemini API Key (free tier from [Google AI Studio](https://aistudio.google.com/))
- (Optional for Step 15) `metrics-server` installed in your cluster so `kubectl top nodes` works. For kind/minikube, patch it with `--kubelet-insecure-tls` if appropriate for your local test environment.

---

## Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/sakeenabi03/Kubepilot-AI.git
cd Kubepilot-AI
```

### 2. Create and activate a virtual environment

**Windows (PowerShell):**

```powershell
python -m venv .venv
.venv\Scripts\activate
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Create the environment file

Create `.env.gemini` in the project root:(can refer .env.gemini.example)

```env
GEMINI_API_KEY=AIza-your-key-here
GEMINI_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/
GEMINI_MODEL=gemini-3.5-flash-lite
GEMINI_MAX_TOKENS=4096
GEMINI_TEMPERATURE=0.2
```

### 5. Ensure the reports directory exists

```bash
mkdir reports
```

### 6. Start the server

```bash
uvicorn backend.main:app --port 8000
```

**Note for Windows users:** Do not use `--reload` if you encounter `NotImplementedError` with async subprocesses, or ensure you are using the latest `mcp_k8s_client.py` with the sync fallback.

### 7. Open the dashboard

Go to:

```text
http://localhost:8000
```

---

## Usage

1. Enter your Source version (e.g., `1.36`) and Target version (e.g., `1.37`).

2. (Optional) Provide a custom path in Kubeconfig if not using `~/.kube/config`.

3. Click **Start Assessment**.

4. Watch all 17 steps run in real time:
   - Each card shows what the step checks and the exact `kubectl` command.
   - If a step fails (e.g., Metrics API unavailable), it turns red, displays the exact error, and provides a **Re-run this step** button.

5. View the Readiness Score, Confidence Score, and Decision badges, plus the rendered full Markdown report at the bottom.

### Report Output Location

Every completed assessment saves a Markdown file to:

```text
reports/upgrade_<source>_to_<target>_<YYYYMMDD_HHMMSS>.md
```

Example:

```text
reports/upgrade_1.36_to_1.37_20261217_121504.md
```

### CLI / API Quick Test

List what each step checks and which `kubectl` command it runs:

```bash
curl http://localhost:8000/api/steps
```

Trigger an assessment via REST:

```bash
curl -X POST http://localhost:8000/api/assess \
  -H "Content-Type: application/json" \
  -d '{"source":"1.36","target":"1.37"}'
```

---

## Configuration & Environment Variables

All credentials live in `.env.gemini` (which is gitignored). Never commit real API keys.

| Variable | Required | Default | Description |
|---|---|---|---|
| `GEMINI_API_KEY` | ✅ Yes | — | API key from [Google AI Studio](https://aistudio.google.com/apikey) |
| `GEMINI_BASE_URL` | No | `https://generativelanguage.googleapis.com/v1beta/openai/` | OpenAI-compatible Gemini endpoint (keep trailing `/`) |
| `GEMINI_MODEL` | No | `gemini-3.5-flash-lite` | Model ID |
| `GEMINI_MAX_TOKENS` | No | `4096` | Max response tokens per call |
| `GEMINI_TEMPERATURE` | No | `0.2` | Sampling temperature |

---

## How Scores Are Calculated

### Confidence Score

```python
round((successful_steps / total_steps) * 100)
```

Confidence reflects the percentage of successfully completed assessment steps.

### Readiness Score

Starts at 100 and applies deduplicated penalties across the full report:

| Finding | Penalty |
|---|---:|
| Degraded workloads (MinimumReplicasUnavailable / 0/1 ready / 0/2 ready) | -15 |
| CrashLoopBackOff | -15 |
| Version mismatch (source vs live cluster) | -10 |
| Missing Pod Security Admission (PSA) labels | -10 |
| Deprecated v1beta1 in admissionReviewVersions | -5 |

### Decision Thresholds

| Readiness Score | Decision |
|---|---|
| ≥ 90 | APPROVED |
| ≥ 70 | CONDITIONAL |
| < 70 | NOT RECOMMENDED |

---

## Contributing

Contributions, bug reports, and feature requests are welcome!

1. Fork the repository.
2. Create a feature branch:

   ```bash
   git checkout -b feature/my-feature
   ```

3. Commit your changes:

   ```bash
   git commit -m "feat: add my feature"
   ```

4. Push to the branch:

   ```bash
   git push origin feature/my-feature
   ```

5. Open a Pull Request.

**Please ensure any new kubectl commands remain read-only (`get`, `list`, `top`).**

---

## Project Structure

```text
Kubepilot-AI/
│
├── backend/
│   ├── __init__.py
│   ├── main.py
│   ├── runner.py
│   ├── schemas.py
│   └── agent/
│       ├── __init__.py
│       ├── assessment_steps.py
│       ├── gemini_client.py
│       ├── mcp_k8s_client.py
│       ├── prompts.py
│       └── report_generator.py
│
├── frontend/
│   ├── index.html
│   ├── app.js
│   └── style.css
│
├── docs/
│   ├── screenshots/
│   │   ├── screenshot-1.png
│   │   ├── screenshot-2.png
│   │   └── screenshot-3.png
│   └── demo.mp4
│
├── reports/
│   └── .gitkeep
│
├── .env.gemini.example
├── .gitignore
├── LICENSE
├── README.md
└── requirements.txt
```
