# PROJECT GEMMA — EXPERIMENT F EVALUATION PLAN
## Controlled Diagnostic Pilot Paired Evaluation: Baseline (0.22) vs. Candidate E1

**Author**: Senior AI Research Engineer & ML Systems Specialist  
**Date**: November 20, 2026  
**Status**: **LOCKED — REVISED METHODOLOGICAL AUDIT COMPLETED — AWAITING HUMAN REVIEW**  
**Protected Baseline Archive**: [backup_022_baseline/submission_022.zip](backup_022_baseline/submission_022.zip)  
- **SHA-256**: `5de600fcad28892028295fcbca68e365049ba988d541ddc0665b683d046201a2` (**100% FROZEN & UNTOUCHED**)  
**Candidate E1 Archive**: [experiments/experiment_E_combined/E1.zip](experiments/experiment_E_combined/E1.zip)  
- **SHA-256**: `5ba11502e625059b702c685565e4adc90ee77f9e98e3ed12adb5875ae3d38ad8` (**VERIFIED & PACKAGED**)  
**Candidate D4 Archive**: [experiments/experiment_D_specialization/D4.zip](experiments/experiment_D_specialization/D4.zip)  
- **SHA-256**: `e2e9aab673f8a0ac1e2658028da4ec5eb3f1b8fef3dd59dd0478727b9470aa9f` (**PRESERVED**)  
**Task Classification Manifest**: [results/task_classification_manifest_129.json](results/task_classification_manifest_129.json)  
**Task Diagnostic Subset File**: [research/experiment_F_task_subset_25.jsonl](research/experiment_F_task_subset_25.jsonl)  
- **SHA-256**: `0c5bab3417605c026cfaa745ec66b322cf61e7961f767c98fb6744d663d14077` (742,437 bytes, 25 tasks)  

---

## 1. Resolution of the Symptom-Only Classification Discrepancy

### 1.1 Root-Cause Audit of the Two Historical Classifications
Our code audit of the workspace scripts established that the **93/129 (72.1%)** and **12/129 (9.3%)** figures did not arise from a counting error, but from **two distinct operational criteria**:

1. **Definition A: Structural Locator Absence (Experiment C & D Macro Classification: 93/129 = 72.09%)**:
   - *Script*: `research/analyze_localization_signals.py`
   - *Operational Rule*: Tested whether the issue text contained any structural locators:
     - Explicit `.py` file path (`13` tasks)
     - Full stack traceback with line references (`18` tasks)
     - Explicit function or class definition signature (`26` tasks)
   - *Outcome*: 36 tasks (27.91%) contained at least one structural locator; the remaining **93 tasks (72.09%) were behavioral bug reports** lacking any structural location pointer.
2. **Definition B: Zero-Code-Token Absence (E1 Lexical Regex Classification: 12/129 = 9.30%)**:
   - *Script*: `research/run_retrieval_comparison.py`
   - *Operational Rule*: Tested whether `extract_code_identifiers()` matched **literally zero code-like regex tokens** (no backticks, no CamelCase, no snake_case).
   - *Outcome*: Only 12 tasks had literally zero code tokens. The other 81 symptom tasks contained incidental snake_case parameter names (e.g., `convert_underscores`, `allow_origins`) which describe behavioral symptoms but provide zero structural location information.

### 1.2 Mutually Exclusive, Partitioned Benchmark Population ($N=129$)
To eliminate ambiguity, [results/task_classification_manifest_129.json](results/task_classification_manifest_129.json) partitions all 129 tasks into **three mutually exclusive categories**:

```mermaid
flowchart TD
    All["All 129 Competition Tasks"] --> C1{"Does gold patch create new files?"}
    C1 -- "Yes" --> N1["1. NEW_FILE: 11 tasks (8.53%)<br>(Requires file creation tool)"]
    C1 -- "No" --> C2{"Does issue contain structural locators?<br>(.py file, traceback, def/class syntax)"}
    C2 -- "Yes" --> N2["2. EXPLICIT_LOCATED: 34 tasks (26.36%)<br>(Modifies existing files; structural locator present)"]
    C2 -- "No" --> N3["3. SYMPTOM_BEHAVIORAL: 84 tasks (65.12%)<br>(Modifies existing files; behavioral symptoms only)"]
```

| Primary Category | Population Count ($N_c$) | Population Share | Operational Definition |
| :--- | :---: | :---: | :--- |
| **`NEW_FILE`** | **11** | **8.53%** | Reference fix creates brand-new source files (`--- /dev/null`). |
| **`EXPLICIT_LOCATED`** | **34** | **26.36%** | Fix modifies existing files; issue text explicitly names `.py` file, traceback, or `def`/`class` signature. |
| **`SYMPTOM_BEHAVIORAL`** | **84** | **65.12%** | Fix modifies existing files; issue text provides only symptoms, unexpected outputs, or feature requests. |
| **Total Population** | **129** | **100.00%** | Full, mutually exclusive partition ($11 + 34 + 84 = 129$). |

*(Note: Adding the 9 new-file tasks that also lack structural locators to the 84 behavioral tasks gives exactly the 93 macro-symptom tasks reported in Experiment C & D).*

---

## 2. Sampling Methodology, Selection Audit & Limitations

### 2.1 Audit of the 25-Task Selection Procedure
We audited `research/select_stratified_eval_set.py` to identify the precise mechanism by which the 25 tasks were chosen:

1. **Selection Type**: **PURPOSIVE / TARGETED EXPERT SELECTION** (supplemented by sequential slicing), **NOT** probability-based random stratified sampling.
2. **Procedure**:
   - `NEW_FILE` tasks: Hand-curated 4 specific instance IDs (`fastapi_15661`, `fastapi_15280`, `fastapi_14978`, `rich_3930`) plus 1 additional new-file task (`fastapi_15030`) pulled from sequential slicing, totaling 5 tasks (20.0% of sample vs 8.53% in population).
   - `SYMPTOM_BEHAVIORAL` tasks: Hand-curated 3 specific symptom tasks (`fastapi_14962`, `fastapi_14609`, `fastapi_14487`) to stress-test semantic retrieval routing, plus 14 additional symptom tasks pulled from the front of the repository lists, totaling 17 tasks (68.0% of sample vs 65.12% in population).
   - `EXPLICIT_LOCATED` tasks: 3 tasks (`fastapi_15588`, `rich_4070`, `rich_4079`) pulled from the repository lists as basic sanity checks (12.0% of sample vs 26.36% in population).
3. **Random Seed**: **None**. No pseudo-random number generator (`random.seed()`) was used. Tasks were selected by targeted ID matching and sequential head slicing (`[:7]`, `[:8]`, `[:3]`).
4. **Inclusion Probabilities**: Tasks within strata did **not** have known, uniform, non-zero random inclusion probabilities ($p_i \neq n_c / N_c$).

### 2.2 Complete Task Manifest of the 25-Task Diagnostic Pilot
The 25 tasks and their diagnostic rationale are preserved exactly in [research/experiment_F_task_subset_25.jsonl](research/experiment_F_task_subset_25.jsonl) (SHA-256: `0c5bab3417605c026cfaa745ec66b322cf61e7961f767c98fb6744d663d14077`):

| # | Instance ID | Repository | Category | Structural Locators | Code Tokens | Diagnostic Purpose |
| :-: | :--- | :--- | :--- | :-: | :-: | :--- |
| 1 | `fastapi_15661` | `fastapi/fastapi` | `NEW_FILE` | None | 0 | Test Patcher restored `write_file` (Zero code tokens) |
| 2 | `fastapi_15280` | `fastapi/fastapi` | `NEW_FILE` | `def/cls` | 14 | Test Patcher restored `write_file` (With signature) |
| 3 | `fastapi_14978` | `fastapi/fastapi` | `NEW_FILE` | None | 18 | Test Patcher restored `write_file` (Doc/tutorial fix) |
| 4 | `fastapi_14962` | `fastapi/fastapi` | `SYMPTOM_BEHAVIORAL` | None | 0 | Test Explorer semantic routing (Zero code tokens) |
| 5 | `fastapi_14609` | `fastapi/fastapi` | `SYMPTOM_BEHAVIORAL` | None | 0 | Test Explorer semantic routing (Zero code tokens) |
| 6 | `fastapi_14487` | `fastapi/fastapi` | `SYMPTOM_BEHAVIORAL` | None | 0 | Test Explorer semantic routing (Zero code tokens) |
| 7 | `fastapi_15588` | `fastapi/fastapi` | `EXPLICIT_LOCATED` | `traceback` | 27 | Sanity check: traceback symbol retrieval |
| 8 | `fastapi_15589` | `fastapi/fastapi` | `SYMPTOM_BEHAVIORAL` | None | 48 | Test Explorer semantic routing (Behavioral bug) |
| 9 | `fastapi_15030` | `fastapi/fastapi` | `NEW_FILE` | None | 0 | Test Patcher restored `write_file` (Zero code tokens) |
| 10 | `fastapi_14964` | `fastapi/fastapi` | `SYMPTOM_BEHAVIORAL` | None | 2 | Test Explorer semantic routing (Behavioral bug) |
| 11 | `fastapi_15023` | `fastapi/fastapi` | `SYMPTOM_BEHAVIORAL` | None | 3 | Test Explorer semantic routing (Behavioral bug) |
| 12 | `fastapi_14986` | `fastapi/fastapi` | `SYMPTOM_BEHAVIORAL` | None | 1 | Test Explorer semantic routing (Behavioral bug) |
| 13 | `fastapi_14258` | `fastapi/fastapi` | `SYMPTOM_BEHAVIORAL` | None | 11 | Test Explorer semantic routing (Behavioral bug) |
| 14 | `rich_3930` | `Textualize/rich` | `NEW_FILE` | None | 20 | Test Patcher restored `write_file` (Rich component) |
| 15 | `rich_4070` | `Textualize/rich` | `EXPLICIT_LOCATED` | `py, tb, def/cls` | 18 | Sanity check: multi-locator exact matching |
| 16 | `rich_4077` | `Textualize/rich` | `SYMPTOM_BEHAVIORAL` | None | 24 | Test Explorer semantic routing (Render/style bug) |
| 17 | `rich_4079` | `Textualize/rich` | `EXPLICIT_LOCATED` | `traceback` | 14 | Sanity check: Rich traceback localization |
| 18 | `rich_4076` | `Textualize/rich` | `SYMPTOM_BEHAVIORAL` | None | 16 | Test Explorer semantic routing (Render/style bug) |
| 19 | `rich_4075` | `Textualize/rich` | `SYMPTOM_BEHAVIORAL` | None | 17 | Test Explorer semantic routing (Render/style bug) |
| 20 | `rich_4006` | `Textualize/rich` | `SYMPTOM_BEHAVIORAL` | None | 15 | Test Explorer semantic routing (Render/style bug) |
| 21 | `rich_3718` | `Textualize/rich` | `SYMPTOM_BEHAVIORAL` | None | 20 | Test Explorer semantic routing (Render/style bug) |
| 22 | `rich_3934` | `Textualize/rich` | `SYMPTOM_BEHAVIORAL` | None | 12 | Test Explorer semantic routing (Render/style bug) |
| 23 | `requests_7505` | `psf/requests` | `SYMPTOM_BEHAVIORAL` | None | 9 | Test Requests HTTP behavioral handling |
| 24 | `requests_7502` | `psf/requests` | `SYMPTOM_BEHAVIORAL` | None | 11 | Test Requests HTTP behavioral handling |
| 25 | `requests_7433` | `psf/requests` | `SYMPTOM_BEHAVIORAL` | None | 8 | Test Requests HTTP behavioral handling |

### 2.3 Methodological Consequence: Diagnostic Estimate vs. Unbiased Population Parameter
Because the sample was selected purposively to over-represent critical stress points (new-file generation and symptom-only tasks), standard design-based Horvitz-Thompson unbiasedness does **not** hold.
- **Reporting Protocol**: Post-stratified calculations $\hat{P}_{\text{weighted}} = \sum w_c \hat{P}_c$ will be explicitly presented as a **DIAGNOSTIC PROJECTION**, **NOT** an unbiased estimate of the 129-task population parameter.
- **Weights Used for Diagnostic Reweighting**:
  $$w_{\text{new}} = \frac{11}{129} \approx 0.085271, \quad w_{\text{explicit}} = \frac{34}{129} \approx 0.263566, \quad w_{\text{symptom}} = \frac{84}{129} \approx 0.651163$$
- **Corrected Repository Proportions**:
  - Sample ($N=25$): **FastAPI: 52.0% (13/25)**, **Rich: 36.0% (9/25)**, **Requests: 12.0% (3/25)**.
  - Population ($N=129$): FastAPI: 51.94% (67/129), Rich: 37.21% (48/129), Requests: 10.08% (13/129), HTTPX: 0.78% (1/129).

### 2.4 Separation of Concerns: Proposed Future Experiment G
To maintain strict scientific integrity without modifying or regenerating the frozen 25-task pilot dataset (`0c5bab34...`):
- **Experiment F**: Retains the existing 25-task purposive pilot as an **enriched diagnostic stress test**.
- **Experiment G (Proposed for Future Protocol)**: If an unbiased population parameter estimate is required, a separate formal experiment will be executed using true probability-based stratified random sampling (with documented PRNG seed, e.g. `seed=42`, and explicit Horvitz-Thompson sampling weights).

---

## 3. Revised Statistical Analysis: Diagnostic Pilot Framing & Limitations ($N=25$)

### 3.1 Pilot Characterization: Diagnostic Screen, Not Definitive Trial
With $N=25$, Experiment F is characterized strictly as an **exploratory diagnostic pilot screen**. It is designed to detect severe structural bugs, clean sweeps, or catastrophic failures. It is **underpowered for detecting small or moderate improvements**.

### 3.2 Exact McNemar Test Formulation & Correction
Let the paired binary outcomes across the $N=25$ tasks be summarized as:

| | Candidate E1 Pass ($Y_{\text{E1}} = 1$) | Candidate E1 Fail ($Y_{\text{E1}} = 0$) | Total |
| :--- | :---: | :---: | :---: |
| **Baseline Pass ($Y_{\text{base}} = 1$)** | $n_{11}$ (Concordant Pass) | $b = n_{10}$ (Baseline-Only Win) | $n_{1\cdot}$ |
| **Baseline Fail ($Y_{\text{base}} = 0$)** | $c = n_{01}$ (E1-Only Win) | $n_{00}$ (Concordant Fail) | $n_{0\cdot}$ |
| **Total** | $n_{\cdot 1}$ | $n_{\cdot 0}$ | $N = 25$ |

Under $H_0: P(Y_{\text{E1}}=1) = P(Y_{\text{base}}=1)$, inference is conditioned on the total discordant pairs $D = b + c$. The exact two-sided binomial p-value is:
$$p = 2 \times \sum_{k=0}^{\min(b,c)} \binom{D}{k} (0.5)^D \quad (\text{for } b \neq c, \text{ capped at } 1.0)$$

#### Correction of Net Improvement Significance
A net improvement of 4 tasks out of 25 does **NOT** automatically establish statistical significance:
- **4 E1 wins, 0 baseline wins ($D=4, \text{Net}=+4$)**: $p = 2 \times (0.5)^4 = \mathbf{0.12500}$ (**NOT significant** at $\alpha=0.05$).
- **5 E1 wins, 0 baseline wins ($D=5, \text{Net}=+5$)**: $p = 2 \times (0.5)^5 = \mathbf{0.06250}$ (**NOT significant** at $\alpha=0.05$).
- **6 E1 wins, 0 baseline wins ($D=6, \text{Net}=+6$)**: $p = 2 \times (0.5)^6 = \mathbf{0.03125}$ (**Statistically significant** at $\alpha=0.05$).
- **7 E1 wins, 1 baseline win ($D=8, \text{Net}=+6$)**: $p = 2 \times (1 + 8) \times (0.5)^8 = \mathbf{0.07031}$ (**NOT significant**).
- **8 E1 wins, 1 baseline win ($D=9, \text{Net}=+7$)**: $p = 2 \times (1 + 9) \times (0.5)^9 = \mathbf{0.03906}$ (**Statistically significant**).
- **8 E1 wins, 2 baseline wins ($D=10, \text{Net}=+6$)**: $p = 2 \times (1 + 10 + 45) \times (0.5)^{10} = \mathbf{0.10938}$ (**NOT significant**).

**Conclusion**: At $N=25$, statistical significance at $\alpha = 0.05$ strictly requires $D \ge 6$ discordant tasks with a decisive, near-unanimous split ($6-0, 7-0, 8-1$, or $9-1$).

### 3.3 Prospective Power Analysis at $N=25$
To formally document the limitations of $N=25$, we computed the exact prospective power across plausible population discordant rates $(p_{01}, p_{10})$:

$$\text{Power}(N=25, p_{01}, p_{10}) = \sum_{d=0}^{25} \binom{25}{d} p_D^d (1 - p_D)^{25-d} \sum_{k=0}^{d} \binom{d}{k} \pi^k (1-\pi)^{d-k} \cdot \mathbb{I}[p_{\text{exact}}(k, d) \le 0.05]$$
where $p_D = p_{01} + p_{10}$ and $\pi = \frac{p_{01}}{p_D}$:

| Plausible Scenario | $P(\text{E1}=1, \text{Base}=0)$ | $P(\text{Base}=1, \text{E1}=0)$ | Net Advantage ($\Delta$) | Prospective Power ($\alpha=0.05$) | Interpretation |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Conservative Improvement** | 0.08 | 0.04 | +0.04 (+1 task) | **0.6%** | Severely underpowered |
| **Moderate Improvement** | 0.12 | 0.04 | +0.08 (+2 tasks) | **3.3%** | Severely underpowered |
| **Substantial Improvement** | 0.16 | 0.04 | +0.12 (+3 tasks) | **9.6%** | Severely underpowered |
| **Large Improvement** | 0.20 | 0.04 | +0.16 (+4 tasks) | **19.6%** | Low power |
| **Very Large Improvement** | 0.24 | 0.04 | +0.20 (+5 tasks) | **32.0%** | Moderate power |
| **Diagnostic Edge Sweep** | 0.24 | 0.00 | +0.24 (+6 tasks) | **57.7%** | Clean sweep needed |

This demonstrates that Experiment F cannot reliably detect marginal competition improvements. It will be reported as an exploratory diagnostic screen, not a definitive statistical verdict.

### 3.4 Interval Estimation: Newcombe's Method 10 for Paired Proportions
To report paired differences without relying on asymptotic normal approximations that fail at $N=25$, we utilize **Newcombe's Method 10 for Paired Binomial Proportions** (Newcombe, R. G. 1998. *Improved Confidence Intervals for the Difference Between Binomial Proportions Based on Paired Data*. Statistics in Medicine 17: 2635–2650):

- **Coverage Characterization**: This produces a **nominal 95% confidence interval** (exact coverage is not claimed, as binomial discreteness prevents strictly uniform coverage).
- **Mathematical Formulation**:
  Let $\hat{p}_1 = \frac{a+c}{N}$, $\hat{p}_2 = \frac{a+b}{N}$, and $\hat{\theta} = \hat{p}_1 - \hat{p}_2 = \frac{c - b}{N}$.
  Compute individual Wilson score limits $(l_1, u_1)$ for $p_1$ and $(l_2, u_2)$ for $p_2$ at $z = 1.95996$:
  $$l_i, u_i = \frac{2 N \hat{p}_i + z^2 \mp z \sqrt{z^2 + 4 N \hat{p}_i (1 - \hat{p}_i)}}{2 (N + z^2)}$$
  Compute the sample correlation between proportions $\hat{\phi}$:
  $$\hat{\phi} = \frac{a d - b c}{\sqrt{(a+b)(c+d)(a+c)(b+d)}} \quad (\text{if denominator } > 0, \text{ else } 0)$$
  The lower limit $L$ and upper limit $U$ of the paired difference $\theta$ are:
  $$L = \hat{\theta} - \sqrt{(\hat{p}_1 - l_1)^2 - 2 \hat{\phi} (\hat{p}_1 - l_1) (u_2 - \hat{p}_2) + (u_2 - \hat{p}_2)^2}$$
  $$U = \hat{\theta} + \sqrt{(u_1 - \hat{p}_1)^2 - 2 \hat{\phi} (u_1 - \hat{p}_1) (\hat{p}_2 - l_2) + (\hat{p}_2 - l_2)^2}$$
- **Software Implementation**: Verified and implemented in `research/compute_statistical_power.py`.

---

## 4. Kaggle GPU Quota Accounting Uncertainty & Conservative Bounds

### 4.1 Audit of the Multiplier Formula: UNKNOWN Mechanism
The previous draft assumed:
$$\text{Billed GPU-Hours} = \text{Wall-Clock Hours} \times 4\text{ GPUs}$$
Our audit revealed that Kaggle's public documentation does not definitively specify whether notebook sessions on multi-GPU instances (e.g. 4x NVIDIA L4) deduct strictly elapsed session wall-clock hours or aggregate device-hours against the weekly 30-hour allowance.

Because live runtime telemetry is required to verify the exact platform deduction rule, the billing mechanism is formally classified as **UNKNOWN / UNCONFIRMED**.

### 4.2 Conservative Resource & Quota Bounds
Rather than asserting 8.33 GPU-hours as an established fact, we report rigorous upper and lower bounds:

| Accounting Model | Multiplier | Tier 1 Pilot Wall-Clock Time | Quota Deducted | % of 30-Hour Quota | Status |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Lower Bound (Session Wall-Clock Time)** | $1.0\times$ | 2.08 hours (125 min) | **2.08 Hours** | **6.9%** | **SAFE** (Leaves 27.92 hrs) |
| **Upper Bound (Device-Hour Deduction)** | $4.0\times$ | 2.08 hours (125 min) | **8.33 GPU-Hours** | **27.8%** | **SAFE** (Leaves 21.67 hrs) |
| **Full 129 Benchmark (Worst-Case 4x)** | $4.0\times$ | 10.75 hours (645 min) | **43.0 GPU-Hours** | **143.3%** | **FATAL QUOTA OVERFLOW** |

**Conclusion**: Even under the most pessimistic upper-bound assumption (4x device-hour deduction = 8.33 GPU-hours), the 25-task pilot consumes less than 28% of the weekly quota, ensuring the account will not be locked. However, running all 129 tasks is completely unfeasible under the upper-bound model.

---

## 5. Experimental Tracks: Clarification of Packaged vs. Controlled Comparisons

Both submission archives are verified intact and will not be altered on disk:
- **Baseline Archive (`submission_022.zip`)**:
  - SHA-256: `5de600fcad28892028295fcbca68e365049ba988d541ddc0665b683d046201a2`
  - Packaged Sampling: `temperature: 0.2`, `top_p: 0.95`, `thinking_budget: 4096`, `include_thoughts: true`.
- **Candidate E1 Archive (`E1.zip`)**:
  - SHA-256: `5ba11502e625059b702c685565e4adc90ee77f9e98e3ed12adb5875ae3d38ad8`
  - Packaged Sampling: `temperature: 0.0`, `top_p: 0.95`, `top_k: 64`, `thinking_budget: 1024`.

To ensure scientific honesty, the evaluation plan strictly distinguishes two evaluation tracks:

### 5.1 Track 1: Packaged-as-Submitted System Evaluation (Native CLI Mode)
- **Execution**: Evaluates `submission_022.zip` and `E1.zip` strictly as packaged, using the native `swegemma` CLI execution path.
- **Scientific Nature**: This is a **system-level comparison** representing exact real-world Kaggle submission performance.
- **Crucial Distinction**: Because internal sampling parameters differ (`temp=0.2, budget=4096` vs `temp=0.0, budget=1024`), **Track 1 MUST NOT be described as an architecture-only comparison**. It measures joint architecture-plus-sampling performance.

### 5.2 Track 2: Controlled Architecture Isolation (In-Memory Driver Override)
- **Execution**: Evaluates both candidates with identical sampling parameters (`temperature: 0.0`, `top_p: 0.95`, `top_k: 64`, `thinking_budget: 1024`) via an in-memory monkeypatch in the custom evaluation harness driver during agent initialization (`agent.generate_content_config = ...`).
- **Scientific Nature**: This isolates the pure effect of the multi-agent architecture (Lead Architect removal, semantic retrieval routing, restored `write_file`) holding all LLM hyperparameters strictly constant.
- **Integrity**: Neither zip file on disk is modified.

---

## 6. Comprehensive Integrity & Checksum Manifest

```text
========================================================================================================
Archive / File Manifest                                 SHA-256 Checksum                                  Status
--------------------------------------------------------------------------------------------------------
backup_022_baseline/submission_022.zip                  5de600fcad28892028295fcbca68e365049ba988d541ddc0665b683d046201a2 100% Frozen
experiments/experiment_E_combined/E1.zip                5ba11502e625059b702c685565e4adc90ee77f9e98e3ed12adb5875ae3d38ad8 Validated
experiments/experiment_D_specialization/D4.zip          e2e9aab673f8a0ac1e2658028da4ec5eb3f1b8fef3dd59dd0478727b9470aa9f Preserved
research/experiment_F_task_subset_25.jsonl              0c5bab3417605c026cfaa745ec66b322cf61e7961f767c98fb6744d663d14077 Verified Intact
results/task_classification_manifest_129.json           (Full 129-task category partition manifest)      Verified Intact
========================================================================================================
```

- Task Subset Path: [research/experiment_F_task_subset_25.jsonl](research/experiment_F_task_subset_25.jsonl)
- Task Subset Size: 742,437 bytes
- Task Subset Checksum: `0c5bab3417605c026cfaa745ec66b322cf61e7961f767c98fb6744d663d14077`
- **Zero Kaggle Submissions**: No submissions or external API calls will be made.

---

## 7. Review & Status

**CURRENT STATUS: LOCKED**  
Zero GPUs have been launched, no Kaggle sessions are running, and zero Kaggle submissions have been initiated.

This document and manifest are submitted for human review. No execution authorization is requested at this stage.
