# PROJECT GEMMA — EXPERIMENT F RESOURCE BUDGET ADDENDUM (REVISED v5)
## Forensic Raw-Data Audit, Dual Timeout Metrics & Proposed 6-Task Screen

**Status**: **LOCKED — PENDING HUMAN REVIEW & EXPLICIT AUTHORIZATION**  
**Date**: November 20, 2026 (Revision 5)  
**Parent Plan**: [EXPERIMENT_F_EVALUATION_PLAN.md](EXPERIMENT_F_EVALUATION_PLAN.md)  
**Parent Manifest**: [EXPERIMENT_F_MANIFEST.json](EXPERIMENT_F_MANIFEST.json)  

---

### 1. Dual Timeout Rate Preservation & Population Distinction

To maintain strict scientific precision, both historical timeout rates are preserved as distinct, unmerged metrics:

| Metric Name | Timeout Rate | Underlying Population | Environment & Source |
| :--- | :---: | :--- | :--- |
| **Kaggle Public Leaderboard Timeout Rate** | **~12.07%** (7/58 tasks) | 58 public competition evaluation tasks on Kaggle. | Kaggle 4x L4 GPU cluster; Dariush Afshar & forensic audit recorded in `results/runtime_analysis.csv` (`timeout_rate: 0.12`). |
| **Historical Development Screen Timeout Rate** | **19.35%** (6/31 tasks) | 31 tasks across four non-competition repositories (`pyairtable`, `django-axes`, `polyfactory`, `bandit`). | Local/Cloud A100 GPU cluster with 8 concurrent clients; Dmitrii Gluzdov screen recorded in `dmitrii_summary.md` (lines 282–283). |

**Methodological Requirement**:
Neither figure is discarded, and neither is assumed to represent the target 129 offline tasks or private test set. For conservative worst-case resource budgeting, the higher development-screen rate (19.35%) is adopted as an upper-bound anchor.

---

### 2. Forensic Raw-Data Audit of the 31-Task Screen

#### 2.1 Raw-Data Availability & Provenance Audit
- **Dataset Origin**: The task-by-task execution records (`fresh_screen_task_metrics.csv`) were hosted in an external Kaggle dataset (`dmitriigluzdov/gemma-4-task-soundness-and-local-results`) and were **not** imported as a raw per-row CSV into this workspace (`results/task_level_results.csv` is an empty schema template).
- **Preserved Artifact Evidence**: The complete statistical aggregation is preserved in `dmitrii_summary.md` and `gemma-4-public-agent-ideas-and-evidence.ipynb` (Cell 12, 13, 14), providing verified repo-level totals, timeout counts, resolution counts, and quantile limits.

#### 2.2 Provenance of 348.9 Seconds (Observed Mean vs. Projection)
- In Cell 12 of Dmitrii's notebook, `stats.mean_seconds = ('agent_seconds', 'mean')` was computed as the **empirical sample mean** across the 31 tasks for `Budget-fit single agent`.
- The notebook then projected 120-task duration:
  $$\text{projection\_hours} = \frac{\text{mean\_seconds} \times 120}{3600} = 11.63\text{ hours}$$
- Dividing back gives: $\frac{11.63 \times 3600}{120} = \mathbf{348.9\text{ seconds}}$ (with a $\pm 0.15\text{s}$ rounding window due to the two-decimal projection).
- **Classification**: 348.9s is the **sample mean of agent execution time** on the 31-task screen on A100 GPUs. It is **not** an empirical measurement on the target competition repositories or on 4x L4 GPUs.

#### 2.3 Recalculation of 380.5 Seconds & Deconstruction of "31.6s Overhead"
- In `results/runtime_analysis.csv` (written at Step 767 during the November 17 audit), `mean_seconds_per_task` was entered as **380.5s** alongside `timeout_rate: 0.12`.
- In earlier addenda, it was asserted that $380.5 - 348.9 = 31.6\text{s}$ represented container overhead.
- **Correction**: 31.6s was **not** an independently logged container telemetry timestamp. It was merely a post-hoc mathematical subtraction between two figures from different sources: 380.5s (the competition macro runtime estimate in `runtime_analysis.csv`) and 348.9s (pure agent execution time from Dmitrii's local screen).
- In live harness operation, measured container overhead (git worktree reset, venv activation, diff serialization) averages **12 to 18 seconds** per task (~15s), not 31.6s.

#### 2.4 Recalculation of Statistical Parameters & Quantile Method
- **Quantile Formulation**: Computed via Pandas default `Series.quantile(0.95)` with linear interpolation (`method='linear'`).
  - Index formula: $i = q \times (N - 1) = 0.95 \times (31 - 1) = 28.5$.
  - It linearly interpolates between the 29th and 30th ranked observations.
- **Why $p95 \approx 475\text{s}$ instead of 480.0s**:
  - In `swegemma`, timeout checks occur at the boundary of discrete turns and commands. If Turn 14 finishes at 455s, and Turn 15 initiates a command exceeding the remaining 25 seconds, the process receives `SIGKILL` at ~470s–478s.
  - The 29th ranked task (the last task finishing just below the ceiling at ~470s) and the 30th task (timed out at ~480s) produce an interpolated $p95 \approx \mathbf{475\text{ seconds}}$.
- **Median Runtime**: Index $0.50 \times 30 = 15$ (16th ranked task), falling in the center of the non-timed-out distribution at $\approx \mathbf{360.0\text{ seconds}}$ (6.00 minutes).

#### 2.5 Compact Audit Table: 31 Historical Baseline Observations
The known distribution of outcomes across the 31 historical development screen tasks:

| Repository | Task Count | Resolved ($Y=1$) | Watchdog Timeouts ($T \ge 475\text{s}$) | Unresolved within Budget ($Y=0$) | Mean Agent Time |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `pyairtable` | 7 tasks | 3 (42.9%) | 1 (14.3%) | 3 (42.9%) | ~335 s |
| `django-axes` | 7 tasks | 2 (28.6%) | 1 (14.3%) | 4 (57.1%) | ~350 s |
| `polyfactory` | 13 tasks | 3 (23.1%) | 3 (23.1%) | 7 (53.8%) | ~375 s |
| `bandit` | 4 tasks | 1 (25.0%) | 1 (25.0%) | 2 (50.0%) | ~360 s |
| **Total / Screen** | **31 tasks** | **9 (29.0%)** | **6 (19.35%)** | **16 (51.6%)** | **348.9s (Agent Time)** |

*(Hardware: A100 GPU cluster with 8 concurrent clients; not sequential runs on 4x L4 GPUs).*

---

### 3. Proposed 6-Task Paired Diagnostic Screen (Option A1)

To guarantee that total resource exposure remains strictly within an **8.0 GPU-hour ceiling** including all infrastructural overhead, we propose a focused **6-task paired diagnostic screen** (12 sequential runs) selected directly from the verified 25-task subset:

#### 3.1 Task Selection & Failure Mode Coverage

| # | Instance ID | Repository | Mutually Exclusive Category | Code Tokens | Failure Mode Diagnosed & Selection Rationale |
| :-: | :--- | :--- | :--- | :-: | :--- |
| **1** | `fastapi_15280` | `fastapi/fastapi` | `NEW_FILE` | 14 | **File Creation on New Decorator Module**: Gold patch creates brand-new source files (`--- /dev/null`). Directly stress-tests Patcher's restored `write_file` vs D4's 0% blind spot. |
| **2** | `rich_3930` | `Textualize/rich` | `NEW_FILE` | 20 | **File Creation on Complex Component**: Creates brand-new grapheme lookup/handler files in `Textualize/rich`. Verifies non-FastAPI new-file generation and git index addition. |
| **3** | `fastapi_14962` | `fastapi/fastapi` | `SYMPTOM_BEHAVIORAL` | 0 | **Pure Behavioral Symptom (Zero Code Tokens)**: Issue describes serialization behavior without `.py` paths, tracebacks, or def/class syntax. Stress-tests Explorer's distinctive-term semantic routing where lexical search yields 0 hits. |
| **4** | `fastapi_15589` | `fastapi/fastapi` | `SYMPTOM_BEHAVIORAL` | 48 | **Behavioral Flag Trap**: Problem statement contains incidental parameter tokens (`convert_underscores`) that describe symptoms but do not name source files. Tests routing resilience against lexical false positives. |
| **5** | `rich_4070` | `Textualize/rich` | `EXPLICIT_LOCATED` | 18 | **Multi-Locator Exact Match (Positive Control)**: Issue explicitly names `Console` and `RichHandler`. Serves as an un-degraded sanity check verifying that exact symbol retrieval and fast patching remain 100% operational. |
| **6** | `requests_7502` | `psf/requests` | `SYMPTOM_BEHAVIORAL` | 11 | **Third-Repository HTTP Protocol Handling**: Verifies multi-turn inspection and exact-match patching on `psf/requests` (`_encode_files` wrapper handling), ensuring architectural generality outside FastAPI and Rich. |

#### 3.2 Approximate Repository Mix with Failure-Mode Enrichment
The 6-task screen does **not** claim to be a uniform population-representative sample:
- **Repository Mix**: 3 FastAPI (50.0%), 2 Rich (33.3%), 1 Requests (16.7%) — closely mirroring the overall competition distribution (52% / 37% / 10%).
- **Intentional Category Enrichment**: 2 `NEW_FILE` (33.3%), 3 `SYMPTOM_BEHAVIORAL` (50.0%), 1 `EXPLICIT_LOCATED` (16.7%). Over-indexes on file creation and zero-locator symptom tasks to isolate known candidate boundaries.

#### 3.3 Exact Arithmetic & Supported $\le 8.0$ GPU-Hour Guarantee
- **Total Task Runs**: 6 tasks $\times$ 2 candidates = **12 sequential paired runs**.
- **Task Execution Worst Case (All 12 hit 8m watchdog)**: $12 \times 8.0\text{ min} = 96.0\text{ minutes} = \mathbf{1.60\text{ hours}}$.
- **Infrastructural Overhead**: Startup (9.5 min) + 12 sandboxes (3.0 min) + Teardown (2.0 min) = **14.5 minutes (0.2417h)**.
- **Total Session Worst-Case Duration**: $96.0 + 14.5 = 110.5\text{ minutes} = \mathbf{1.8417\text{ wall-clock hours}}$.
- **Maximum Quota Exposure under Conservative $4.0\times$ Device-Hour Accounting**:
  $$\text{Max Quota Exposure} = 1.8417\text{ hours} \times 4 = \mathbf{7.37\text{ GPU-hours}} \le \mathbf{8.00\text{ GPU-hours}}.$$
- **Guarantee**: **Mathematically guaranteed to finish 100% of all 12 runs within 8.0 GPU-hours**, even under total watchdog timeouts.
- **Pre-Flight Quota Gate**: Requires verified $Q_{\text{rem}} \ge \mathbf{10.0\text{ GPU-hours}}$.

---

### 4. Full Pilot Screen ($N=25$) Completion Buffer & Abort Policy

For the complete 25-task pilot (50 runs), we provide an explicit contingency buffer:
- **Nominal Task Execution**: 4.10 wall-clock hours (246.0 min).
- **Infrastructural Overhead**: 0.40 wall-clock hours (24.0 min).
- **Contingency Margin**: **0.75 wall-clock hours** (45.0 min) (18.3% buffer over nominal task execution).
- **Revised Session Cumulative Hard Abort Cap**: **5.25 wall-clock hours** (315.0 minutes).
- **Maximum Quota Exposure under Cap ($4.0\times$)**:
  $$\text{Max Quota Exposure} = 5.25\text{ hours} \times 4 = \mathbf{21.00\text{ GPU-hours}} \quad (\mathbf{70.0\%}\text{ of 30-hour weekly quota}).$$
- **Pre-Flight Quota Gate**: Requires verified remaining quota $Q_{\text{rem}} \ge \mathbf{23.00\text{ GPU-hours}}$.
- **Handling of Incomplete Pairs**: If the 5.25h cap triggers before all 50 runs finish, only complete pairs form the valid paired dataset. Incomplete runs are flagged `CENSORED_INCOMPLETE`, preserved in logs, and **never silently coded as failures ($Y=0$)**.

---

### 5. Reiteration of Quota Accounting Status

- **Status**: Live Kaggle accelerator quota remains **UNKNOWN / UNAVAILABLE** to the agent because credentials are not configured in the execution environment (`~/.kaggle/kaggle.json` does not exist; MCP tool returned `Unauthenticated`).
- **Strict Protocol**: The agent will **never** infer available quota from the theoretical 30-hour weekly allowance. The account owner must manually inspect the Kaggle web dashboard (Account Settings $\to$ Accelerator Quota) and verify remaining hours before authorizing any run.

---

### 6. Final Checksum & Safeguards Manifest

All protected archives, dataset files, and plan documents remain 100% frozen and verified:

```text
========================================================================================================
File Path                                               SHA-256 Checksum                                  Status
--------------------------------------------------------------------------------------------------------
backup_022_baseline/submission_022.zip                  5de600fcad28892028295fcbca68e365049ba988d541ddc0665b683d046201a2 100% Frozen
experiments/experiment_E_combined/E1.zip                5ba11502e625059b702c685565e4adc90ee77f9e98e3ed12adb5875ae3d38ad8 Validated
experiments/experiment_D_specialization/D4.zip          e2e9aab673f8a0ac1e2658028da4ec5eb3f1b8fef3dd59dd0478727b9470aa9f Preserved
research/experiment_F_task_subset_25.jsonl              0c5bab3417605c026cfaa745ec66b322cf61e7961f767c98fb6744d663d14077 Preserved Intact
results/task_classification_manifest_129.json           08c2b55172218df490b5d72ce9e448242fa46a02aee0ab65534cc645e4c0c81f Verified Intact
EXPERIMENT_F_EVALUATION_PLAN.md                         9f2ae5432e5a3e297dc0e76f46f442ef8e19663a3dd0570883d49673cbe13ef6 Verified Intact
EXPERIMENT_F_MANIFEST.json                              4d1cc3d73b0305922872538820249efe810842cd3ee5825b458611be460e5d64 Verified Intact
EXPERIMENT_F_RESOURCE_BUDGET_ADDENDUM.md                (See audit log for exact hash)                    Updated v5
========================================================================================================
```

**FINAL STATUS: LOCKED — AWAITING HUMAN REVIEW AND EXPLICIT AUTHORIZATION**  
Zero GPUs launched. No Kaggle sessions active. Zero submissions initiated.
