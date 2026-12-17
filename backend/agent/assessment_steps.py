from dataclasses import dataclass, field
from typing import Any
from .gemini_client import GeminiClient
from .mcp_k8s_client import K8sMCPClient
from .prompts import SYSTEM_PROMPT, STEP_PROMPTS


@dataclass
class StepResult:
    step_number: int
    title: str
    raw_data: dict = field(default_factory=dict)
    analysis: str = ""
    status: str = "done"       # done | failed
    error: str | None = None


@dataclass
class AssessmentContext:
    source_version: str
    target_version: str
    kubectl_outputs: dict[str, str] = field(default_factory=dict)
    step_summaries: list[str] = field(default_factory=list)


# Metadata exposed to the UI: what each step checks + which kubectl cmd it runs
STEP_META: dict[int, dict] = {
    1:  {"title": "Cluster Information",
         "checks": "Version, node count, OS, runtime, API server, HA topology",
         "kubectl": "get nodes -o wide"},
    2:  {"title": "Workload Inventory",
         "checks": "Deployments, StatefulSets, DaemonSets, Jobs, CronJobs",
         "kubectl": "get deployments,statefulsets,daemonsets,jobs,cronjobs -A"},
    3:  {"title": "CRD Discovery",
         "checks": "Installed CRDs, groups, served/storage versions",
         "kubectl": "get crds -o wide"},
    4:  {"title": "Controller Detection",
         "checks": "Operators, add-ons, controllers + versions",
         "kubectl": "get deployments -A -o json"},
    5:  {"title": "Release Note Analysis",
         "checks": "Changelogs between source and target (LLM knowledge only)",
         "kubectl": None},
    6:  {"title": "Removed API Analysis",
         "checks": "APIs removed in the upgrade path",
         "kubectl": "api-resources --verbs=list -o wide"},
    7:  {"title": "Deprecated API Analysis",
         "checks": "APIs deprecated but not yet removed (LLM knowledge only)",
         "kubectl": None},
    8:  {"title": "CRD Compatibility",
         "checks": "CRD schema, storage version, conversion webhook risks",
         "kubectl": None},
    9:  {"title": "Controller Compatibility",
         "checks": "Vendor compatibility matrices for detected controllers",
         "kubectl": None},
    10: {"title": "Admission Webhooks",
         "checks": "failurePolicy, TLS, API version, block risk",
         "kubectl": "get validatingwebhookconfigurations,mutatingwebhookconfigurations -o json"},
    11: {"title": "Networking",
         "checks": "CNI, CoreDNS, kube-proxy, Ingress, NetworkPolicies",
         "kubectl": "get pods -n kube-system -o wide"},
    12: {"title": "Storage",
         "checks": "CSI drivers, StorageClasses, PVCs, VolumeSnapshots",
         "kubectl": ["get storageclasses -o yaml", "get pvc -A", "get csidrivers"]},
    13: {"title": "Security",
         "checks": "PSP removal, PSA migration, RBAC, privileged workloads",
         "kubectl": ["get clusterrolebindings,rolebindings -A -o wide", "get ns --show-labels"]},
    14: {"title": "Runtime Compatibility",
         "checks": "containerd/CRI-O version, CRI API, OS kernel",
         "kubectl": "get nodes -o json"},
    15: {"title": "Resource Pressure",
         "checks": "CPU/memory utilisation, eviction risk during drain",
         "kubectl": "top nodes"},
    16: {"title": "Upgrade Simulation",
         "checks": "Synthesises Steps 1–15 into component status table",
         "kubectl": None},
    17: {"title": "Final Assessment",
         "checks": "Risk Matrix, Readiness/Confidence Score, Executive Summary",
         "kubectl": None},
}

STEP_TITLES = {k: v["title"] for k, v in STEP_META.items()}
STEP_COMMANDS = {k: v["kubectl"] for k, v in STEP_META.items()}

# Steps that have kubectl=None but should reuse data already collected earlier
PRIOR_DATA_MAP: dict[int, str] = {
    8: "get crds -o wide",
    9: "get deployments -A -o json",
}


def _kubectl_failed(output: str) -> bool:
    """Detect kubectl subprocess failure markers."""
    return output.startswith("[ERROR") or output.startswith("[TIMEOUT")


async def _analyze(nim: GeminiClient, step: int, params: dict[str, Any]) -> str:
    prompt = STEP_PROMPTS[step].format(**params)
    if step == 17:
        return "".join([chunk async for chunk in nim.stream(SYSTEM_PROMPT, prompt)])
    return await nim.chat(SYSTEM_PROMPT, prompt)


async def run_step(step: int, k8s: K8sMCPClient, nim: GeminiClient,
                   ctx: AssessmentContext) -> StepResult:
    cmd = STEP_COMMANDS.get(step)
    data = ""
    raw: dict = {}

    # 1. Execute kubectl (supports single string or list of commands)
    if isinstance(cmd, list):
        parts = []
        for c in cmd:
            out = await k8s.run_kubectl(c)
            ctx.kubectl_outputs[c] = out
            parts.append(f"### kubectl {c}\n{out}")
            if _kubectl_failed(out):
                combined = "\n\n".join(parts)
                return StepResult(
                    step_number=step,
                    title=STEP_TITLES[step],
                    raw_data={"commands": cmd, "output": combined},
                    analysis="",
                    status="failed",
                    error=out,
                )
        data = "\n\n".join(parts)
        raw = {"commands": cmd, "output": data}

    elif cmd:
        data = await k8s.run_kubectl(cmd)
        raw = {"command": cmd, "output": data}
        ctx.kubectl_outputs[cmd] = data
        if _kubectl_failed(data):
            return StepResult(
                step_number=step,
                title=STEP_TITLES[step],
                raw_data=raw,
                analysis="",
                status="failed",
                error=data,
            )

    # 2. Reuse prior kubectl data for steps that depend on earlier steps
    elif step in PRIOR_DATA_MAP:
        prior_cmd = PRIOR_DATA_MAP[step]
        data = ctx.kubectl_outputs.get(
            prior_cmd, "(no prior data available for this step)"
        )
        raw = {"reused_command": prior_cmd, "output": data}

    # 3. Build params once, after data is collected
    params = {
        "source_version": ctx.source_version,
        "target_version": ctx.target_version,
        "data": data or "(no kubectl data for this step)",
        "previous_summaries": "\n".join(ctx.step_summaries) or "(no previous steps yet)",
    }

    analysis = await _analyze(nim, step, params)

    # 4. Store a fuller summary for Steps 16 and 17 to synthesize from
    ctx.step_summaries.append(
        f"Step {step:02d} ({STEP_TITLES[step]}):\n{analysis[:2000]}"
    )

    return StepResult(step, STEP_TITLES[step], raw, analysis, status="done")