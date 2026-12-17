
# KubePilot AI — Intelligent Kubernetes Upgrade Readiness Platform

\<p align="center">   \<strong>Know the risks before you upgrade.\</strong>   \<br />   An AI-powered Kubernetes upgrade readiness and compatibility assessment platform with a real-time web dashboard.   \<br />\<br />   \<a href="[https://github.com/sakeenabi03/Kubepilot-AI](https://github.com/sakeenabi03/Kubepilot-AI)">     \<img src="[https://img.shields.io/badge/GitHub-KubePilot%20AI-181717?style=for-the-badge&logo=github](https://img.shields.io/badge/GitHub-KubePilot%20AI-181717?style=for-the-badge\&logo=github)" alt="GitHub" />   \</a>   \<img src="[https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge\&logo=python\&logoColor=white)" alt="Python" />   \<img src="[https://img.shields.io/badge/FastAPI-Backend-009688?style=for-the-badge&logo=fastapi&logoColor=white](https://img.shields.io/badge/FastAPI-Backend-009688?style=for-the-badge\&logo=fastapi\&logoColor=white)" alt="FastAPI" />   \<img src="[https://img.shields.io/badge/Kubernetes-Integration-326CE5?style=for-the-badge&logo=kubernetes&logoColor=white](https://img.shields.io/badge/Kubernetes-Integration-326CE5?style=for-the-badge\&logo=kubernetes\&logoColor=white)" alt="Kubernetes" />   \<img src="[https://img.shields.io/badge/AI-Google%20Gemini-8E75B2?style=for-the-badge&logo=googlegemini&logoColor=white](https://img.shields.io/badge/AI-Google%20Gemini-8E75B2?style=for-the-badge\&logo=googlegemini\&logoColor=white)" alt="Google Gemini" /> \</p>

---

## Overview

Kubernetes upgrades are essential for maintaining security, performance, and access to the latest platform capabilities. However, upgrading a production cluster without understanding its existing workloads, APIs, controllers, and infrastructure dependencies can introduce significant operational risks.

**KubePilot AI** is an AI-powered Kubernetes upgrade readiness assessment platform that helps engineers understand these risks before initiating an upgrade.

It connects to a live Kubernetes cluster, collects real cluster information through `kubectl`, and performs a comprehensive **17-step compatibility and risk assessment** using Google Gemini.

Unlike traditional command-line assessment tools, KubePilot AI provides an interactive web dashboard where engineers can monitor assessment progress, inspect individual checks, investigate failures, rerun unsuccessful steps, and review a consolidated upgrade readiness report.

The platform combines deterministic Python-based scoring with AI-driven technical analysis to produce actionable insights into Kubernetes upgrade feasibility.

> **The goal:** Transform Kubernetes upgrade planning from a manual, time-consuming investigation into an intelligent, transparent, and data-driven assessment process.

## Key Highlights

| Capability                      | Description                                                                            |
| ------------------------------- | -------------------------------------------------------------------------------------- |
| Live Cluster Discovery       | Collects actual Kubernetes cluster information using kubectl.                          |
| AI-Powered Analysis          | Uses Google Gemini to analyze compatibility issues and upgrade risks.                  |
| 17-Step Assessment           | Performs a comprehensive review across 17 assessment areas.                            |
| Interactive Web Dashboard    | Monitor and manage assessments through a browser-based interface.                      |
| Real-Time Progress            | Streams individual assessment updates through WebSockets.                              |
| Individual Step Re-execution | Rerun failed assessment steps without restarting the entire assessment.                |
| Failure Isolation           | An unsuccessful command does not prevent the remaining checks from executing.          |
| Deterministic Scoring        | Calculates readiness and confidence scores using Python-based logic.                   |
| Automated Reporting          | Generates detailed Markdown reports for every assessment.                              |
| Read-Only Cluster Inspection | Uses read-only Kubernetes inspection commands rather than modifying cluster resources. |

---

## Application Preview

KubePilot AI provides a centralized interface for configuring, monitoring, and reviewing Kubernetes upgrade assessments.

### 1. Assessment Configuration & Live Progress

Configure the source and target Kubernetes versions and monitor the initial assessment steps.



### 2. Assessment Execution & Failure Isolation

Monitor the remaining assessment steps, inspect command execution results, and rerun individual failed checks.



### 3. Final Assessment & Readiness Report

Review the final upgrade decision, readiness score, confidence score, risk findings, and detailed AI-generated assessment report.



### 🎬 Working Demo

See KubePilot AI in action:

[▶ Watch the complete application demo](docs/demo.mp4)

---

## How It Works

KubePilot AI follows a structured assessment workflow that combines live Kubernetes data collection, AI-driven compatibility analysis, deterministic scoring, and automated report generation.

```mermaid
flowchart TD
    A["Web Dashboard"] --> B["Configure Upgrade"]
    B --> C["FastAPI Backend"]
    C --> D["Assessment Runner"]

    D --> E["Kubernetes Cluster"]
    D --> F["Google Gemini"]

    E --> G["Live Cluster Data"]
    G --> F

    F --> H["17-Step Assessment"]
    H --> I["Assessment Results"]

    I --> J["Deterministic Scoring"]
    I --> K["Markdown Report Generator"]

    J --> L["Final Upgrade Readiness"]
    K --> L

    L --> M["Dashboard Results"]

    C -.-> N["WebSocket Progress Updates"]
    N -.-> A
```

### Assessment Workflow

1. **Configure:** Enter the current Kubernetes version and the desired target version.
2. **Discover:** Connect to the selected Kubernetes cluster using the configured kubeconfig.
3. **Collect:** Execute read-only Kubernetes commands to gather cluster state and component information.
4. **Analyze:** Send collected information to Google Gemini for compatibility and upgrade-risk analysis.
5. **Monitor:** Stream assessment progress to the frontend using WebSockets.
6. **Recover:** Isolate failed checks and allow individual steps to be rerun.
7. **Evaluate:** Calculate deterministic readiness and confidence scores.
8. **Generate:** Assemble a comprehensive Markdown assessment report.
9. **Review:** Display the final assessment and recommendations in the dashboard.

---

## The 17-Step Kubernetes Upgrade Assessment

KubePilot AI performs a structured 17-step assessment to identify potential compatibility issues and upgrade-related risks.

Each step focuses on a specific area of the Kubernetes environment.

| #  | Assessment Area          | What It Evaluates                                                                            |
| -- | ------------------------ | -------------------------------------------------------------------------------------------- |
| 01 | Cluster Information      | Kubernetes version, nodes, operating system, container runtime, and cluster configuration.   |
| 02 | Workload Inventory       | Deployments, StatefulSets, DaemonSets, Jobs, CronJobs, and workload health.                  |
| 03 | CRD Discovery            | Installed Custom Resource Definitions and their API versions.                                |
| 04 | Controller Detection     | Kubernetes controllers, operators, add-ons, and component versions.                          |
| 05 | Release Note Analysis    | Important changes, breaking changes, and upgrade considerations between Kubernetes versions. |
| 06 | Removed API Analysis     | Kubernetes APIs removed in the proposed upgrade path.                                        |
| 07 | Deprecated API Analysis  | Deprecated APIs that may affect existing applications and manifests.                         |
| 08 | CRD Compatibility        | CRD schemas, version compatibility, storage versions, and conversion considerations.         |
| 09 | Controller Compatibility | Compatibility of installed controllers and operators with the target version.                |
| 10 | Admission Webhooks       | Webhook configurations, API compatibility, TLS, and failure policies.                        |
| 11 | Networking               | CNI, CoreDNS, kube-proxy, ingress, and network-related considerations.                       |
| 12 | Storage                  | StorageClasses, persistent volumes, CSI drivers, and storage compatibility.                  |
| 13 | Security                 | Pod Security Admission, RBAC, privileged workloads, and security-related changes.            |
| 14 | Runtime Compatibility    | Container runtime, CRI compatibility, operating system, and kernel considerations.           |
| 15 | Resource Pressure        | CPU and memory availability, resource utilisation, and potential workload disruption.        |
| 16 | Upgrade Simulation       | Consolidated evaluation of component compatibility and potential upgrade failure scenarios.  |
| 17 | Final Assessment         | Overall upgrade readiness, confidence, risk analysis, and executive summary.                 |

### Assessment Output

The final assessment consolidates the findings into:

- Upgrade readiness decision.
- Readiness score.
- Assessment confidence score.
- Identified compatibility issues.
- Risk analysis and potential failure scenarios.
- Recommended actions before upgrading.
- Detailed technical explanations.
- Executive summary.

---

## Core Features

### 1. Live Kubernetes Cluster Integration

KubePilot AI connects to an existing Kubernetes environment through the user's kubeconfig.

It collects real cluster information using `kubectl` commands rather than relying entirely on manually supplied configuration.

This enables the assessment to evaluate the actual state of the cluster.

### 2. AI-Powered Compatibility Analysis

Google Gemini analyzes the collected Kubernetes information to identify potential incompatibilities, deprecated APIs, breaking changes, and upgrade-related risks.

The AI analysis follows structured prompts designed to reduce unsupported assumptions.

When information is missing or a command fails, the assessment can report unknown or error conditions instead of treating unavailable information as verified facts.

### 3. Real-Time Web Dashboard

The application provides a browser-based interface for managing Kubernetes upgrade assessments.

Users can:

- Configure source and target Kubernetes versions.
- Start an assessment.
- Monitor individual assessment steps.
- View command execution information.
- Inspect successful and failed checks.
- Review final readiness and confidence scores.
- Read the generated assessment report.

### 4. Real-Time Assessment Monitoring

Assessment progress is streamed from the FastAPI backend to the frontend through WebSockets.

Each assessment step displays its execution status, allowing users to understand what the system is currently checking.

### 5. Failure Isolation & Individual Step Re-execution

A failed Kubernetes command should not invalidate the entire assessment.

KubePilot AI isolates failures at the individual step level.

For example, if a metrics-related command fails because the Metrics API is unavailable:

- The affected step is marked as failed.
- The exact command error is captured.
- The remaining assessment steps continue.
- Users can rerun the failed step using the dashboard.

This avoids unnecessary full assessment restarts.

### 6. Deterministic Readiness & Confidence Scoring

KubePilot AI separates scoring calculations from LLM-generated recommendations.

Python-based scoring logic evaluates assessment findings and calculates the readiness score, while confidence reflects the completeness of the assessment.

This helps ensure that scores are consistent across repeated assessments with equivalent findings and execution results.

### 7. Automated Markdown Reports

Every completed assessment generates a Markdown report containing the assessment findings and final results.

Reports are saved locally and can be used for technical review, documentation, and upgrade planning.

---

## Using KubePilot AI

### Step 1: Configure the Assessment

Open the web dashboard and provide:

- **Source Version:** Your current Kubernetes version.
- **Target Version:** The Kubernetes version you want to evaluate upgrading to.
- **Kubeconfig:** Optionally provide a custom kubeconfig path if you are not using the default configuration.

### Step 2: Start the Assessment

Click the Start Assessment button.

The backend connects to the Kubernetes cluster and begins collecting information.

### Step 3: Monitor the 17 Assessment Steps

Watch the assessment progress directly from the dashboard.

Each step provides information about its execution, including the relevant `kubectl` command and its current status.

### Step 4: Investigate Failed Steps

If an individual check fails:

- Inspect the error displayed on the corresponding step.
- Understand which command failed.
- Use the Re-run this step action to execute that check again.

The remaining assessment steps can continue independently.

### Step 5: Review the Final Results

Once the assessment is complete, review:

- Overall upgrade decision.
- Readiness score.
- Confidence score.
- Identified risks.
- Compatibility findings.
- AI-generated technical recommendations.
- Detailed Markdown assessment report.

---

## API Reference

KubePilot AI exposes REST endpoints through FastAPI and uses WebSockets for real-time assessment updates.

### Available Endpoints

| Method | Endpoint         | Description                                                                                            |
| ------ | ---------------- | ------------------------------------------------------------------------------------------------------ |
| GET    | `/api/steps`     | Retrieves the 17 assessment steps and their associated command information.                            |
| POST   | `/api/assess`    | Initiates a Kubernetes upgrade assessment.                                                             |


### Retrieve Assessment Steps

```bash
curl http://localhost:8000/api/steps
```

### Start an Assessment

```bash
curl -X POST http://localhost:8000/api/assess \
  -H "Content-Type: application/json" \
  -d '{"source":"1.36","target":"1.37"}'
```

### WebSocket Progress

```text
/ws/progress
```

The frontend uses the WebSocket connection to receive assessment progress events from the backend.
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
| `GEMINI_API_KEY` | Yes | — | API key from [Google AI Studio](https://aistudio.google.com/apikey) |
| `GEMINI_BASE_URL` | No | `https://generativelanguage.googleapis.com/v1beta/openai/` | OpenAI-compatible Gemini endpoint (keep trailing `/`) |
| `GEMINI_MODEL` | No | `gemini-3.5-flash-lite` | Model ID |
| `GEMINI_MAX_TOKENS` | No | `4096` | Max response tokens per call |
| `GEMINI_TEMPERATURE` | No | `0.2` | Sampling temperature |

---

## Understanding Assessment Scores

KubePilot AI uses separate calculations for assessment confidence and upgrade readiness.

### 1. Confidence Score

The confidence score represents the percentage of successfully completed assessment steps.

**Formula:**

```python
confidence_score = round(
    (successful_steps / total_steps) * 100
)
```

For example:

If 16 out of 17 steps complete successfully:

```text
Confidence Score = (16 / 17) × 100

Confidence Score ≈ 94%
```

A lower confidence score indicates that some assessment information could not be collected or verified.

### 2. Readiness Score

The readiness score starts at 100 and applies penalties for identified findings.

Penalties are deduplicated across the report.

| Finding                                           | Penalty |
| ------------------------------------------------- | ------: |
| Degraded workloads                                |     -15 |
| CrashLoopBackOff                                  |     -15 |
| Source version mismatch                           |     -10 |
| Missing Pod Security Admission labels             |     -10 |
| Deprecated `v1beta1` in admission review versions |      -5 |

**Formula:**

```text
Readiness Score = 100 - Total Applicable Penalties
```

The score is bounded by the application's scoring implementation.

### 3. Upgrade Decision

The readiness score determines the final assessment classification.

| Readiness Score | Decision        | Interpretation                                                   |
| --------------- | --------------- | ---------------------------------------------------------------- |
| 90–100          | APPROVED        | No significant readiness issues identified by the scoring rules. |
| 70–89           | CONDITIONAL     | Remediation or further investigation is recommended.             |
| Below 70        | NOT RECOMMENDED | Significant readiness concerns exist.                            |

> **Note:** An APPROVED assessment is not a guarantee of a successful upgrade. Engineers should review all findings, verify external component compatibility, and perform appropriate testing before proceeding.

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
---

## References

- [Kubernetes Official Documentation](https://kubernetes.io/docs/)
- [Kubernetes Upgrade Documentation](https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/kubeadm-upgrade/)
- [Kubernetes API Deprecation Guide](https://kubernetes.io/docs/reference/using-api/deprecation-guide/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Google AI Studio](https://aistudio.google.com/)

---

## Author

**Sakeena Bi**

GitHub: [@sakeenabi03](https://github.com/sakeenabi03)

Project: [KubePilot AI](https://github.com/sakeenabi03/Kubepilot-AI)

---

\<p align="center">
&#x20; \<strong>🚀 KubePilot AI\</strong>
&#x20; \<br />
&#x20; Making Kubernetes upgrades more predictable, transparent, and intelligent.
&#x20; \<br />\<br />
&#x20; \<i>Assess first. Understand the risks. Upgrade with confidence.\</i>
\</p>
