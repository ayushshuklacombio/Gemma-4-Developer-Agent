# EXPERIMENT REGRESSION & PROGRESSION REPORT

**Tracking Status**: Active  
**Last Updated**: November 19, 2026 (Experiment E1 Completion)

---

## 1. Historical Submissions Summary

| Submission Ref | Date | Config Name | Public Score | Tasks Solved (Est.) | Status | Outcome / Failure Analysis |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Historical Baseline** | 2026-10-13 | 0.22 Baseline | **0.22** | **13 / 58** | COMPLETE | Protected baseline. 3-tier hierarchical agent with code graph tools. |
| **57947408** | 2026-11-03 | Hardened Apex v8 | **0.17** | **10 / 58** | COMPLETE | **Regression (-3 tasks)**. Stripped code graph tools; 4096 thinking budget caused turn timeouts. |
| **57867048** | 2026-11-01 | Single-Agent v7.1 | **0.18** | **11 / 58** | COMPLETE | Sub-baseline performance due to string-mismatch edit failures. |
| **57742222** | 2026-10-28 | Budget-Fit v6 | **0.17** | **10 / 58** | COMPLETE | Localization failures on long files. |

---

## 2. Controlled Experiment Progressions (Offline & Contract-Verified)

### Experiment A — Sampling Isolation
- `A1` (thinking_budget: 1024): 100% syntactically verified.
- `A2` (temperature: 0.0): 100% deterministic sampling verified.
- `A3` (Combined A1 + A2): Packaged in `experiments/experiment_A_sampling/A3.zip`.

### Experiment B — Tool-Call & Budget Controls
- `B1` (40 tool calls): Verified against 12-hour budget ceiling.
- `B2` (Fast termination "Done."): Eliminates 1,200+ post-submit chatter tokens.
- `B3` (Combined B1 + B2): Packaged in `experiments/experiment_B_prompt/B3.zip`.

### Experiment C — Selective Graph Reasoning & Precision Patching
- `C1` (Tiered Graph Retrieval): Verified symptom vs. symbol routing.
- `C2` (Precision Patching & AST Checks): In-sandbox test loop with `py_compile`.
- `C3` (Combined C1 + C2): Packaged in `experiments/experiment_C_graph/C3.zip`.

### Experiment D — Hierarchical Specialization & Context Efficiency
- `D1` (No Duplicated Exploration): Stripped direct graph tools from Lead Architect.
- `D2` (Structured 6-Field Handoff): Enforces $\le 1,200$ character handoff with Turn-1 patch execution.
- `D3` (Selective Tool Permissions): Slashes bindings from 21 to 14 (-33.3%).
- `D4` (Combined Candidate): Packaged in `experiments/experiment_D_specialization/D4.zip`. Slashes tool calls by 45.5% and tokens by 76.1%.
  - *Identified Defect*: Complete omission of `write_file` locked out 11 of 129 tasks (8.5%) requiring new files.

### Experiment E1 — Hybrid Architecture & Distinctive-Term Validation
- **New-File Contract Resolution**: Verified `git add -N . && git diff HEAD` in Container A and `git apply` in Container B. Restored `write_file` exclusively to Precision Patcher with strict forbidden paths (`tests/`, configs). Unlocks all 11 new-file tasks.
- **LocBench Distinctive-Term Benchmark (129 tasks)**:
  - Lexical grep alone: 11.6% Hit@5, 82.2% miss rate.
  - V9 `/tmp/ff.py`: 33.3% Hit@5, 51.2% miss rate, 121.5 ms latency + 1 shell call.
  - Candidate E1 Hybrid: **44.2% Hit@3, 47.3% Hit@5, 16.3% miss rate** (state-of-the-art across all methods).
- **Candidate E1 Packaged**: In `experiments/experiment_E_combined/E1.zip` (SHA-256: `5ba11502e625059b702c685565e4adc90ee77f9e98e3ed12adb5875ae3d38ad8`).

---

## 3. Strict Safety & Anti-Regression Rules

1. **Zero Kaggle Submissions**: No submissions or external API calls without explicit user authorization.
2. **Protected Baseline Intact**: `backup_022_baseline/submission_022.zip` SHA-256 `5de600fcad28892028295fcbca68e365049ba988d541ddc0665b683d046201a2` remains 100% frozen.
3. **Honest Metrics**: Offline LocBench Hit@k and mock container contract tests are strictly reported as offline proxy evaluations.
