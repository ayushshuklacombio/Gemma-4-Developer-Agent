# CANDIDATE E2 RELEASE PACKAGE (`E2.zip`)
## Google - The Gemma 4 Developer Agent Competition

**Candidate Identifier:** `candidate_E2_resilient_hybrid`  
**Package Archive:** `E2.zip`  
**Archive Size:** 13,497 bytes  
**Archive SHA-256:** `0d57797e579756dfc28e7246991f9ffc3836ae6992157a87a14a85b12057e1a6`  
**Parent Baseline:** Protected 0.22 Baseline (`backup_022_baseline/submission_022.zip`, SHA-256: `5de600fcad28892028295fcbca68e365049ba988d541ddc0665b683d046201a2`)  
**Release Date:** November 23, 2026  
**Auditor / Architect:** Senior ML Systems Release Engineer & Reproducibility Auditor  

---

### IMPORTANT NOTICE: NO SUBMISSION DISPATCHED
> [!IMPORTANT]
> This package represents a pre-flight staging artifact. **No new Kaggle submission has been made, no external evaluation has been initiated, and no official public leaderboard score exists for Candidate E2.**

---

## 1. Architectural Summary & Lineage

Candidate E2 is derived directly from the verified 0.22 baseline (`submission_022.zip`), restoring all proven baseline capabilities while addressing the failure mechanisms discovered during the Experiment F forensic investigation:

1. **Uncompromised Root Autonomy (No Delegation Bottleneck):**
   * The primary agent (`lead_planner_architect`) retains direct workspace bindings for all six core tools: `read_file`, `edit_file`, `write_file`, `run_command`, `get_status`, and `submit_patch`.
   * Root can independently inspect source files, locate defects, apply edits, validate syntax, and submit patches without delegating to a sub-agent.
2. **Advisory Copilot Model:**
   * Sub-agents (`codebase_explorer` and `precision_patcher`) are retained strictly as optional advisory tools.
   * If a sub-agent fails, raises a schema error, or returns an empty response, Root intercepts the error and immediately proceeds with direct tool execution.
   * Root agent retains exclusive authority over `submit_patch`. Sub-agents are never permitted to submit patches.
3. **Defensive Code-Graph Detection:**
   * Code-graph embeddings exist only for four repositories: `fastapi`, `rich`, `requests`, and `httpx`.
   * For all other repositories (Django, SymPy, scikit-learn, pytest, etc.), graph tools are cleanly bypassed in favor of distinctive-term lexical grep, eliminating wasted turns and tool exceptions.
4. **Zero In-Container Script Dependencies:**
   * Removed all prompt references to `python3 skills/repo_navigation/scripts/...` that previously failed in Container A with `[Errno 2] No such file or directory`.
   * All in-container validation executes via standard container commands: `python3 -m py_compile`, `pytest`, `git grep`, and `git diff`.
5. **Guarded File Creation:**
   * `write_file` is available to Root for tasks requiring genuinely new source files, with strict prohibitions against touching test directories (`tests/`) or build/runner configs (`conftest.py`, `pytest.ini`, `pyproject.toml`, `setup.cfg`, `tox.ini`).
6. **Deterministic Reasoning & Sampling:**
   * Temperature: `0.0` (greedy decoding).
   * Thinking budget: `1024` tokens.
   * `include_thoughts: true` (retains chain-of-thought coherence across multi-turn context).
   * Fast termination: outputs `Done.` immediately upon `submit_patch` confirmation.

---

## 2. Summary of Modifications Relative to Baseline 0.22

| File | Change Relative to 0.22 Baseline | Rationale |
| :--- | :--- | :--- |
| `agent.yaml` | Preserved all 11 tool bindings on `lead_planner_architect` | Restores complete root-level autonomy; eliminates single-point-of-failure delegation. |
| `configs/sampling.yaml` | `temperature: 0.0`, `thinking_budget: 1024`, `include_thoughts: true` | Eliminates timeout risks from 4096 budget; ensures deterministic greedy generation and multi-turn thought retention. |
| `eval_config.yaml` | Preserved 0.22 calibrated limits: `max_tool_calls: 28`, `timeout_seconds: 240`, `max_turns: 80` | Respects the 12-hour competition ceiling across ~120 tasks. |
| `prompts/system.md` | Refactored: Root autonomy, defensive graph routing, distinctive terms, purged `skills/` script calls, guarded `write_file`, fast exit (`Done.`) | Replaces broken container script calls with native bash/python commands and enforces safe file editing. |
| `prompts/explorer.md` | Refactored: Read-only enforcement, defensive graph routing, purged `skills/` script calls | Prevents sub-agent from attempting file edits or invalid script calls. |
| `prompts/patcher.md` | Refactored: Precision editing, syntax check, prohibited `submit_patch`, purged `skills/` script calls | Focuses patcher on minimal edits; submission is reserved exclusively for Root. |
| `skills/repo_navigation/*` | Retained in filesystem for ADK SkillRegistry schema compliance | Purged runtime invocations from prompts while preserving schema validation. |

---

## 3. Offline Validation & E2.1 Diagnostic Summary

* **Phase 2 Enriched Six-Task Benchmark:**
  * Zero container execution errors.
  * 100% clean patch application in Container B (`git apply` return code 0 on all 6 tasks).
  * 100% path safety verified without `--unsafe-paths`.
  * Initial raw screen: 4/6 tasks passed grading tests; 2 tasks (`sympy` and `pytest`) failed in the local mock runner.
* **E2.1 Targeted Forensic Diagnosis:**
  * Re-evaluation from clean checkouts proved conclusively that the two failures were **ENVIRONMENT / HARNESS FAILURES** caused by host Anaconda packages shadowing the local test workspace.
  * Under proper container isolation (`sys.path` prioritized to repository checkout, mirroring Kaggle's Container B `PYTHONSAFEPATH=1`), **both tasks pass 100% of grading tests with exit code 0**.
  * True effective resolution rate: **6 / 6 (100%)** on the enriched diagnostic screen.

---

## 4. Archive Verification & Cryptographic Provenance

Every file inside `E2.zip` was verified via independent extraction:

| Archive Member | Size (Bytes) | SHA-256 Checksum |
| :--- | :---: | :--- |
| `agent.yaml` | 558 | `fcb2be897aaf319f9de7d5c995feff48cf6c4e84ec6a18fd7a1e6939af486b57` |
| `eval_config.yaml` | 94 | `916cf6cb34a6cc3de39837fa72cac681599b9ac2a3ee0b893adadfd36474c531` |
| `sampling.yaml` | 119 | `23ab53ea50942aa30e5d577669acbdf5c4794d0c2029e51efbb4218b3a87c000` |
| `configs/sampling.yaml` | 119 | `23ab53ea50942aa30e5d577669acbdf5c4794d0c2029e51efbb4218b3a87c000` |
| `prompts/system.md` | 6,628 | `76d6f923761e986a545268a1db359ce488238cefedfbd44669183177d7bd1e7d` |
| `prompts/explorer.md` | 2,082 | `9c2137ef3ad9ba7492fb69cd83916af9ac8edc9d569e66e5c6f06bc1f0606e72` |
| `prompts/patcher.md` | 2,225 | `ab789aa43dbd2f40d30477b709c9dde2deda017c8dfcb93402e9d0e435080ead` |
| `sub_agents/code_explorer.yaml` | 493 | `bbd5f221c60ad543118581229e7bb83b4e526f226f6ed842e228ec010b9af032` |
| `sub_agents/precision_patcher.yaml` | 430 | `64bbb306abb50c462ccd8a3b651dbd436a73481de562756fa7ad3c002330838d` |
| `skills/repo_navigation/SKILL.md` | 1,026 | `ae173596ab01fe869ecef31b7b0843123887859599f6f23ad2b8cfc246edd89c` |
| `skills/repo_navigation/scripts/fast_ast_grep.py` | 9,249 | `7dc0278e366e4e2bcd81b5668a48b85344816651536ae183af7cbbc66743caaf` |
| `skills/repo_navigation/scripts/sandbox_test_runner.py` | 6,732 | `5c1e7267dcf67be5a0f89e3207917231ea71cdb09de2b42ef66a25e836609309` |

---

## 5. Known Limitations & Operating Boundaries

1. **Code-Graph Boundary:** Graph querying tools must only be invoked when evaluating `fastapi`, `rich`, `requests`, or `httpx`. The prompt explicitly instructs the agent to bypass graph tools on other repos.
2. **Context Compaction:** When tasks require long exploration traces, vLLM's 32,768 context limit is preserved by the 1024 thinking budget and 28 tool-call ceiling.
3. **Hardware Requirement:** Target deployment requires 4x NVIDIA L4 GPUs running vLLM with `gemma-4-31b-it-qat-w4a16-ct`.

---

## 6. Reproduction Instructions

To independently verify the release package:
```bash
# 1. Verify archive checksum
sha256sum experiments/experiment_E_combined/candidate_E2_release/E2.zip
# Expected: 0d57797e579756dfc28e7246991f9ffc3836ae6992157a87a14a85b12057e1a6

# 2. Run automated pre-flight audit
python experiments/experiment_E_combined/candidate_E2_release/verify_extracted_archive.py
```
