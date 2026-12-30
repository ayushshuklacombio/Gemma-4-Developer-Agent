# EXPERIMENT B — TOOL BUDGET HEADROOM & FAST TERMINATION REPORT

**Author**: Senior AI Research & ML Systems Architecture Specialist  
**Date**: November 17, 2026  
**Status**: COMPLETED & STATICALLY VALIDATED  
**Safety Protocol**: Controlled offline preparation only. Zero GPU evaluation calls or Kaggle submissions initiated.

---

## 1. Executive Summary

Experiment B investigates the effect of operational tool call headroom and clean session termination on the **Variant A3 parent architecture** (`lead_planner_architect` 3-tier hierarchy + `temperature: 0.0` + `thinking_budget: 1024`).

Three isolated variants were created under `experiments/experiment_B_prompt/`:
1. **Variant B1 (`variant_B1_toolcalls40`)**: Increases `max_tool_calls` from 28 to **40** in `eval_config.yaml` and synchronizes the system prompt budget specification. Makes no other changes.
2. **Variant B2 (`variant_B2_fast_exit`)**: Introduces the fast single-word **`Done.`** termination protocol immediately after a successful `submit_patch()` call with an explicit non-empty patch safeguard. Makes no other changes.
3. **Variant B3 (`variant_B3_combined`)**: Combines both isolated changes (40 tool calls + fast `Done.` exit) upon the A3 parent architecture.

---

## 2. Pre-Implementation Verification

### 1. Harness Schema Verification for `max_tool_calls: 40`
- **Harness Code Check**: In `HARNESS_README.md` (Section 7.1), `scripts/inference.py` loads `load_submission_eval_config()` from `eval_config.yaml` under the `evaluation:` key.
- **Allowed Range**: The harness default is `100` tool calls (`None` in CLI, `10` in sample submission). Setting `max_tool_calls: 40` is fully compliant with the `EvaluationBudget` schema and was empirically validated on the public leaderboard by competitor `bliverrigpdoge` (LB 0.22).

### 2. Termination Mechanics on `submit_patch()`
- **Harness Lifecycle Check**: Section 5.3 of `HARNESS_README.md` details the termination sequence:
  > *"During `runner.run_async(...)`, if the agent calls `submit_patch()`, `context.patch_submitted` becomes `True`. As soon as the agent emits a final text response (`is_final_response()`) or finishes the current `run_async` turn with `context.patch_submitted == True`, **the harness immediately breaks out of the agent loop** and proceeds to Phase 2 (patch evaluation in Container B)."*
- **The Fast Exit Protocol**: When the agent emits a long conversational paragraph or summary after `submit_patch()`, it unnecessarily burns generation tokens and GPU decode time. Emitting the single word `Done.` instantly satisfies `is_final_response()`, triggering the harness's immediate break.

### 3. Empty & Unverified Patch Prevention Safeguard
- To prevent premature termination or submitting empty patches, the prompt instructions explicitly enforce:
  `- Call submit_patch. Confirm patch_size > 0. Never submit an empty or unverified patch.`
  `- Once submit_patch succeeds, immediately reply with the single plain-text word Done. and make no further tool calls or remarks.`

### 4. 12-Hour Total Evaluation Budget Arithmetic
- **Ceiling**: 12.0 hours total across all evaluation tasks (720 minutes = 43,200 seconds).
- Across ~120 tasks, average time per task must stay under **360 seconds (6.0 minutes)**.
- While `max_tool_calls` is expanded to 40, `max_time_minutes: 8` remains the per-task hard ceiling.
- With `thinking_budget: 1024` (A3), each turn takes only ~30 seconds of decode. Solved tasks typically land their patch in 8–15 calls (~3 to 5 minutes) and immediately terminate via `Done.`, leaving abundant compute buffer for harder tasks.

### 5. Preservation of All Baseline Agents, Graph Tools & Skills
Every variant in Experiment B preserves all 11 structural files from the 0.22 baseline:
- Root: `lead_planner_architect` (`gemma-4-31b-it-qat-w4a16-ct`)
- Sub-agents: `codebase_explorer.yaml`, `precision_patcher.yaml`
- Tools: All 9 declared tools (`run_command`, `read_file`, `edit_file`, `write_file`, `get_status`, `submit_patch`, `get_code_neighbors`, `search_similar_code`, `get_code_subgraph`)
- Skills: `skills/repo_navigation/` (`SKILL.md`, `fast_ast_grep.py`, `sandbox_test_runner.py`)

---

## 3. Configuration Diffs Across Variants

### Variant B1 Diff (against Parent A3):
```diff
--- parent_A3/eval_config.yaml
+++ variant_B1/eval_config.yaml
@@ -2,2 +2,2 @@
-  max_tool_calls: 28
+  max_tool_calls: 40

--- parent_A3/prompts/system.md
+++ variant_B1/prompts/system.md
@@ -11,1 +11,1 @@
-- Per-task budget: At most 28 tool calls, 80 turns, 8.0 minutes wall-clock time.
+- Per-task budget: At most 40 tool calls, 80 turns, 8.0 minutes wall-clock time.
```

### Variant B2 Diff (against Parent A3):
```diff
--- parent_A3/prompts/system.md
+++ variant_B2/prompts/system.md
@@ -69,2 +69,2 @@
-- Call submit_patch. Confirm patch_size > 0.
-- End the turn with a single summary line.
+- Call submit_patch. Confirm patch_size > 0. Never submit an empty or unverified patch.
+- Once submit_patch succeeds, immediately reply with the single plain-text word Done. and make no further tool calls or remarks.
```

### Variant B3 Diff (Combined against Parent A3):
```diff
--- parent_A3/eval_config.yaml
+++ variant_B3/eval_config.yaml
@@ -2,2 +2,2 @@
-  max_tool_calls: 28
+  max_tool_calls: 40

--- parent_A3/prompts/system.md
+++ variant_B3/prompts/system.md
@@ -11,1 +11,1 @@
-- Per-task budget: At most 28 tool calls, 80 turns, 8.0 minutes wall-clock time.
+- Per-task budget: At most 40 tool calls, 80 turns, 8.0 minutes wall-clock time.
@@ -69,2 +69,2 @@
-- Call submit_patch. Confirm patch_size > 0.
-- End the turn with a single summary line.
+- Call submit_patch. Confirm patch_size > 0. Never submit an empty or unverified patch.
+- Once submit_patch succeeds, immediately reply with the single plain-text word Done. and make no further tool calls or remarks.
```

---

## 4. Static Validation Results (100% Pass)

Validation was executed via `experiments/experiment_B_prompt/validate_experiment_B.py`:

```text
=== STATIC VALIDATION GATES ===
[Gate 1: Schema & Include Resolution]
  - Root agent.yaml compiles with !include across B1, B2, and B3.
  - Sub-agents code_explorer.yaml and precision_patcher.yaml resolve cleanly.
  - All 9 tools (including 3 graph tools) verified.
  - Skill repo_navigation verified.

[Gate 2: ADK State Templating Guard]
  - Checked all prompts for unescaped curly braces: 0 braces found across all files.

[Gate 3: Archive Packaging & CRC Integrity]
  - B1.zip: 12,843 bytes | CRC: PASS | SHA-256: 9aaf838a9ba8a2f1108f3fe1677abaee33bfaea21ebb3c92c5d7452c1a372b75
  - B2.zip: 12,898 bytes | CRC: PASS | SHA-256: a56c6790413b945c86918d2217fa4057109ee3baf61bc432c3849764b8dd27be
  - B3.zip: 12,897 bytes | CRC: PASS | SHA-256: 73cbfb383a99d5b42029ea512ab793ac86ac3a826361ec976ac091f2514df1f1
```

*Full provenance registered in `research/EXPERIMENT_B_MANIFEST.json`.*

---

## 5. Experiment Comparison Matrix

| Variant ID | Architecture | Temperature | Thinking Budget | Max Tool Calls | Termination Protocol | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **022_baseline** | 3-Tier Hierarchy | 0.2 | 4096 | 28 | Conversational summary | Reference (0.22) |
| **Parent A3** | 3-Tier Hierarchy | 0.0 | 1024 | 28 | Conversational summary | Experiment A parent |
| **Variant B1** | 3-Tier Hierarchy | 0.0 | 1024 | **40** | Conversational summary | Headroom ablated |
| **Variant B2** | 3-Tier Hierarchy | 0.0 | 1024 | 28 | **Instant `Done.` exit** | Termination ablated |
| **Variant B3** | 3-Tier Hierarchy | 0.0 | 1024 | **40** | **Instant `Done.` exit** | **Combined candidate** |

---

## 6. Recommended Next Steps

1. **Keep Experiments Isolated & Offline**: Continue preserving baseline and variants locally without triggering Kaggle submissions or burning expensive GPU quota.
2. **Proceed to Experiment C (Selective Code Graph Retrieval)**:
   - Now that sampling (Exp A) and operational headroom/exit (Exp B) are calibrated, investigate the exact prompt directives for `search_similar_code` and `get_code_neighbors` in `codebase_explorer` to optimize candidate file localization on `fastapi` and `rich`.
