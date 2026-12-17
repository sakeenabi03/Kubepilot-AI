from pydantic import BaseModel
from typing import Optional


class AssessRequest(BaseModel):
    source: str
    target: str
    kubeconfig: Optional[str] = None


class RerunRequest(BaseModel):
    job_id: str
    step: int


class ProgressEventModel(BaseModel):
    step: int
    total: int
    title: str
    status: str
    checks: str = ""
    kubectl: Optional[str] = None
    error: Optional[str] = None


class JobState(BaseModel):
    status: str
    events: list[dict] = []
    report: Optional[str] = None
    report_filename: Optional[str] = None
    scores: Optional[dict] = None
    error: Optional[str] = None