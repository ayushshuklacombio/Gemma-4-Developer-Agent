# CANDIDATE E2 CHANGELOG
## Controlled Architectural Modifications Relative to Protected 0.22 Baseline

**Baseline Reference:** `backup_022_baseline/submission_022.zip`  
**Baseline SHA-256:** `5de600fcad28892028295fcbca68e365049ba988d541ddc0665b683d046201a2`  
**Candidate Directory:** `experiments/experiment_E_combined/candidate_E2/`  
**Date:** November 23, 2026

---

## 1. Summary of Modifications

| File | Change Type | Summary of Modification |
| :--- | :--- | :--- |
| `agent.yaml` | **Preserved & Hardened** | Preserved all 11 tool declarations from 0.22 baseline (all 6 core workspace tools + 3 code graph tools + 2 advisory sub-agents). Restored full root autonomy. |
| `configs/sampling.yaml` | **Modified** | Changed `temperature` from `0.2` $\to$ `0.0`. Changed `thinking_budget` from `4096` $\to$ `1024`. Retained `include_thoughts: true`. |
| `sampling.yaml` | **Added (Deliverable C)** | Root duplicate of `configs/sampling.yaml` for harness compatibility and schema compliance. |
| `eval_config.yaml` | **Preserved** | Retained 0.22 calibrated limits: `max_tool_calls: 28`, `timeout_seconds: 240`, `max_time_minutes: 8`, `max_turns: 80`. |
| `prompts/system.md` | **Substantially Refactored** | 1. Enforced Root Autonomy & Advisory Copilot Model.<br>2. Added Defensive Code Graph Capability Detection (only 4 repos indexed).<br>3. Ported Distinctive-Term Lexical Localization.<br>4. Replaced invalid `skills/` script references with native container commands (`python3 -m py_compile`, `pytest`, `git grep`).<br>5. Implemented Guarded `write_file` policy.<br>6. Added Fast Exit (`Done.`) post-submission protocol. |
| `prompts/explorer.md` | **Refactored** | 1. Eliminated `skills/repo_navigation/scripts/fast_ast_grep.py` calls.<br>2. Added defensive graph tool routing.<br>3. Preserved 5-field structured handoff schema. |
| `prompts/patcher.md` | **Refactored** | 1. Eliminated `skills/repo_navigation/scripts/sandbox_test_runner.py` calls.<br>2. Replaced with native `python3 -m py_compile` and `pytest`.<br>3. Explicitly forbade `submit_patch` on sub-agents.<br>4. Preserved guarded `write_file` rules. |
| `sub_agents/code_explorer.yaml` | **Preserved & Aligned** | Retained read-only tool bindings and model alias. Aligned with updated `prompts/explorer.md`. |
| `sub_agents/precision_patcher.yaml` | **Preserved & Aligned** | Retained editing tool bindings and model alias. Aligned with updated `prompts/patcher.md`. |
| `skills/repo_navigation/*` | **Preserved Structure** | Preserved `SKILL.md` and scripts for schema compatibility with harness `SkillRegistry`, while removing runtime invocation from prompts. |

---

## 2. Detailed File Diffs and Rationale

### A. `agent.yaml`
- **Baseline 0.22:** Declared `lead_planner_architect` with 11 tools (`run_command`, `read_file`, `edit_file`, `write_file`, `get_status`, `submit_patch`, 3 graph tools, 2 `agent_tool` bindings).
- **Candidate E1 (Regressed):** Stripped `read_file`, `edit_file`, `write_file`, and graph tools from Root, leaving only 5 tools.
- **Candidate E2 (Recovered):** Reinstated all 11 tools on `lead_planner_architect`. Root can independently inspect files, execute shell commands, edit code, write new source files, check status, and submit patches.

### B. `configs/sampling.yaml`
- **Baseline 0.22:**
  ```yaml
  temperature: 0.2
  top_p: 0.95
  max_output_tokens: 8192
  thinking_config:
    thinking_budget: 4096
    include_thoughts: true
  ```
- **Candidate E2:**
  ```yaml
  temperature: 0.0
  top_p: 0.95
  max_output_tokens: 8192
  thinking_config:
    thinking_budget: 1024
    include_thoughts: true
  ```
- **Rationale:** Reduces reasoning latency per turn from ~28s to ~7s while preserving necessary reasoning depth. Ensures deterministic greedy decoding. Explicitly maintains `include_thoughts: true` so thought tokens are retained in multi-turn conversation context.

### C. `prompts/system.md`
- **Baseline 0.22 Defect:** Instructed agent to run `python3 skills/repo_navigation/scripts/fast_ast_grep.py` and `python3 skills/repo_navigation/scripts/sandbox_test_runner.py` inside Container A, causing immediate `[Errno 2] No such file or directory` failures.
- **Candidate E2 Fix:** Replaced with native bash and Python commands:
  - AST / symbol search $\to$ `git grep -n -F "symbol" -- '*.py' | head -30` and `grep -rn "def symbol(" . --include="*.py"`
  - Syntax checking $\to$ `python3 -m py_compile <modified_file>`
  - Regression testing $\to$ `pytest <targeted_test> -q`
  - Diff check $\to$ `git status --short` and `git diff --stat`
- **Defensive Graph Routing Added:** Explicitly informed the agent that `search_similar_code`, `get_code_neighbors`, and `get_code_subgraph` only exist for `fastapi`, `rich`, `requests`, and `httpx`. For all other repositories, graph tools must not be called.
- **Guarded File Creation Added:** Explicitly restricted `write_file` to new source files, prohibiting overwrites of existing files, and strictly forbidding edits to `tests/` or runner configs (`conftest.py`, `pytest.ini`, `pyproject.toml`, `setup.cfg`, `tox.ini`).
- **Fast Exit Protocol Added:** Instructed the agent to emit `Done.` immediately upon `submit_patch()` confirmation.
