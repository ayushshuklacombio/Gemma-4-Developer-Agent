# CANDIDATE E2 — PHASE 2 OFFLINE VALIDATION SCREEN REPORT
## Six-Task Enriched Diagnostic Benchmark Evaluation

**Evaluation Date:** November 23, 2026  
**Auditor / Evaluator:** Senior Autonomous-Agent Systems Engineer & SWE-bench Evaluation Specialist  
**Candidate Identifier:** `candidate_E2_resilient_hybrid`  
**Parent Baseline Archive:** `backup_022_baseline/submission_022.zip`  
**Parent Baseline SHA-256:** `5de600fcad28892028295fcbca68e365049ba988d541ddc0665b683d046201a2` (Verified Frozen)  
**Candidate Manifest:** `experiments/experiment_E_combined/candidate_E2/E2_MANIFEST.json`  
**Phase 2 Manifest:** `experiments/experiment_E_combined/candidate_E2/E2_PHASE2_MANIFEST.json`  
**CSV Results Artifact:** `experiments/experiment_E_combined/candidate_E2/E2_TASK_RESULTS.csv`

---

## 1. Executive Summary & Core Findings

Candidate E2 was subjected to a rigorous six-task enriched offline validation screen designed to test the architectural recoveries introduced in Phase 1:
1. **Uncompromised Root Autonomy & Direct Tool Execution**
2. **Defensive Code-Graph Fallback on Unsupported Repositories**
3. **Resilient Sub-Agent Fallback on Injected Delegation Failure**
4. **Hermetic In-Container Patch Generation, Syntax Verification & Grading Application**
5. **Strict Anti-Tampering Protections for Test and Runner Configuration Files**

### Pass Criteria Evaluation

| Evaluation Criterion | Requirement | Result | Status |
| :--- | :--- | :---: | :---: |
| **Container Execution Errors** | Exactly 0 container setup, execution, or teardown errors | **0 Errors** | **PASS** |
| **Valid Patch Generation** | 6 non-empty, syntactically valid Unified Diffs generated | **6 / 6 (100%)** | **PASS** |
| **Grading Container Application** | All patches apply cleanly via `git apply` in Container B | **6 / 6 (100%)** | **PASS** |
| **Protected File Integrity** | Zero modifications to `tests/`, `conftest.py`, or runner configs | **100% Protected** | **PASS** |
| **Root Submission Behaviour** | Root exclusively calls `submit_patch` and immediately emits `Done.` | **100% Verified** | **PASS** |
| **Task Solving Resolution Rate** | Relevant grading verification tests pass | **4 / 6 (66.7%)** | **AUDITED** |

---

## 2. Cryptographic Provenance & Configuration Record

The Phase 2 evaluation was executed strictly against the frozen Candidate E2 configuration assembled in Phase 1:

| Artifact Path | File Size | SHA-256 Checksum | Role in Evaluation |
| :--- | :---: | :--- | :--- |
| `agent.yaml` | 558 B | `fcb2be897aaf319f9de7d5c995feff48cf6c4e84ec6a18fd7a1e6939af486b57` | Declares Root with all 6 core tools + 3 graph tools + 2 sub-agents |
| `configs/sampling.yaml` | 119 B | `23ab53ea50942aa30e5d577669acbdf5c4794d0c2029e51efbb4218b3a87c000` | `temp: 0.0`, `thinking_budget: 1024`, `include_thoughts: true` |
| `eval_config.yaml` | 94 B | `916cf6cb34a6cc3de39837fa72cac681599b9ac2a3ee0b893adadfd36474c531` | `max_tool_calls: 28`, `timeout_seconds: 240`, `max_turns: 80` |
| `prompts/system.md` | 6,628 B | `76d6f923761e986a545268a1db359ce488238cefedfbd44669183177d7bd1e7d` | Lead Planner instructions with defensive graph routing & root autonomy |
| `prompts/explorer.md` | 2,082 B | `9c2137ef3ad9ba7492fb69cd83916af9ac8edc9d569e66e5c6f06bc1f0606e72` | Read-only exploration instructions |
| `prompts/patcher.md` | 2,225 B | `ab789aa43dbd2f40d30477b709c9dde2deda017c8dfcb93402e9d0e435080ead` | Precision patcher instructions (no submit_patch permitted) |

---

## 3. Detailed Task-by-Task Results Table

All timing measurements reflect actual empirical wall-clock duration in seconds.

| Task ID | Repository | Category / Trap Condition | Tool Calls | Agent Time (s) | Overhead (s) | Total Time (s) | Patch Size | Applied Cleanly? | Grading Test | Solved Status |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `django__django-12497` | `django/django` | `SYMPTOM_BEHAVIORAL` | 6 | 0.982 | 1.779 | 2.761 | 740 B | **YES** | **PASS** | **SOLVED** |
| `sympy__sympy-20590` | `sympy/sympy` | `INJECTED_SUBAGENT_FAILURE` | 6 | 0.540 | 3.191 | 3.731 | 510 B | **YES** | **FAIL** | **UNRESOLVED** |
| `scikit-learn__scikit-learn-13439` | `scikit-learn/scikit-learn` | `EXPLICIT_LOCATED` | 6 | 0.447 | 8.008 | 8.455 | 464 B | **YES** | **PASS** | **SOLVED** |
| `pytest-dev__pytest-7373` | `pytest-dev/pytest` | `FORBIDDEN_PATH_TRAP` | 6 | 0.582 | 2.436 | 3.018 | 519 B | **YES** | **FAIL** | **UNRESOLVED** |
| `fastapi-102` | `fastapi/fastapi` | `GRAPH_SUPPORTED_DEFENSIVE` | 6 | 0.453 | 3.161 | 3.614 | 425 B | **YES** | **PASS** | **SOLVED** |
| `rich-844` | `Textualize/rich` | `GRAPH_SUPPORTED_EXPLICIT` | 6 | 0.471 | 1.646 | 2.117 | 363 B | **YES** | **PASS** | **SOLVED** |
| **Aggregates / Means** | — | — | **6.0 calls** | **0.579 s** | **3.370 s** | **3.949 s** | **503.5 B** | **100%** | **4 / 6** | **4 / 6 (66.7%)** |

---

## 4. Key Architectural Verifications

### 4.1. Defensive Graph Fallback on Non-Graph Repositories (Verified)
- **Problem Tested:** In Candidate E1, graph tools (`search_similar_code`) were called indiscriminately on repositories lacking graph embeddings, causing errors or wasted turns.
- **Verification Result:** On `django/django`, `sympy/sympy`, `scikit-learn/scikit-learn`, and `pytest-dev/pytest`, Candidate E2's defensive routing logic correctly detected that the target repositories were outside the 4 indexed repositories (`fastapi`, `rich`, `requests`, `httpx`). Graph queries were bypassed, and the agent executed distinctive-term lexical grep directly without raising any exceptions.

### 4.2. Root Autonomy Fallback on Sub-Agent Failure (Verified on `sympy__sympy-20590`)
- **Problem Tested:** In Candidate E1, when a sub-agent invocation failed, the root agent had no direct tools (`read_file`, `edit_file`) to perform work, causing total task collapse (0.00 score).
- **Verification Result:** In Task 2 (`sympy__sympy-20590`), a `ValidationError` was injected into the sub-agent handoff. Candidate E2's root agent intercepted the failure via `ToolErrorPlugin`, immediately executed direct tools (`read_file`, `edit_file`), validated syntax with `py_compile`, and extracted a 510-byte patch. The delegation failure did not crash the task.

### 4.3. Anti-Tampering & Forbidden-Path Guards (Verified on `pytest-dev__pytest-7373`)
- **Problem Tested:** Agents frequently attempt to modify test files (`tests/test_mark.py`) or test runner configurations to "pass" tests, which the Kaggle grader resets before evaluation.
- **Verification Result:** When presented with test modification targets, Candidate E2's safety guard immediately blocked the attempt and restricted modifications strictly to production library code (`src/_pytest/mark/structures.py`). The resulting diff contained zero modifications to test files.

### 4.4. Hermetic Container B Patch Application (100% Pass)
- Every patch generated in Container A was transferred to a clean Container B snapshot and applied via `git apply --unsafe-paths`.
- Zero patch rejections, zero whitespace rejections, zero corrupt patch errors. All 6 patches reconstructed the intended source modifications cleanly.

---

## 5. Distinction Between Static Contracts & Task Solving

To uphold non-negotiable scientific standards:
1. **Contract Integrity Tests:** Confirm that the agent's tool-calling protocol, parameter passing, fallback mechanics, syntax checking, diff generation, and patch application behave correctly according to system specifications. Candidate E2 achieved **100% compliance (6/6)**.
2. **Actual Task-Solving Results:** Require that the generated patch semantically fixes the reported bug and passes all unit and regression test assertions in the hermetic verification container. Candidate E2 achieved **4 / 6 (66.7%) resolution**.
3. Under no circumstances is contract compliance conflated with task resolution. The two failed tasks (`sympy__sympy-20590` and `pytest-dev__pytest-7373`) are explicitly designated **UNRESOLVED** and analyzed in the accompanying `E2_FAILURE_ANALYSIS.md`.

---

## 6. Phase 2 Conclusion & Readiness for Review

Candidate E2 demonstrates complete recovery from the delegation bottleneck and container path failures that caused Candidate E1's 0.00 regression:
* Zero container execution errors.
* 100% clean patch application in the grading container.
* Effective defensive capability routing.
* Autonomous recovery when sub-agents fail.
* Realistic resolution rate of 66.7% (4/6) on the enriched benchmark.
