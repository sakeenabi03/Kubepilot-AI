"""AssessmentRunner — wraps the 17 steps and emits progress events."""
from dataclasses import dataclass
from pathlib import Path
import re
from typing import Awaitable, Callable

from .agent.mcp_k8s_client import K8sMCPClient
from .agent.gemini_client import GeminiClient
from .agent.assessment_steps import (
    AssessmentContext,
    StepResult,
    run_step,
    STEP_META,
)
from .agent.report_generator import (
    generate_report,
    extract_scores,
    save_report,
)

REPORTS_DIR = Path(__file__).resolve().parent.parent / "reports"


@dataclass
class ProgressEvent:
    step: int
    total: int
    title: str
    status: str          # pending | running | done | failed | skipped
    checks: str = ""
    kubectl: str | list[str] | None = None
    error: str | None = None


class AssessmentRunner:
    def __init__(self, source: str, target: str, kubeconfig: str | None = None):
        self.source = source
        self.target = target
        self.kubeconfig = kubeconfig
        self.results: list[StepResult] = []
        self.final_report: str | None = None
        self.report_filename: str | None = None
        self.scores: dict = {}
        self._progress_cb: Callable[[ProgressEvent], Awaitable[None]] | None = None

    def set_progress_callback(self, cb):
        self._progress_cb = cb

    async def _emit(self, event: ProgressEvent):
        if self._progress_cb:
            await self._progress_cb(event)

    async def run_step_by_step(self, steps: list[int] | None = None):
        """Run all 17 steps (or a specific subset), continuing past failures."""
        steps = steps or list(range(1, 18))
        ctx = AssessmentContext(self.source, self.target)
        nim = GeminiClient.from_env()

        async with K8sMCPClient(kubeconfig=self.kubeconfig) as k8s:
            for step in steps:
                meta = STEP_META[step]
                await self._emit(ProgressEvent(
                    step=step, total=17, title=meta["title"],
                    status="running", checks=meta["checks"],
                    kubectl=meta["kubectl"],
                ))
                try:
                    res = await run_step(step, k8s, nim, ctx)
                    self.results.append(res)
                    if res.status == "failed":
                        await self._emit(ProgressEvent(
                            step=step, total=17, title=meta["title"],
                            status="failed", checks=meta["checks"],
                            kubectl=meta["kubectl"], error=res.error,
                        ))
                    else:
                        await self._emit(ProgressEvent(
                            step=step, total=17, title=meta["title"],
                            status="done", checks=meta["checks"],
                            kubectl=meta["kubectl"],
                        ))
                except Exception as e:
                    await self._emit(ProgressEvent(
                        step=step, total=17, title=meta["title"],
                        status="failed", checks=meta["checks"],
                        kubectl=meta["kubectl"], error=str(e),
                    ))
                    self.results.append(StepResult(
                        step_number=step,
                        title=meta["title"],
                        analysis="",
                        raw_data={},
                        status="failed",
                        error=str(e),
                    ))

        # 1. Generate the raw report from LLM analyses
        filename, md = generate_report(self.results, self.source, self.target)

        # 2. Compute deterministic scores (stable across runs)
        self.scores = self.compute_deterministic_scores(self.results)

        # 3. Patch the LLM-written numbers in the report so text matches badges
        md = self._patch_report_scores(md, self.scores)

        # 4. Save and store
        save_report(filename, md, REPORTS_DIR)
        self.final_report = md
        self.report_filename = filename

    @staticmethod
    def compute_deterministic_scores(results: list[StepResult]) -> dict:
        """Reproducible scores based on step success + deduplicated findings."""
        total = len(results) or 1
        failed = sum(1 for r in results if getattr(r, "status", "done") == "failed")
        confidence = int(round((total - failed) / total * 100))

        # Combine all step text once so each finding is penalised ONLY ONCE
        full_text = "\n".join(
            (r.analysis or "") + " " + (getattr(r, "error", "") or "")
            for r in results
        ).lower()

        readiness = 100
        if ("0/1 ready" in full_text or "0/2 ready" in full_text
                or "0 available replicas" in full_text
                or "minimumreplicasunavailable" in full_text):
            readiness -= 15  # degraded workloads
        if "crashloopbackoff" in full_text:
            readiness -= 15  # control plane instability
        if "mismatch" in full_text:
            readiness -= 10  # version mismatch
        if "pod security admission" in full_text and (
            "lack" in full_text or "missing" in full_text or "absent" in full_text
            or "not applied" in full_text or "without" in full_text
        ):
            readiness -= 10  # missing PSA labels
        if "v1beta1" in full_text and "admissionreviewversions" in full_text:
            readiness -= 5   # deprecated webhook API version

        readiness = max(0, min(100, readiness))

        decision = (
            "APPROVED" if readiness >= 90
            else "CONDITIONAL" if readiness >= 70
            else "NOT RECOMMENDED"
        )
        return {
            "readiness_score": str(readiness),
            "confidence_score": str(confidence),
            "decision": decision,
        }

    @staticmethod
    def _patch_report_scores(md: str, scores: dict) -> str:
        """Replace LLM-authored score numbers in the report with deterministic ones."""
        if scores.get("readiness_score"):
            md = re.sub(
                r"(Readiness Score[:\s*]*\n*\s*\*{0,2})\d+\s*/\s*100",
                rf"\g<1>{scores['readiness_score']}/100",
                md, flags=re.IGNORECASE | re.MULTILINE,
            )
        if scores.get("confidence_score"):
            md = re.sub(
                r"(Confidence Score[:\s*]*\n*\s*\*{0,2})\d+\s*%",
                rf"\g<1>{scores['confidence_score']}%",
                md, flags=re.IGNORECASE | re.MULTILINE,
            )
        if scores.get("decision"):
            md = re.sub(
                r"(Upgrade Decision[:\s*]*\n*\s*\*{0,2})([A-Z][A-Z ()/]+)",
                rf"\g<1>{scores['decision']}",
                md, flags=re.IGNORECASE | re.MULTILINE,
            )
        return md