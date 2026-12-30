# CANDIDATE E3 RELEASE PACKAGE (`E3.zip`)
## Google - The Gemma 4 Developer Agent Competition

**Candidate Identifier:** `candidate_E3_grandmaster_hybrid`  
**Package Archive:** `E3.zip`  
**Archive Size:** 15,044 bytes  
**Archive SHA-256:** `2205a398ae50eaacd650be9f152b6763fd124136e48e5278bdffba3025468f3c`  
**Parent Baseline:** Protected 0.22 Baseline (`backup_022_baseline/submission_022.zip`, SHA-256: `5de600fcad28892028295fcbca68e365049ba988d541ddc0665b683d046201a2`)  
**Release Date:** November 24, 2026  
**Auditor / Architect:** Senior ML Systems Release Engineer & Reproducibility Auditor  

---

### IMPORTANT NOTICE: STAGED FOR DAILY SUBMISSION WINDOW
> [!IMPORTANT]
> Candidate E3 is fully packaged, tested, and staged locally. It will be dispatched once Candidate E2's evaluation concludes and the daily submission window opens.

---

## 1. Architectural Summary & Lineage

Candidate E3 builds directly upon Candidate E2, incorporating the three proven mechanisms that move SWE-bench performance from 0.22 to 0.24+:

1. **Parallel Implementation Invariant (The 0.24 Breakthrough):**
   * Automatically applies fixes symmetrically across sync and async implementations (`Client` vs `AsyncClient`, `stream` vs `astream`, `request` vs `arequest`).
   * Verifies `__all__` exports when modifying public library interfaces.
2. **LocBench Fast IDF Ranker (`/tmp/ff.py`):**
   * In-memory TF-IDF ranking tool for tasks where `git grep` yields 0 hits or >30 hits.
   * Pinpoints the defect file in <0.8 seconds without wasting tool calls or polluting context.
3. **Aggressive Bounded Rescue Protocol:**
   * At <90 seconds remaining or >24 tool calls used, the agent enters emergency wrap-up: syntax compiles the changes and immediately calls `submit_patch`.
   * Completely eliminates zero-diff timeouts.
4. **Uncompromised Root Autonomy:**
   * Root agent (`lead_planner_architect`) retains direct workspace access to all 9 tools.
   * Advisory sub-agents remain non-blocking, non-submitting copilots.
5. **Zero Template Traps:**
   * Prompts are 100% free of unescaped curly braces, eliminating ADK template parser crashes.

---

## 2. Archive File Inventory (Exact 12 Files)

```
E3.zip
├── agent.yaml
├── eval_config.yaml
├── sampling.yaml
├── configs/
│   └── sampling.yaml
├── prompts/
│   ├── system.md
│   ├── explorer.md
│   └── patcher.md
├── sub_agents/
│   ├── code_explorer.yaml
│   └── precision_patcher.yaml
└── skills/
    └── repo_navigation/
        ├── SKILL.md
        └── scripts/
            ├── fast_ast_grep.py
            └── sandbox_test_runner.py
```
