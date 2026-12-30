# BASELINE INTEGRITY REPORT

**Author**: Senior AI Research & ML Systems Architecture Team  
**Date**: November 17, 2026  
**Status**: VERIFIED & PROTECTED  

---

## 1. Executive Summary

The official protected baseline for this project is the **0.22 Public Leaderboard Baseline** (representing 13/58 solved tasks, placing 18th on the active competition leaderboard). Under no circumstances will this baseline be modified, overwritten, renamed, or deleted.

This document establishes the verified cryptographic provenance, file inventory, and component architecture of the 0.22 baseline archive.

---

## 2. Cryptographic Inventory & SHA-256 Hashes

All baseline artifacts are stored in `backup_022_baseline/` and referenced by `submission_manifest_022.json`.

| File Path | Size (Bytes) | SHA-256 Checksum | Verified Role |
| :--- | :--- | :--- | :--- |
| `backup_022_baseline/submission_022.zip` | 12,838 | `5de600fcad28892028295fcbca68e365049ba988d541ddc0665b683d046201a2` | Root submission archive for 0.22 score |
| `backup_022_baseline/submission_manifest_022.json` | 454 | `dce773661b27056aa184f3ffc0c6e74c393752cd448b549d3bb44ad2fcdd076e` | Provenance metadata & validation manifest |
| `backup_022_baseline/submission_src_022/agent.yaml` | 558 | `fcb2be897aaf319f9de7d5c995feff48cf6c4e84ec6a18fd7a1e6939af486b57` | Root declarative agent definition |
| `backup_022_baseline/submission_src_022/configs/sampling.yaml` | 119 | `571a934e89911734927533f1d36cbcc7b8d493592febe63b217e911cf7ed4926` | vLLM generation and thinking parameters |
| `backup_022_baseline/submission_src_022/eval_config.yaml` | 94 | `916cf6cb34a6cc3de39837fa72cac681599b9ac2a3ee0b893adadfd36474c531` | Per-task budget limits |
| `backup_022_baseline/submission_src_022/prompts/system.md` | 4,686 | `1feb47985f5957abf5ff6f8a741dde20313740a9fb4d678880920776d5682de6` | Root architect instruction prompt |
| `backup_022_baseline/submission_src_022/prompts/explorer.md` | 2,178 | `b783f94a821fa56534570ff228833918a9be3b7a5814578ca50ecff0511855e9` | Codebase explorer sub-agent prompt |
| `backup_022_baseline/submission_src_022/prompts/patcher.md` | 2,768 | `3f2343cb4d7e82be02db7c2a7f5ea4e4bc06ec59306b98686d06631ad6b1b689` | Precision patcher sub-agent prompt |
| `backup_022_baseline/submission_src_022/sub_agents/code_explorer.yaml` | 503 | `c04e2213768ad8df604c2642d91bb3a2df5223021f1589fe9aa786c72d627c28` | Read-only explorer agent definition |
| `backup_022_baseline/submission_src_022/sub_agents/precision_patcher.yaml` | 428 | `d690a29f8f4112e43ee316fe0ba57f2010892095fb8231cb4892fb5a7ca1fe74` | Precision patcher agent definition |
| `backup_022_baseline/submission_src_022/skills/repo_navigation/SKILL.md` | 1,026 | `ba0ba00be643034ce1619cb3da481525eef725332f1437db87518544c3d690ff` | ADK Skill definition |
| `backup_022_baseline/submission_src_022/skills/repo_navigation/scripts/fast_ast_grep.py` | 9,249 | `f7344e1eec70977465355a2a5efc2ce293c6be53f4784a0d927ddb4e6d42df73` | AST parsing script |
| `backup_022_baseline/submission_src_022/skills/repo_navigation/scripts/sandbox_test_runner.py` | 6,732 | `ee41484964fb49386c9d7d117d337d1bb333a4c01a2e7c37617b70bc0e9987dc` | In-sandbox test regression harness |

---

## 3. Confirmed Baseline Architecture

The 0.22 baseline is **NOT** a plain single-agent script. It is a **3-tier hierarchical agent architecture**:

```mermaid
graph TD
    Root["Lead Planner & Architect (gemma-4-31b-it-qat-w4a16-ct)"]
    Explorer["codebase_explorer (AgentTool)"]
    Patcher["precision_patcher (AgentTool)"]
    Tools["Native Workspace Tools:<br/>run_command, read_file, edit_file, write_file, get_status, submit_patch"]
    GraphTools["Code Graph Tools:<br/>get_code_neighbors, search_similar_code, get_code_subgraph"]
    Skill["Skill: repo_navigation"]

    Root --> Tools
    Root --> GraphTools
    Root --> Explorer
    Root --> Patcher
    Root --> Skill
    Explorer --> GraphTools
    Explorer --> Tools
    Patcher --> Tools
```

### Architectural Properties:
1. **Model**: Single declared base model `gemma-4-31b-it-qat-w4a16-ct` across root and both sub-agents.
2. **Sub-Agents**:
   - `codebase_explorer`: Wrapped as an `agent_tool` with `skip_summarization: true`. Directs exploration using code-graph tools and lexical search without bloating root context.
   - `precision_patcher`: Wrapped as an `agent_tool` with `skip_summarization: true`. Implements iterative 4-cycle patch-and-test loops.
3. **Declared Tools (9 total)**:
   - 6 Core Execution/Filesystem Tools: `run_command`, `read_file`, `edit_file`, `write_file`, `get_status`, `submit_patch`.
   - 3 Code Intelligence Tools: `get_code_neighbors`, `search_similar_code`, `get_code_subgraph`.
4. **Sampling Config**:
   - `temperature: 0.2`
   - `top_p: 0.95`
   - `max_output_tokens: 8192`
   - `thinking_budget: 4096`
   - `include_thoughts: true`
5. **Evaluation Budget**:
   - `max_time_minutes: 8`
   - `max_tool_calls: 28`
   - `max_turns: 80`
   - `timeout_seconds: 240`

---

## 4. Integrity Protection Rules

1. `backup_022_baseline/` is marked read-only in project policy.
2. A copy of the baseline has been placed into `experiments/baseline_reference/` for local benchmarking only.
3. No script or workflow is permitted to write into `backup_022_baseline/`.
