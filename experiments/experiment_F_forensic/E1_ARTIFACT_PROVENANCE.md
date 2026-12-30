# E1 ARTIFACT PROVENANCE & SUBMISSION MAPPING
## Project Gemma — Experiment F Forensic Audit

**Audit Date:** November 23, 2026  
**Auditor:** Senior SWE-bench Evaluation Engineer & Autonomous-Agent Systems Researcher  
**Scope:** Cryptographic verification and exact artifact mapping for the 0.00 Kaggle submission.

---

## 1. Verified Kaggle Submission Record

Queried directly from the Kaggle Competition API (`kaggle competitions submissions -c gemma-4-developer-agent`):

```text
Ref:         58600454
File:        submission.zip
Date (UTC):  2026-11-20 06:48:30.080000
Date (IST):  2026-11-20 12:18:30.080000
Description: Candidate E1: Hybrid 2-Tier Architecture (Greedy temp=0.0, 1024 thinking budget, distinctive-term semantic retrieval, restored write_file)
Status:      SubmissionStatus.COMPLETE
PublicScore: 0.00
PrivateScore: None
```

---

## 2. End-to-End Cryptographic Artifact Mapping

$$\begin{array}{lcccccc}
\hline
\textbf{Artifact} & \textbf{Filesystem Path} & \textbf{File Size} & \textbf{SHA-256 Checksum} & \textbf{Status} \\
\hline
\text{Submitted Zip} & \texttt{submission.zip} & 12,862\text{ bytes} & \texttt{5ba11502e625059b702c685565e4adc90ee77f9e98e3ed12adb5875ae3d38ad8} & \textbf{VERIFIED (100\% MATCH)} \\
\text{Candidate E1 Zip} & \texttt{experiments/experiment\_E\_combined/E1.zip} & 12,862\text{ bytes} & \texttt{5ba11502e625059b702c685565e4adc90ee77f9e98e3ed12adb5875ae3d38ad8} & \textbf{VERIFIED (100\% MATCH)} \\
\text{Candidate E1 Dir} & \texttt{experiments/experiment\_E\_combined/candidate\_E1/} & 11\text{ files} & \text{Matches unpacked archive contents} & \textbf{VERIFIED SOURCE} \\
\text{Candidate E1 Manifest} & \texttt{experiments/experiment\_E\_combined/E1\_MANIFEST.json} & 2,678\text{ bytes} & \text{Specifies E1.zip SHA-256: 5ba11502...} & \textbf{VERIFIED MANIFEST} \\
\text{Baseline 0.22 Zip} & \texttt{backup\_022\_baseline/submission\_022.zip} & 12,838\text{ bytes} & \texttt{5de600fcad28892028295fcbca68e365049ba988d541ddc0665b683d046201a2} & \textbf{FROZEN REFERENCE (0.22)} \\
\text{Single-Agent v7.1} & \texttt{kaggle\_kernel\_v7/gemma\_4\_developer\_agent\_submission.ipynb} & 12,304\text{ bytes} & \text{Generates Single-Agent v7.1 (Sub 57867048)} & \textbf{FROZEN REFERENCE (0.18)} \\
\hline
\end{array}$$

### Formal Provenance Trajectory
$$\begin{aligned}
\text{Parent D4 Candidate} &\longrightarrow \text{Setup Script (\texttt{research/setup\_candidate\_e1.py})} \\
&\longrightarrow \text{Staging Directory (\texttt{experiments/experiment\_E\_combined/candidate\_E1/})} \\
&\longrightarrow \text{Target Archive (\texttt{experiments/experiment\_E\_combined/E1.zip})} \\
&\longrightarrow \text{Root Staged File (\texttt{submission.zip}, timestamp: 2026-11-20 12:18:16 IST)} \\
&\longrightarrow \text{Kaggle Dispatch API (Submission ID: \textbf{58600454}, timestamp: 2026-11-20 12:18:30 IST)}
\end{aligned}$$

**Conclusion:** The artifact submitted to Kaggle under ID `58600454` is **byte-for-byte identical** to `experiments/experiment_E_combined/E1.zip`. There was no packaging mix-up or corrupted upload; the exact Candidate E1 implementation was submitted and scored 0.00.

---

## 3. Discrepancy Resolution: "2-Tier" vs. "3-Tier"

### The Discrepancy
- **Leaderboard Description:** `Candidate E1: Hybrid 2-Tier Architecture (...)`
- **Experiment E Report Title:** `3-tier hierarchical multi-agent architecture`

### Forensic Investigation of the Archive
Decompilation of `submission.zip` reveals the exact file manifest:
1. `agent.yaml` (declares `name: lead_planner_architect`)
2. `configs/sampling.yaml`
3. `eval_config.yaml`
4. `prompts/explorer.md`
5. `prompts/patcher.md`
6. `prompts/system.md`
7. `skills/repo_navigation/scripts/fast_ast_grep.py`
8. `skills/repo_navigation/scripts/sandbox_test_runner.py`
9. `skills/repo_navigation/SKILL.md`
10. `sub_agents/code_explorer.yaml` (declares `name: codebase_explorer`)
11. `sub_agents/precision_patcher.yaml` (declares `name: precision_patcher`)

### Root-Cause of the Labeling Mismatch
The mismatch is purely semantic terminology between **Tree Depth** and **Agent Count**:
- **Tree Depth Perspective ("2-Tier"):** The delegation tree has two levels:
  - **Level 0 (Tier 1):** Root Coordinator (`lead_planner_architect`)
  - **Level 1 (Tier 2):** Leaf Sub-Agents (`codebase_explorer`, `precision_patcher`)
- **Agent Role Perspective ("3-Tier"):** Three distinct specialized agents collaborate in the workflow:
  - Agent 1: Lead Planner & Architect
  - Agent 2: Codebase Explorer
  - Agent 3: Precision Patcher

**Status:** **RECONCILED**. The submitted artifact is the complete 3-agent, 2-level hierarchy described in Experiment E.

---

## 4. Source Configuration Audit of the Submitted Archive

### A. Root Agent (`agent.yaml`)
```yaml
name: lead_planner_architect
model: gemma-4-31b-it-qat-w4a16-ct
instruction: !include prompts/system.md
tools:
  - run_command
  - get_status
  - submit_patch
  - agent_tool:
      config_path: sub_agents/code_explorer.yaml
      skip_summarization: true
  - agent_tool:
      config_path: sub_agents/precision_patcher.yaml
      skip_summarization: true
skills:
  - skills/repo_navigation
generate_content_config: !include configs/sampling.yaml
```
- **Tools Bound to Root:** 3 workspace lifecycle tools (`run_command`, `get_status`, `submit_patch`) + 2 `AgentTool` sub-agents.
- **CRITICAL FINDING:** `read_file`, `edit_file`, `write_file`, and code-graph tools were **completely absent** from the root agent's tool bindings.

### B. Codebase Explorer Sub-Agent (`sub_agents/code_explorer.yaml`)
```yaml
name: codebase_explorer
model: gemma-4-31b-it-qat-w4a16-ct
description: "Dedicated read-only exploration and code intelligence specialist. Call this tool to inspect repository structure, find definition sites, map symbols, run fast AST greps, and trace call graphs without polluting root context."
instruction: !include prompts/explorer.md
tools:
  - read_file
  - run_command
  - get_code_neighbors
  - search_similar_code
  - get_code_subgraph
generate_content_config: !include configs/sampling.yaml
```
- **Tools Bound to Explorer:** 5 tools (`read_file`, `run_command`, `get_code_neighbors`, `search_similar_code`, `get_code_subgraph`). Zero edit/write permissions.

### C. Precision Patcher Sub-Agent (`sub_agents/precision_patcher.yaml`)
```yaml
name: precision_patcher
model: gemma-4-31b-it-qat-w4a16-ct
description: "Laser-focused precision code generation tool. Applies syntactically perfect source patches via edit_file, creates new source files via write_file when required, executes sandbox_test_runner.py to verify regressions, and refines fixes."
instruction: !include prompts/patcher.md
tools:
  - read_file
  - edit_file
  - write_file
  - run_command
  - get_status
generate_content_config: !include configs/sampling.yaml
```
- **Tools Bound to Patcher:** 5 tools (`read_file`, `edit_file`, `write_file`, `run_command`, `get_status`). `submit_patch` is strictly withheld.

### D. Generation & Thinking Configuration (`configs/sampling.yaml`)
```yaml
temperature: 0.0
top_p: 0.95
top_k: 64
max_output_tokens: 8192
thinking_config:
  thinking_budget: 1024
```
- **CRITICAL FINDING:** `include_thoughts: true` is **absent**. In `swegemma` and vLLM's `ThinkingTokenBudgetLogitsProcessor`, omitting `include_thoughts: true` causes reasoning channels (`<|channel>thought...<channel|>`) to be handled differently, potentially dropping reasoning traces from message context between turns.

### E. Evaluation Budget Overrides (`eval_config.yaml`)
```yaml
evaluation:
  timeout_seconds: 240
  max_tool_calls: 28
  max_time_minutes: 8
  max_turns: 80
```
- Timeout is 240s per command, 8 minutes wall-clock time, 28 tool calls, and 80 turns.

---

## 5. Artifact Provenance Summary

```
Kaggle Submission Ref : 58600454
Submission Timestamp  : 2026-11-20 06:48:30 UTC / 12:18:30 IST
Kaggle Description    : Candidate E1: Hybrid 2-Tier Architecture (...)
Leaderboard Score     : 0.00 (0 / 58 tasks resolved)
Submitted Archive     : submission.zip (12,862 bytes)
Matching Archive      : experiments/experiment_E_combined/E1.zip (12,862 bytes)
Archive SHA-256       : 5ba11502e625059b702c685565e4adc90ee77f9e98e3ed12adb5875ae3d38ad8
Root Agent Name       : lead_planner_architect
Sub-Agent 1 Name      : codebase_explorer (config: sub_agents/code_explorer.yaml)
Sub-Agent 2 Name      : precision_patcher (config: sub_agents/precision_patcher.yaml)
Provenance Status     : 100% VERIFIED & CRYPTOGRAPHICALLY CONFIRMED
```
