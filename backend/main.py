"""FastAPI app — REST + WebSocket + static frontend serving."""
import asyncio
import uuid
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from .schemas import AssessRequest, RerunRequest
from .runner import AssessmentRunner
from .agent.assessment_steps import STEP_META

load_dotenv(Path(__file__).resolve().parent.parent / ".env.gemini")

app = FastAPI(title="K8s Upgrade Assessment Web")

jobs: dict[str, dict] = {}
FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"


@app.get("/api/steps")
async def list_steps():
    """Expose what each step checks + which kubectl command it runs."""
    return {
        str(k): {
            "title": v["title"],
            "checks": v["checks"],
            "kubectl": v["kubectl"],
        }
        for k, v in STEP_META.items()
    }


@app.post("/api/assess")
async def start_assessment(req: AssessRequest):
    job_id = str(uuid.uuid4())[:8]
    jobs[job_id] = {
        "status": "running",
        "events": [],
        "report": None,
        "report_filename": None,
        "scores": None,
        "error": None,
        "source": req.source,
        "target": req.target,
        "kubeconfig": req.kubeconfig,
    }
    asyncio.create_task(_run_job(job_id, req))
    return {"job_id": job_id}


async def _run_job(job_id: str, req: AssessRequest, steps: list[int] | None = None):
    runner = AssessmentRunner(req.source, req.target, req.kubeconfig)

    async def on_progress(event):
        jobs[job_id]["events"].append(event.__dict__)

    runner.set_progress_callback(on_progress)
    try:
        await runner.run_step_by_step(steps=steps)
        jobs[job_id]["status"] = "done"
        jobs[job_id]["report"] = runner.final_report
        jobs[job_id]["report_filename"] = runner.report_filename
        jobs[job_id]["scores"] = runner.scores
    except Exception as e:
        jobs[job_id]["status"] = "failed"
        jobs[job_id]["error"] = str(e)


@app.post("/api/job/{job_id}/rerun/{step}")
async def rerun_step(job_id: str, step: int):
    """Re-run a single failed step within an existing job."""
    if job_id not in jobs:
        return {"error": "job not found"}
    job = jobs[job_id]
    new_job_id = f"{job_id}-s{step}"
    jobs[new_job_id] = {
        "status": "running",
        "events": [],
        "report": job["report"],
        "report_filename": job["report_filename"],
        "scores": job["scores"],
        "error": None,
        "source": job["source"],
        "target": job["target"],
        "kubeconfig": job["kubeconfig"],
    }
    req = AssessRequest(
        source=job["source"],
        target=job["target"],
        kubeconfig=job["kubeconfig"],
    )
    asyncio.create_task(_run_job(new_job_id, req, steps=[step]))
    return {"job_id": new_job_id}


@app.get("/api/job/{job_id}")
async def get_job(job_id: str):
    if job_id not in jobs:
        return {"error": "job not found"}
    return jobs[job_id]


@app.websocket("/ws/progress/{job_id}")
async def ws_progress(ws: WebSocket, job_id: str):
    await ws.accept()
    try:
        while True:
            job = jobs.get(job_id)
            if not job:
                await ws.send_json({"error": "job not found"})
                break
            await ws.send_json(job)
            if job["status"] in ("done", "failed"):
                break
            await asyncio.sleep(0.5)
    except WebSocketDisconnect:
        pass


if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


@app.get("/")
async def index():
    return FileResponse(str(FRONTEND_DIR / "index.html"))