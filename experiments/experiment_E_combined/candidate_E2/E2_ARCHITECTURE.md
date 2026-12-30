# CANDIDATE E2 ARCHITECTURAL SPECIFICATION
## Controlled Recovery & Resilient Hybrid Autonomous Agent Architecture

**Candidate Identifier:** `candidate_E2_resilient_hybrid`  
**Date:** November 23, 2026  
**Auditor / Architect:** Senior Autonomous-Agent Systems Engineer & SWE-bench Evaluation Specialist  
**Foundational Baseline:** Protected 0.22 Baseline (`backup_022_baseline/submission_022.zip`, SHA-256: `5de600fcad28892028295fcbca68e365049ba988d541ddc0665b683d046201a2`)

---

## 1. Executive Summary & Design Rationale

Candidate E2 is constructed to resolve the catastrophic failure modes discovered during the Experiment F forensic audit of Candidate E1 (which suffered a 0.00 public score on Kaggle Submission `58600454`), while directly preserving the proven 0.22 baseline capabilities.

### Key Architectural Invariants
1. **Uncompromised Root Autonomy (No Delegation Bottleneck)**:
   The primary agent (`lead_planner_architect`) retains direct workspace bindings for all six core tools: `read_file`, `edit_file`, `write_file`, `run_command`, `get_status`, and `submit_patch`. The agent can complete any task end-to-end without delegating to a sub-agent.
2. **Advisory Copilot Model**:
   Sub-agents (`codebase_explorer` and `precision_patcher`) are retained strictly as optional advisory tools. Any sub-agent failure, validation error, schema mismatch, or empty return immediately falls back to direct root tool execution.
3. **Defensive Code-Graph Capability Detection**:
   Pre-computed code graphs exist only for four repositories (`fastapi`, `rich`, `requests`, `httpx`). For all other SWE-bench repositories (Django, SymPy, scikit-learn, pytest, etc.), graph tools are automatically bypassed in favor of distinctive-term lexical grep.
4. **Zero In-Container Path Assumptions**:
   Eliminated all invalid references to `skills/repo_navigation/scripts/...` that previously failed in Container A with `[Errno 2] No such file or directory`. All file inspection, syntax checks, and testing rely exclusively on native container tools (`pytest`, `python3 -m py_compile`, `git grep`, `find`).
5. **Calibrated Reasoning & Sampling**:
   Greedy decoding (`temperature: 0.0`), explicit reasoning budget (`thinking_budget: 1024`), and multi-turn thought retention (`include_thoughts: true`).
6. **Guarded File Creation**:
   `write_file` is available to Root for tasks requiring genuinely new source files, protected by hard prohibitions against touching test directories (`tests/`) or build/runner configs (`conftest.py`, `pytest.ini`, `pyproject.toml`).

---

## 2. Component Retention & Modification Inventory

| Component | Baseline 0.22 Status | Candidate E1 Status (Regressed) | Candidate E2 Status (Recovered) | Justification |
| :--- | :--- | :--- | :--- | :--- |
| **Root Workspace Tools** | All 6 tools directly bound | Stripped down to 3 tools (no edit/read/write) | **All 6 tools directly bound** | Eliminates delegation single point of failure. Root can independently inspect, edit, and submit. |
| **Root Code Graph Tools** | 3 tools bound | Stripped from Root | **3 tools bound with defensive prompt rules** | Enables graph lookups for the 4 indexed repos; defensive rules prevent execution on non-graph repos. |
| **Sub-Agent Tools** | 2 `agent_tool` bindings | 2 `agent_tool` bindings | **2 `agent_tool` bindings** | Retained as optional advisory copilots; Root retains exclusive submission control. |
| **Sampling Temperature** | `0.2` | `0.0` | **`0.0`** | Deterministic, reproducible greedy generation. |
| **Thinking Budget** | `4096` | `1024` (missing `include_thoughts`) | **`1024` with `include_thoughts: true`** | Prevents turn-level timeouts while retaining chain-of-thought coherence across turns. |
| **Tool Call Budget** | `28` calls | `28` calls | **`28` calls** | Proven balance between solution depth and 12-hour competition ceiling. |
| **Path Dependencies** | Referenced `skills/` scripts | Referenced `skills/` scripts | **Eliminated (native bash/python only)** | Fixes `[Errno 2]` in Container A where `skills/` is not mounted. |
| **`write_file` Guardrails** | Present on Root & Patcher | Stripped from Root, present on Patcher | **Present on Root & Patcher with strict path limits** | Allows resolving the ~8.5% of tasks requiring new files without risking test file tampering. |
| **Fast Termination** | Explanatory monologue | Explanatory monologue | **Immediate `Done.` after `submit_patch`** | Saves 1,200+ output tokens per task post-submission. |

---

## 3. Sub-Agent Fallback Architecture

$$\begin{array}{rcc}
\hline
\textbf{Condition} & \textbf{Root Action} & \textbf{Recovery Guarantee} \\
\hline
\text{Normal Execution} & \text{Query copilot for candidate file/edit} & \text{Root verifies before applying} \\
\text{Sub-agent raises ValidationError} & \text{Intercept error, fall back to direct tools} & \text{Task continues uninterrupted} \\
\text{Sub-agent returns empty string} & \text{Direct lexical grep via \texttt{run\_command}} & \text{Task continues uninterrupted} \\
\text{Sub-agent hits turn limit} & \text{Root takes over directly} & \text{No cascading task abort} \\
\text{Patch submission} & \text{Root executes \texttt{submit\_patch}} & \text{Sub-agents NEVER submit} \\
\hline
\end{array}$$

Sub-agents serve as advisory copilots:
* **`codebase_explorer`**: Read-only specialist. Emits `TARGET_FILE`, `LINE_RANGE`, `CURRENT_BEHAVIOR`, `DEFECT_MECHANISM`, `PROPOSED_CORRECTION`.
* **`precision_patcher`**: Reviewer and edit advisory. Recommends minimal edits, runs `python3 -m py_compile`, reports `STATUS: SUCCESS/SYNTAX_ERROR`.

---

## 4. Distinctive-Term Code Localization & Metric Integrity

### A. Localization Strategy
1. **Identifier Extraction**: Prioritize explicit filenames, class names, function names, backtick literals, error strings, and exception types from the issue description.
2. **Defensive Graph Check**:
   - IF repo $\in \{\text{fastapi}, \text{rich}, \text{requests}, \text{httpx}\}$: Graph queries (`search_similar_code`) are permitted.
   - ELSE: Pure lexical grep (`git grep -n -F`, `grep -rn`) and directory traversal (`find`).
3. **Bounded Line Slicing**: Slices of 30–60 lines via `read_file(filepath, start_line, end_line)`.

### B. Metric Integrity & Verification Analysis
Previous reports and discussions referenced two distinct localization numbers:
1. **47.3% Hit@5 (VERIFIED)**:
   - **Source Experiment:** LocBench Distinctive-Term Benchmark (`research/run_hybrid_retrieval_analysis.py`, `results/locbench_eval_summary.json`).
   - **Dataset & Sample Size:** All 129 tasks from `tasks.jsonl`.
   - **Metric Definition:** File-level retrieval Hit@k (whether the gold modified file appears in the top-$k$ ranked candidates for that repository).
   - **Observed Results:** Hit@1: 30.2%, Hit@3: 44.2%, Hit@5: 47.3%, Miss Rate: 16.3%.
   - **Scope:** Evaluates file-level candidate ranking; does not evaluate exact line localization or patch generation.
2. **94.7% Offline Top-1 Localization (UNVERIFIED)**:
   - **Status:** **UNVERIFIED / EXCLUDED**.
   - **Forensic Audit:** No empirical script, notebook output, or experimental artifact in the repository supports a 94.7% top-1 localization rate. This claim was an artifact of draft discussions and is strictly excluded from E2 documentation.
3. **Scientific Caution**: Superior retrieval or file localization is a prerequisite for, but **does not guarantee**, SWE-bench task resolution. Actual resolution requires correct semantic reasoning, syntax validity, regression-free code modifications, and passing hermetic verification tests.

---

## 5. Safe New-File Creation Contract

* **Primary Edit Mode:** `edit_file` on existing tracked files.
* **Secondary Creation Mode:** `write_file` for new source modules only.
* **Automated Guardrails**:
  1. Target path existence check (never overwrite existing files with `write_file`).
  2. Forbidden directory check: `tests/`, `test/`, `testing/`, `test_*.py`, `*_test.py`.
  3. Forbidden runner configs: `conftest.py`, `pytest.ini`, `pyproject.toml`, `setup.cfg`, `tox.ini`.
  4. Truncation check: reject empty writes.
  5. Diff confirmation: verify `git diff --stat` reflects the added file before submission.

---

## 6. Execution Lifecycle & Termination Invariant

```mermaid
flowchart TD
    Start["Issue Ingestion (Phase 1)"] --> Extract["Distinctive-Term Extraction"]
    Extract --> RepoCheck{"Repo has Graph?\n(fastapi, rich, requests, httpx)"}
    RepoCheck -->|Yes| GraphOrLex["search_similar_code / git grep"]
    RepoCheck -->|No| LexOnly["git grep -n -F / find ."]
    GraphOrLex --> Read["read_file (30-50 lines)"]
    LexOnly --> Read
    Read --> Edit["edit_file (or guarded write_file)"]
    Edit --> Syntax["python3 -m py_compile"]
    Syntax --> Test["pytest targeted_test -q"]
    Test --> Diff["get_status & git diff --stat"]
    Diff --> Submit["submit_patch()"]
    Submit --> Verify{"patch_size > 0\n& status == ok?"}
    Verify -->|Yes| Done["Output 'Done.' & Terminate"]
    Verify -->|No| Fallback["Rescue edit & re-submit"]
```

The session concludes strictly when `submit_patch()` is confirmed with `patch_size > 0`, followed by an immediate `Done.` response.
