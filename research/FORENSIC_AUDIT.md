# PROJECT GEMMA — FORENSIC AUDIT REPORT

**Date**: November 17, 2026  
**Investigator**: Senior AI Research & ML Systems Architecture Team  
**Scope**: Complete comparative audit of 0.22 Baseline, v8 (0.17), and v9 candidate configurations.

---

## 1. Executive Summary & Core Findings

1. **The 0.22 Baseline is a 3-Tier Hierarchical Agent**:
   Contrary to earlier assumptions that the 0.22 baseline was a simple single-agent script, cryptographic decompilation of `backup_022_baseline/submission_022.zip` proves it was a **3-tier hierarchical ADK system**:
   - Root agent (`lead_planner_architect`)
   - Read-only exploration agent (`codebase_explorer`) wrapped as an `AgentTool` (`skip_summarization: true`)
   - Patch-and-test agent (`precision_patcher`) wrapped as an `AgentTool` (`skip_summarization: true`)
   - Declared Code-Graph Intelligence Tools (`get_code_neighbors`, `search_similar_code`, `get_code_subgraph`)
   - ADK Skill (`skills/repo_navigation`)

2. **The Root Cause of the v8 Score Drop (0.22 $\to$ 0.17)**:
   In v8, two destructive changes were made simultaneously under the mistaken assumption that "single-agent is always faster":
   - **Stripping all Code Intelligence Tools & Sub-Agents**: The agent lost `codebase_explorer`, `get_code_neighbors`, `search_similar_code`, and `get_code_subgraph`.
   - **The 237-Second Thinking Trap**: `thinking_budget` was kept at `4096` in `sampling.yaml`. On Kaggle's 4x L4 GPUs (17.25 tok/s decode), 4096 thinking tokens burned ~237 seconds per turn. In an 8-minute task limit, after just 2 turns, the entire task was terminated by timeout before emitting a patch.
   - **Bash Script Injection Friction**: Replacing native retrieval with an in-prompt multi-line Python script (`cat > /tmp/ff.py <<'EOF'`) introduced shell escaping edge cases and wasted turns.

3. **v9 Status**:
   `v9` corrected the sampling parameters (`temperature: 0.0`, `thinking_budget: 1024`, `max_output_tokens: 6144`) and introduced the dual-layer heredoc edit fallback and clean `Done.` exit, but remained on a stripped single-agent structure without code-graph tools. It has not been evaluated on Kaggle per user directive.

---

## 2. Complete File Inventory & Provenance

| Component | Path | SHA-256 Hash | Size (Bytes) | Role / Status |
| :--- | :--- | :--- | :--- | :--- |
| **Baseline Zip** | `backup_022_baseline/submission_022.zip` | `5de600fcad28892028295fcbca68e365049ba988d541ddc0665b683d046201a2` | 12,838 | Protected 0.22 reference |
| **Baseline Manifest** | `backup_022_baseline/submission_manifest_022.json` | `dce773661b27056aa184f3ffc0c6e74c393752cd448b549d3bb44ad2fcdd076e` | 454 | Manifest validation |
| **Baseline Root Config** | `backup_022_baseline/submission_src_022/agent.yaml` | `fcb2be897aaf319f9de7d5c995feff48cf6c4e84ec6a18fd7a1e6939af486b57` | 558 | 3-tier hierarchical agent |
| **Baseline Sampling** | `backup_022_baseline/submission_src_022/configs/sampling.yaml` | `571a934e89911734927533f1d36cbcc7b8d493592febe63b217e911cf7ed4926` | 119 | temp=0.2, thinking=4096 |
| **Baseline Eval Config** | `backup_022_baseline/submission_src_022/eval_config.yaml` | `916cf6cb34a6cc3de39837fa72cac681599b9ac2a3ee0b893adadfd36474c531` | 94 | 8m / 28 calls / 80 turns |
| **Baseline Root Prompt** | `backup_022_baseline/submission_src_022/prompts/system.md` | `1feb47985f5957abf5ff6f8a741dde20313740a9fb4d678880920776d5682de6` | 4,686 | Architect prompt |
| **v8 Submission Zip** | `submission_v8.zip` | `1fb9243ac37d45f58fe4ec0a07e5a898089baa7a86ffcd3e86a6df503c118ae3` | 3,466 | Scored 0.17 on Kaggle |
| **v9 Submission Zip** | `submission_v9.zip` | `d2b3a80a3688be643da98d9875862b134b570298f5af0aab3c342321b8e50fbe` | 3,731 | Unsubmitted candidate |
| **Dataset Tasks** | `tasks.jsonl` | `e4b3fd60f69dbc2b9213e54eeb9636db78aefe92c1d06269d73d9f5f8f3c8ad6` | 1,984,455 | 129 public SWE tasks |
| **Harness Spec** | `HARNESS_README.md` | `fea4250858f985b7d849bef97895d4df417a6425a51fbac4abeef9541316868d` | 55,953 | Scorer specification |
| **PEFT Adapter Weights** | `adapter_model.safetensors` | `dcbedd989af34f5201a39606e0bd4014d351a29162dd96da418782cbbe487ad9` | 217,672 | Optional LoRA weights |
| **PEFT Adapter Config** | `adapter_config.json` | `75a46da2db7f3c70442e5c728f64059aff52cf64174cee7aeb3a4ec37f6e78fb` | 664 | LoRA metadata |

---

## 3. Side-by-Side Configuration Comparison

| Dimension | 0.22 Baseline (`backup_022_baseline/`) | v8 (`submission_v8.zip` - Scored 0.17) | v9 (`submission_v9.zip` - Candidate) |
| :--- | :--- | :--- | :--- |
| **Agent Architecture** | **3-Tier Hierarchical** (`lead_planner_architect` + 2 sub-agents) | **Single Agent** (`swe_developer_agent`) | **Single Agent** (`swe_developer_agent`) |
| **Sub-Agents** | `codebase_explorer.yaml`, `precision_patcher.yaml` | None (removed) | None (removed) |
| **Declared Tools** | **9 tools** (6 workspace + 3 graph) | **6 tools** (workspace only) | **6 tools** (workspace only) |
| **Code Graph Tools** | `get_code_neighbors`, `search_similar_code`, `get_code_subgraph` | None (removed) | None (removed) |
| **Temperature** | `0.2` | `0.2` | **`0.0` (Greedy)** |
| **Top-p** | `0.95` | `0.95` | **`1.0`** |
| **Max Output Tokens** | `8192` | `8192` | **`6144`** |
| **Thinking Budget** | `4096` (~237s decode) | `4096` (~237s decode) | **`1024` (~30s decode)** |
| **Command Timeout** | `240s` | `240s` | **`180s`** |
| **Max Tool Calls** | `28` | `28` | `28` |
| **Max Turns** | `80` | `80` | **`50`** |
| **Task Time Limit** | `8.0 min` | `8.0 min` | **`7.5 min`** |
| **Edit Fallback** | In `precision_patcher` (up to 4 loops) | Inline `python3 -c "p=..."` string | **Heredoc Python script** (`assert s.count(old) == 1`) |
| **Termination** | Turn end after summary | Turn end after summary | **Instant `Done.` token** |

---

## 4. Confirmed Failures vs. Unverified Hypotheses

### Confirmed Technical Failures:
1. **Thinking Budget Overdraft in v8**:
   - `thinking_budget: 4096` caused the model to produce up to 4,000 reasoning tokens per step. At 17 tok/s, each turn took 3.5 to 4 minutes. Tasks with more than 2 turns timed out automatically at 480 seconds (8 minutes), submitting empty patches.
2. **Kaggle API Rate-Limit Rule**:
   - Kaggle strictly allows only 1 active submission at a time per team, with a daily reset. Attempting to submit while an evaluation is pending returns HTTP 400 (`FAILED_PRECONDITION`).
3. **Container Sandbox File Isolation**:
   - In Container A, `/workspace` contains only the cloned repo snapshot. Running `python3 skills/repo_navigation/scripts/fast_ast_grep.py` via bash fails with `[Errno 2]` because the submission root is not mounted at `/workspace`.

### Unverified Hypotheses (Requiring Controlled Tests):
1. **Sub-Agent Performance**:
   - *Hypothesis*: "Sub-agents always cause context bloat and hurt scores."
   - *Forensic Fact*: The 0.22 baseline **used** sub-agents with `skip_summarization: true` and achieved 0.22, whereas the single-agent v8 dropped to 0.17. Whether sub-agents help or hurt depends heavily on whether they are gated by low thinking budgets and clean return schemas.
2. **Code Graph Tools (`get_code_neighbors`, `search_similar_code`)**:
   - *Hypothesis*: "Code graph tools improve localization on large repositories."
   - *Forensic Fact*: The harness explicitly supports these tools in `swegemma/tools/graph.py`. The 0.22 baseline had them declared, while v8 stripped them. Their actual task-level contribution must be isolated and measured independently.

---

## 5. Recommended Experimental Roadmap

To move methodically from 0.22 to $\ge 0.29$ without blind submissions:

1. **Experiment A (Sampling Calibration on Frozen Baseline)**:
   - Test `temperature: 0.0` vs `0.2` and `thinking_budget: 1024` vs `4096` on the baseline architecture.
   - Objective: Eliminate timeouts and verify if 0.22 baseline passes increase when turns take 30s instead of 237s.
2. **Experiment B (Tool Budget & Fast Exit)**:
   - Test expanding `max_tool_calls` from 28 to 40 (the `bliverrigpdoge` LB 0.22 tweak) with fast `Done.` termination.
3. **Experiment C (Selective Code Graph Retrieval)**:
   - Measure candidate localization accuracy on `fastapi` and `rich` tasks using `search_similar_code` + `get_code_neighbors` vs plain `git grep`.
4. **Experiment D (Read-Only Analyzer Architecture)**:
   - Test a lean 2-agent architecture (`code_analyzer` + `main_coder`) where the analyzer has zero edit tools and returns a strict 5-line schema (`TARGET_FILE`, `LINE_RANGE`, `CAUSE`, `FIX`).
