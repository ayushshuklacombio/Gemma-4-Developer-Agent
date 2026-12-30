# EXPERIMENT A — SAMPLING VARIABLE ISOLATION REPORT

**Author**: Senior AI Research & ML Systems Architecture Specialist  
**Date**: November 17, 2026  
**Status**: COMPLETED & STATICALLY VALIDATED  
**Safety Protocol**: Controlled offline preparation only. Zero GPU evaluation calls or Kaggle submissions initiated.

---

## 1. Executive Summary

Experiment A isolates the two primary sampling parameters (`thinking_budget` and `temperature`) directly against the verified **0.22 Baseline 3-Tier Hierarchical Architecture**. Neither v8 nor v9 was used as the parent.

Every structural component of the 0.22 baseline—the Lead Architect, the read-only Codebase Explorer sub-agent, the Precision Patcher sub-agent, all 9 declared tools (including the 3 code graph tools), and the `skills/repo_navigation` directory—has been preserved identically.

Three isolated configurations were constructed and verified:
1. **Variant A1 (`variant_A1_thinking1024`)**: Changes `thinking_budget` only from `4096` to `1024`. All other parameters remain at baseline (`temperature: 0.2`, `top_p: 0.95`, `max_output_tokens: 8192`).
2. **Variant A2 (`variant_A2_temp0`)**: Changes `temperature` only from `0.2` to `0.0`. All other parameters remain at baseline (`thinking_budget: 4096`, `top_p: 0.95`, `max_output_tokens: 8192`).
3. **Variant A3 (`variant_A3_combined`)**: Combines both isolated changes (`thinking_budget: 1024` and `temperature: 0.0`). All other baseline parameters preserved.

---

## 2. Parent Architecture Integrity

- **Parent Source**: `backup_022_baseline/submission_src_022/`
- **Parent Archive SHA-256**: `5de600fcad28892028295fcbca68e365049ba988d541ddc0665b683d046201a2`
- **Preserved Components**:
  - `agent.yaml`: Declares `lead_planner_architect` (model: `gemma-4-31b-it-qat-w4a16-ct`), 6 workspace tools, 3 code-graph tools, 2 `agent_tool` sub-agents, and 1 skill.
  - `sub_agents/code_explorer.yaml`: Read-only exploration agent with graph tools.
  - `sub_agents/precision_patcher.yaml`: Code modification agent with test validation loops.
  - `skills/repo_navigation/`: Full skill folder (`SKILL.md`, `fast_ast_grep.py`, `sandbox_test_runner.py`).
  - `prompts/`: `system.md` (4,686 bytes), `explorer.md` (2,178 bytes), `patcher.md` (2,768 bytes).
  - `eval_config.yaml`: 8m task budget, 28 tool calls, 80 turns, 240s command timeout.

---

## 3. Configuration Comparison Matrix

| Component / Setting | 0.22 Baseline | Variant A1 (`variant_A1_thinking1024`) | Variant A2 (`variant_A2_temp0`) | Variant A3 (`variant_A3_combined`) |
| :--- | :--- | :--- | :--- | :--- |
| **Parent Source** | Protected Reference | 0.22 Baseline | 0.22 Baseline | 0.22 Baseline |
| **Architecture** | 3-Tier Hierarchical | 3-Tier Hierarchical | 3-Tier Hierarchical | 3-Tier Hierarchical |
| **Sub-Agents** | Explorer + Patcher | Explorer + Patcher | Explorer + Patcher | Explorer + Patcher |
| **Declared Tools** | 9 (6 WS + 3 Graph) | 9 (6 WS + 3 Graph) | 9 (6 WS + 3 Graph) | 9 (6 WS + 3 Graph) |
| **Temperature** | `0.2` | `0.2` *(Baseline)* | **`0.0`** *(Ablated)* | **`0.0`** *(Ablated)* |
| **Top-p** | `0.95` | `0.95` *(Baseline)* | `0.95` *(Baseline)* | `0.95` *(Baseline)* |
| **Max Output Tokens**| `8192` | `8192` *(Baseline)* | `8192` *(Baseline)* | `8192` *(Baseline)* |
| **Thinking Budget** | `4096` (~237s decode) | **`1024`** (~30s decode) | `4096` (~237s decode) | **`1024`** (~30s decode) |
| **Include Thoughts** | `true` | `true` *(Baseline)* | `true` *(Baseline)* | `true` *(Baseline)* |
| **Per-Task Budget** | 8m / 28 calls / 80 turns | 8m / 28 calls / 80 turns | 8m / 28 calls / 80 turns | 8m / 28 calls / 80 turns |

---

## 4. Static Validation Results (100% Pass)

Static validation was executed via `experiments/experiment_A_sampling/validate_experiment_A.py`:

```text
=== STATIC VALIDATION GATES ===
[Gate 1: File Identity]
  - Variant A1: Exactly 1 file differs from baseline -> configs/sampling.yaml (Verified)
  - Variant A2: Exactly 1 file differs from baseline -> configs/sampling.yaml (Verified)
  - Variant A3: Exactly 1 file differs from baseline -> configs/sampling.yaml (Verified)

[Gate 2: Schema Compilation]
  - Root agent.yaml compiles with !include resolution across all 3 variants.
  - Sub-agents code_explorer.yaml and precision_patcher.yaml resolve cleanly.
  - All 9 tool declarations validated.

[Gate 3: Archive Packaging & CRC Integrity]
  - A1.zip: 12,843 bytes | CRC: PASS | SHA-256: d3b98fd5db5d8b62ca61d0964cd46fb076defa2ae99a2c1f41b129185883f785
  - A2.zip: 12,844 bytes | CRC: PASS | SHA-256: 734f960a310b60d4cd01408cba7e323e788f98cc6a4bdbe2a81439ef708291c2
  - A3.zip: 12,844 bytes | CRC: PASS | SHA-256: 812d5fa907fcfda3d0022eaa1a6c136c2bec60820a91ba935052178bd58f513a
```

---

## 5. Evaluation Dataset Suitability (`tasks.jsonl`)

An inspection of `tasks.jsonl` (129 tasks, 1.98 MB) shows:
- **FastAPI (`fastapi/fastapi`)**: 67 tasks (51.9%)
- **Rich (`Textualize/rich`)**: 48 tasks (37.2%)
- **Requests (`psf/requests`)**: 13 tasks (10.1%)
- **HTTPX (`encode/httpx`)**: 1 task (0.8%)

Each task object contains `instance_id`, `repo`, `base_commit`, `problem_statement`, `hints_text`, `patch` (reference gold patch), and `test_patch`.

### Local Evaluation Limitations:
1. Running local agent inference with `gemma-4-31b-it-qat-w4a16-ct` requires a high-VRAM GPU cluster (the competition uses 4x NVIDIA L4 GPUs with tensor parallelism).
2. Docker is not installed on this local Windows host.
3. Therefore, simulated local evaluations can test **syntactic contract extraction, token budgeting heuristics, diff correctness, and patch validity**, but cannot run full in-container end-to-end `pytest` verification suites.
4. We explicitly refrain from claiming that offline checks substitute for Kaggle's official two-container grading.

---

## 6. Recommended Next Experiment

**Experiment B (Tool Budget Headroom & Fast Exit)**:
- Baseline parent architecture + Variant A3 sampling (`thinking_budget: 1024`, `temperature: 0.0`).
- Test expanding `max_tool_calls` from `28` to `40` (validated by `bliverrigpdoge` to unlock more tasks without timing out).
- Enforce the single-word `Done.` exit immediately following `submit_patch` to prevent wasting evaluator clock on conversational monologues.
