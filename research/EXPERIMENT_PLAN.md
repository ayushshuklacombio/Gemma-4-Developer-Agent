# PROJECT GEMMA — SYSTEMATIC EXPERIMENT PLAN

**Date**: November 17, 2026  
**Objective**: Systematically evaluate and advance the autonomous SWE agent from 0.22 (13/58) toward $\ge 0.29$ (17/58).  
**Protocol**: Single-variable ablations, offline evaluation, zero blind Kaggle submissions.

---

## 1. Experimental Variants

| Variant ID | Working Directory | Primary Variable Under Test | Description |
| :--- | :--- | :--- | :--- |
| **Control** | `experiments/baseline_reference/` | Frozen 0.22 Baseline | The untouched 0.22 hierarchical architecture (3 agents, 9 tools, temp=0.2, thinking=4096). |
| **Exp A** | `experiments/experiment_A_sampling/` | Sampling & Token Budget | Baseline architecture + `temp=0.0`, `thinking_budget=1024`, `max_output_tokens=6144`. |
| **Exp B** | `experiments/experiment_B_prompt/` | Prompting & Fast Exit | Exp A + Call-4 edit deadline, dual-layer heredoc edit fallback, and instant `Done.` token. |
| **Exp C** | `experiments/experiment_C_graph/` | Code Graph Reasoning | Testing isolated localization performance of `search_similar_code` & `get_code_neighbors` on repository call graphs. |
| **Exp D** | `experiments/experiment_D_analyzer/` | Lean 2-Agent Architecture | Root coder + read-only `code_analyzer` with strict 5-line schema and `skip_summarization: true`. |
| **Exp E** | `experiments/experiment_E_combined/` | Integrated Grandmaster | The combination of all validated improvements that pass acceptance criteria. |

---

## 2. Evaluation System & Metrics

For every experimental run, we record results in `results/task_level_results.csv`:

```csv
experiment_id,task_id,repo,resolved,agent_seconds,tool_calls,turns,failed_edits,empty_patch,timeout,error_type
```

### Key Evaluator Metrics:
1. **Pass Rate**: $\frac{\text{Passed Tasks}}{\text{Total Tasks}}$
2. **Baseline Retention**: Percentage of baseline-passing tasks that remain passed ($\text{must be } 100\%$).
3. **New Passes**: Tasks that failed in baseline but pass in candidate.
4. **Regressions**: Tasks that passed in baseline but fail in candidate ($\text{must be } 0$).
5. **Turn Latency & Token Economy**: Average seconds per turn and thinking tokens consumed.
6. **Patch Hygiene**: 0% accidental modifications to `tests/`, `conftest.py`, or `pytest.ini`.

---

## 3. Candidate Acceptance Protocol

A candidate configuration cannot be approved for submission unless it satisfies:
1. **Zero Regressions**: All 13 verified baseline-passing tasks must pass.
2. **Net Progression**: Must solve at least 1 previously unsolved task ($14+$ tasks).
3. **Budget Compliance**: Average task wall-clock $< 360$ seconds (guaranteeing completion within the 12-hour competition limit).
4. **Format & Security**: Zero unescaped curly braces in prompt markdown; zero forbidden tool calls.
5. **Explicit User Authorization**: Never submitted to Kaggle without direct user command.
