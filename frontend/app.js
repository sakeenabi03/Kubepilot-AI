const TOTAL_STEPS = 17;
let ws = null;
let currentJobId = null;

const stepsEl = document.getElementById("steps");
const resultsEl = document.getElementById("results");
const scoresEl = document.getElementById("scores");
const reportEl = document.getElementById("report");
const startBtn = document.getElementById("startBtn");

// Fetch step metadata once
let STEP_META = {};
async function loadStepMeta() {
  const resp = await fetch("/api/steps");
  STEP_META = await resp.json();
}

function stepDetailText(meta) {
  if (meta.kubectl) return "kubectl " + meta.kubectl;
  // Steps with no kubectl: show what the step actually does
  return meta.checks || "LLM-based analysis";
}

function initSteps() {
  stepsEl.innerHTML = "";
  for (let i = 1; i <= TOTAL_STEPS; i++) {
    const meta = STEP_META[i] || { title: `Step ${i}`, checks: "", kubectl: null };
    const card = document.createElement("div");
    card.className = "step-card pending";
    card.id = `step-${i}`;
    card.innerHTML = `
      <div class="step-title">Step ${String(i).padStart(2, "0")} — ${meta.title}</div>
      <div class="step-checks">${meta.checks}</div>
      <div class="step-kubectl">${stepDetailText(meta)}</div>
      <div class="step-meta"></div>
      <div class="step-status">PENDING</div>
    `;
    stepsEl.appendChild(card);
  }
}

function renderStep(ev) {
  const card = document.getElementById(`step-${ev.step}`);
  if (!card) return;
  card.className = `step-card ${ev.status}`;
  card.querySelector(".step-title").textContent =
    `Step ${String(ev.step).padStart(2, "0")} — ${ev.title}`;
  if (ev.checks) card.querySelector(".step-checks").textContent = ev.checks;
  if (ev.kubectl !== undefined) {
    card.querySelector(".step-kubectl").textContent =
      ev.kubectl ? "kubectl " + ev.kubectl : (ev.checks || "LLM-based analysis");
  }
  card.querySelector(".step-meta").textContent = ev.error || "";
  card.querySelector(".step-status").textContent = ev.status.toUpperCase();

  const existingBtn = card.querySelector(".rerun-btn");
  if (existingBtn) existingBtn.remove();
  if (ev.status === "failed" && currentJobId) {
    const btn = document.createElement("button");
    btn.className = "rerun-btn";
    btn.textContent = "Re-run this step";
    btn.onclick = () => rerunStep(ev.step);
    card.appendChild(btn);
  }
}

function renderReport(job) {
  resultsEl.hidden = false;
  scoresEl.innerHTML = "";
  if (job.scores) {
    const s = job.scores;
    if (s.readiness_score)
      scoresEl.innerHTML += `<div class="score-badge">Readiness Score<strong>${s.readiness_score}/100</strong></div>`;
    if (s.confidence_score)
      scoresEl.innerHTML += `<div class="score-badge">Confidence<strong>${s.confidence_score}%</strong></div>`;
    if (s.decision)
      scoresEl.innerHTML += `<div class="score-badge">Decision<strong>${s.decision}</strong></div>`;
  }
  // Render Markdown -> HTML
  const md = job.report || "";
  reportEl.innerHTML = window.marked ? marked.parse(md) : md;
}

async function startAssessment() {
  startBtn.disabled = true;
  initSteps();
  resultsEl.hidden = true;

  const body = {
    source: document.getElementById("source").value,
    target: document.getElementById("target").value,
  };
  const kube = document.getElementById("kubeconfig").value.trim();
  if (kube) body.kubeconfig = kube;

  const resp = await fetch("/api/assess", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const { job_id } = await resp.json();
  currentJobId = job_id;
  connectProgress(job_id);
}

async function rerunStep(step) {
  if (!currentJobId) return;
  const resp = await fetch(`/api/job/${currentJobId}/rerun/${step}`, { method: "POST" });
  const { job_id } = await resp.json();
  currentJobId = job_id;
  connectProgress(job_id);
}

function connectProgress(jobId) {
  if (ws) ws.close();
  const proto = location.protocol === "https:" ? "wss:" : "ws:";
  ws = new WebSocket(`${proto}//${location.host}/ws/progress/${jobId}`);

  ws.onmessage = (msg) => {
    const job = JSON.parse(msg.data);
    if (job.error && !job.events) {
      alert(job.error);
      startBtn.disabled = false;
      return;
    }
    (job.events || []).forEach(renderStep);
    if (job.status === "done") {
      renderReport(job);
      startBtn.disabled = false;
      ws.close();
    } else if (job.status === "failed") {
      alert("Assessment failed: " + (job.error || "unknown error"));
      startBtn.disabled = false;
      ws.close();
    }
  };

  ws.onerror = () => { startBtn.disabled = false; };
}

startBtn.addEventListener("click", startAssessment);
loadStepMeta().then(initSteps);