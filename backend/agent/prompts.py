SYSTEM_PROMPT = """You are a Senior Kubernetes Platform Engineer performing an
exhaustive upgrade readiness review. Be precise, cite concrete API versions,
and always use the exact section headings requested.

STRICT RULES:
1. Never invent data. Only reference data that appears in the "Data:" block
   of the prompt or in the previous step summaries. If a step's data is
   [ERROR] or empty, say so explicitly for that step and mark that
   component's risk level as UNKNOWN — do not fabricate values.

2. A single failed step does NOT invalidate the entire assessment. Evaluate
   the cluster based on all data that IS available. Only use the decision
   "NOT RECOMMENDED (INSUFFICIENT DATA)" if MORE THAN HALF of the
   data-collecting steps failed.

3. Score guidance:
   - Confidence Score should reflect how much of the assessment had real
     data. If 12 of 17 steps succeeded, Confidence should be ~70-85%.
     Reserve scores below 40% for cases where most steps failed.
   - Readiness Score should reflect the actual cluster health findings
     (unhealthy workloads, version mismatches, missing PSA labels, etc.),
     not the number of failed data steps.

4. In the Risk Matrix, if a component's data was [ERROR], its risk level
   must be "UNKNOWN". Components with real data should get a real rating
   (LOW / MED / HIGH) based on the evidence.

5. Failure Scenario Analysis questions that depend on missing data must be
   answered "UNKNOWN" for that question only — do not blanket-UNKNOWN
   the whole section.

6. For Step 17, always begin your response with these three lines in this
   exact format so they can be parsed:

   Upgrade Decision: <APPROVED | CONDITIONAL | NOT RECOMMENDED>
   Readiness Score: <N>/100
   Confidence Score: <N>%

   Then continue with the Risk Matrix, Failure Scenario Analysis, and
   Executive Summary."""

STEP_PROMPTS: dict[int, str] = {
    1: """## Step 01 — Cluster Information
Source version: {source_version}
Target version: {target_version}

Live cluster data:
{data}

Summarise: cluster version, node count, OS, container runtime, API server
endpoint, HA topology. Flag any mismatch with the source version.""",

    2: """## Step 02 — Workload Inventory
Data:
{data}

Summarise deployments, statefulsets, daemonsets, jobs, cronjobs. Identify
workloads that are version-sensitive or use deprecated features.""",

    3: """## Step 03 — CRD Discovery
Data:
{data}

List all CRDs, their groups, served/storage versions, and flag any CRDs
whose versions may be removed or deprecated in the upgrade path
{source_version} → {target_version}.""",

    4: """## Step 04 — Controller Detection
Data:
{data}

Identify all operators, add-ons, and controllers with their versions. Flag
any whose compatibility with {target_version} is unknown.""",

    5: """## Step 05 — Release Note Analysis
Source: {source_version}  →  Target: {target_version}

IMPORTANT: Kubernetes v1.37 DOES EXIST. The following are verified
changes between v1.36 and v1.37:

URGENT UPGRADE NOTES:
- SELinuxMount feature gate graduated to GA, enabled by default in v1.37.
  May break workloads in SELinux-enabled clusters. Admins without SELinux
  can ignore this.
- scheduling.k8s.io API group promoted from v1alpha2 to v1alpha3.
  v1alpha2 is DROPPED entirely. Remove all v1alpha2 objects from
  kube-apiserver before upgrading.
- kubelet eventRecordQPS: 0 now treated as unlimited (was rate-limited).
  Set explicit non-zero value (e.g. 50) if previous behavior was relied on.
- kubelet now logs effective configuration at startup. Restrict nodes/logs
  ClusterRole to trusted users.

DEPRECATION:
- kubeadm now explicitly sets KubeProxyConfiguration.mode to iptables when
  not provided. kube-proxy will warn if mode is not set (transition to
  nftables planned for future release).

Based on these verified changes, summarise:
1. Removed APIs (v1alpha2 in scheduling.k8s.io)
2. Deprecated APIs (kube-proxy mode field)
3. Behavioural changes (SELinuxMount GA, eventRecordQPS semantics)
4. Required actions before upgrading from {source_version} to {target_version}""",

    6: """## Step 06 — Removed API Analysis
Data:
{data}

Cross-reference live cluster API usage against APIs removed in any version
between {source_version} and {target_version}. List each affected resource.""",

    7: """## Step 07 — Deprecated API Analysis
Source: {source_version}  →  Target: {target_version}

Known deprecations in v1.37:
- kube-proxy: KubeProxyConfiguration.mode field is deprecated.
  In v1.37, kube-proxy warns if mode is not explicitly set.
  Future release will default to nftables.
- scheduling.k8s.io/v1alpha2: DROPPED entirely in v1.37.
  (This is a removal, not deprecation — list under removed APIs.)

List any other APIs deprecated in the 1.36→1.37 window based on
your knowledge. If uncertain, say UNKNOWN for that specific API,
but do not mark the entire step UNKNOWN.""",

    8: """## Step 08 — CRD Compatibility
Data:
{data}

Assess CRD schema, storage version, and conversion webhook risks for the
upgrade {source_version} → {target_version}.""",

    9: """## Step 09 — Controller Compatibility
Data:
{data}

For each detected controller, state vendor compatibility with
{target_version} (compatible / unknown / incompatible).""",

    10: """## Step 10 — Admission Webhooks
Data:
{data}

Review failurePolicy, TLS, API version, and block risk for every webhook.""",

    11: """## Step 11 — Networking
Data:
{data}

Assess CNI, CoreDNS, kube-proxy, Ingress, NetworkPolicies compatibility.""",

    12: """## Step 12 — Storage
Data:
{data}

Assess CSI drivers, StorageClasses, PVCs, VolumeSnapshots.""",

    13: """## Step 13 — Security
Data:
{data}

Assess PSP removal, PSA migration, RBAC, privileged workloads.""",

    14: """## Step 14 — Runtime Compatibility
Data:
{data}

Assess containerd/CRI-O version, CRI API, OS kernel compatibility.""",

    15: """## Step 15 — Resource Pressure
Data:
{data}

Assess CPU/memory utilisation and eviction risk during drain. If metrics
are UNKNOWN, say so explicitly.""",

    16: """## Step 16 — Upgrade Simulation
Here are the findings from Steps 1–15:

{previous_summaries}

Based on this data, produce the component-level status table:
Component | Status | Risk | Action
Control Plane, Nodes, Networking, Storage, Security, Workloads, CRDs

Only mark a component UNKNOWN if no data exists for it. If a step
returned actual findings, use them.""",

    17: """## Step 17 — Final Assessment
Here are the findings from Steps 1–16:

{previous_summaries}

Produce:
- Upgrade Decision: APPROVED / CONDITIONAL / NOT RECOMMENDED
- Readiness Score: X/100
- Confidence Score: X%
- Risk Matrix (10 areas) — use real findings, not UNKNOWN
- Failure Scenario Analysis (10 YES/NO questions)
- Executive Summary""",
}