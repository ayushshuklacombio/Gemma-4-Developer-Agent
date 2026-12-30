# Google — The Gemma 4 Developer Agent Competition
### Single-Agent vs. Multi-Agent SWE-bench Architectures, AST Parallel-Edit Verification, SQLite Working Memory, and Full Public/Private Leaderboard Audit

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python: 3.10+](https://img.shields.io/badge/Python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.13-blue.svg)](https://www.python.org/)
[![Competition: Gemma 4 Developer Agent](https://img.shields.io/badge/Kaggle-Gemma%204%20Developer%20Agent-0ea5e9.svg)](https://www.kaggle.com/competitions/gemma-4-developer-agent)
[![Public LB](https://img.shields.io/badge/Public%20LB%20(v7.1)-0.18%20(Rank%201%2C497%2F7%2C139)-emerald.svg)](#verified-kaggle-leaderboard-progression)
[![Private LB](https://img.shields.io/badge/Best%20Private%20(G1)-0.15%20(0.15%2F0.15)-14b8a6.svg)](#verified-kaggle-leaderboard-progression)
[![Reproducibility: Verified Ledger](https://img.shields.io/badge/Reproducibility-Full%209--Run%20Ledger-teal.svg)](experiments/kaggle_submissions_verified.csv)

---

**Author:** **Ayush Shukla** (Independent Student Researcher)  
📧 **Correspondence:** [ayushshuklaivyleague@gmail.com](mailto:ayushshuklaivyleague@gmail.com) | 🆔 **ORCID:** [0009-0003-8207-4226](https://orcid.org/0009-0003-8207-4226)  
🏁 **Kaggle Team:** `Ayush Shukla` (`ayushivy`) · `9` logged submissions (`9` complete, `0` errored)

---

## 🔬 Executive Highlights &bull; In Brief

- **Full-History Public & Private Audit (9/9 Completed Runs):** Under Kaggle's `swegemma` two-container SWE-bench harness (`4 × NVIDIA L4`, `gemma-4-31b-it-qat-w4a16-ct`, Single Base Model Rule), **`v7.1`** achieved our best **Public LB of `0.18`** (`0.13` Private; **Rank `#1,497 / 7,139`** on the public leaderboard CSV snapshot, where Top 5 Public sat at `0.24`). Auditing post-competition private scores revealed that **`G1`** (native 9-tool single agent with parallel sync/async invariant, LocBench IDF fallback, and bounded rescue) achieved our best **Private LB of `0.15`** (`0.15` Public / `0.15` Private, **zero public-to-private drop**), versus Top 5 Private at **`0.22`**.
- **Clean Single-Agent vs. Multi-Agent (`agent_tool` + `skills/`) Failure Mode:** Across all nine live evaluations, **every native single-agent configuration scored `0.13–0.18` Public (`0.12–0.15` Private)**, while **both multi-agent `agent_tool` + `skills/repo_navigation` submissions (`E1` and `E2`) scored `0.00 / 0.00`** with `Status: COMPLETE` and `Error: None`. Forensic audits (`experiments/experiment_F_forensic/`) traced the regression to delegation/tool-packaging friction and template/script path assumptions inside the air-gapped harness.
- **129-Task Gold-Patch Empirical Audit (`tasks.jsonl`):** Inspecting the 129 development tasks across `fastapi/fastapi` (`67`), `Textualize/rich` (`48`), `psf/requests` (`13`), and `encode/httpx` (`1`) exposed structural properties directly encoded into our G3/G6/G7 candidates: only **`10/129` (`7.8%`)** issues explicitly mention the target filename, **`38/129` (`29.5%`)** patches modify multiple files, **`23/129` (`17.8%`)** involve `async`/`AsyncClient`, **`15/129` (`11.6%`)** edit FastAPI `docs_src/`, `requests` lives under `src/requests/`, and `httpx` splits code across **both `src/httpx/` and `src/ahttpx/`**. Our compact Repo Architecture Map directly covers **`87/129` (`67.4%`)** hot files plus **`15/129` (`11.6%`)** `docs_src/` tasks.
- **Deterministic Tooling & AST Parallel-Edit Guard (`Candidate G7`):** Built on top of Luis Specian's MIT-licensed `V24 repo-tools` (`flow.py` SQLite working memory, docstring-folding `show.py`, multi-hunk line-number `edit.py`, and `check_patch.py`), we engineered `parallel_warnings()` inside [`experiments/candidate_G7_apex/skills/repo-tools/scripts/check_patch.py`](experiments/candidate_G7_apex/skills/repo-tools/scripts/check_patch.py) to catch untouched `src/httpx/` ↔ `src/ahttpx/`, `fastapi/_compat/v2.py` ↔ `v1.py`, and same-file `Client` ↔ `AsyncClient` counterparts automatically. Local 4-arm ablation verified **100% catch rate** on injected omissions and **`0` false positives** on shared-constant edits.
- **Decisive Negative Result Logged Transparently (`G7` Live Private Score):** Despite clearing every local preflight and 4-arm functional ablation check, **`G7` scored `0.13` Public / `0.08` Private on Kaggle** — underperforming native single-agent **`G1` (`0.15 / 0.15`)** and **`v7.1` (`0.18 / 0.13`)**. On the final blind evaluation, the tighter `6`-minute cap and `run_skill_script` indirection introduced measurable friction compared to clean native single-agent tools (`run_command`, `read_file`, `edit_file`, `write_file`, `get_status`, `submit_patch`).

---

## 📐 System Architecture

```text
┌──────────────────────────────────────────────────────────────────────────────┐
│            GOOGLE — THE GEMMA 4 DEVELOPER AGENT EVALUATION STACK             │
│     4 × NVIDIA L4 (96 GB VRAM) · max_model_len = 32,768 · Single Base Model  │
└──────────────────────────────────────────────────────────────────────────────┘
                                       │
         ┌─────────────────────────────┼─────────────────────────────┐
         ▼                             ▼                             ▼
┌─────────────────────┐  ┌───────────────────────────┐  ┌─────────────────────┐
│  Native Single-     │  │  Multi-Agent Hybrid       │  │  V24 Repo-Tools +   │
│  Agent Family       │  │  (E1 / E2 — 0.00 Audit)   │  │  AST Guard (G5–G7)  │
│  (v5–v8, G1–G3)     │  │                           │  │                     │
├─────────────────────┤  ├───────────────────────────┤  ├─────────────────────┤
│ • 1 LlmAgent (31B)  │  │ • lead_planner_architect  │  │ • run_skill_script  │
│ • Direct native     │  │ • agent_tool sub-agents:  │  │ • flow.py (SQLite)  │
│   tools (6 or 9)    │  │   codebase_explorer +     │  │ • show.py / edit.py │
│ • /tmp/ff.py IDF    │  │   precision_patcher       │  │ • check_patch.py +  │
│ • Sync/Async rule   │  │ • skills/repo_navigation  │  │   parallel_warnings │
│ • Bounded rescue    │  │   (0.00 on Kaggle LB)     │  │ • 6m wall-clock cap │
└──────────┬──────────┘  └─────────────┬─────────────┘  └──────────┬──────────┘
           │                           │                           │
           ▼                           ▼                           ▼
   Container A (Edit) ──► git add -N . && git diff HEAD ──► Container B (pytest)
```

---

## 🏆 Verified Kaggle Leaderboard Progression

All 9 submissions were retrieved directly from the Kaggle API on `2026-12-30` and archived verbatim in [`experiments/kaggle_submissions_verified.csv`](experiments/kaggle_submissions_verified.csv).

| Ref | Date (UTC) | Candidate | Architecture | Public LB | Private LB | Notes |
| :---: | :--- | :--- | :--- | :---: | :---: | :--- |
| `57649027` | `2026-10-26` | Initial Baseline | Single-Agent | `0.13` | `0.13` | Baseline configuration |
| `57699645` | `2026-10-27` | `v5` | Single-Agent (16k tokens) | `0.13` | `0.13` | Fixed grep + resilient edit fallback |
| `57742222` | `2026-10-28` | `v6` | Single-Agent (8k tokens) | `0.17` | `0.12` | Note-taking memory + `docs_src/` routing |
| **`57867048`** | `2026-11-01` | **`v7.1`** | **Single-Agent (native tools)** | **`0.18`** | `0.13` | **Best Public LB** (Public Rank `#1,497 / 7,139`) |
| `57947408` | `2026-11-03` | `v8` | Single-Agent (IDF + call-5 edit) | `0.17` | `0.13` | Added `/tmp/ff.py` IDF + no-restatement rule |
| `58600454` | `2026-11-20` | `E1` | Multi-Agent (`agent_tool` + `skills/`) | `0.00` | `0.00` | Forensic investigation in Experiment F |
| `58788837` | `2026-11-23` | `E2` | Multi-Agent (`agent_tool` + `skills/`) | `0.00` | `0.00` | Root autonomy + curly-brace fix; still `0.00` |
| **`59040042`** | `2026-11-28` | **`G1`** | **Single-Agent (9 native tools, 8m)** | `0.15` | **`0.15`** | **Best Private LB** (`0.00` pub→priv drop) |
| `59145737` | `2026-11-30` | `G7` | Single-Agent `V24 repo-tools` + AST guard (6m) | `0.13` | `0.08` | Negative live generalization result |

**Leaderboard Reference Points (Kaggle API, `2026-12-30`):**
- **Final Public LB Snapshot (`7,139` teams):** Top 5 tied at **`0.24`**; `Ayush Shukla` (`ayushivy`) at **Rank `#1,497 / 7,139`** (`0.18`).
- **Final Private LB View API:** Top 5 at **`0.22`** (`zegggg`, `Frank G.`, `SkyeWalk`) / **`0.20`** (`Neo Juan`, `[misis x msu x hse] gemmatogen`).
- **Run-to-Run Noise Context:** With `N ≈ 58` public tasks, one solved task shifts the score by `≈ 0.017`, and identical archives are known to swing due to stochastic decoding and runtime truncation.

---

## 🧪 Controlled Experiments & Ablation Results

### 1. Local 129-Task Empirical Dataset Audit (`tasks.jsonl`)

| Repository | Tasks | Share | Key Structural Findings |
| :--- | :---: | :---: | :--- |
| `fastapi/fastapi` | `67` | `51.9%` | Hot files: `dependencies/utils.py` (`27`), `routing.py` (`16`), `_compat/v2.py` (`13`), `openapi/utils.py` (`12`), plus `docs_src/` (`15`). |
| `Textualize/rich` | `48` | `37.2%` | Hot files: `console.py` (`7`), `cells.py` (`6`), `segment.py` (`5`), `markdown.py` (`5`), `syntax.py` (`4`). |
| `psf/requests` | `13` | `10.1%` | Source lives under `src/requests/` (`utils.py`, `models.py`, `adapters.py`). |
| `encode/httpx` | `1` | `0.8%` | Dual directory split: both `src/httpx/` and `src/ahttpx/` require mirrored edits. |

Cross-repo patch anatomy: **`38 / 129` (`29.5%`)** multi-file patches · **`23 / 129` (`17.8%`)** `async`/`AsyncClient` changes · **`10 / 129` (`7.8%`)** explicitly name the edited file in the issue text.

### 2. Candidate G7 Four-Arm Functional Ablation (`ablation_results.csv`)

Measured locally in isolated Git sandboxes via [`experiments/candidate_G7_apex/run_ablation_suite.py`](experiments/candidate_G7_apex/run_ablation_suite.py) (note: this tests **deterministic tool behavior**, not 31B model resolution rate):

| Candidate Arm | SQLite State Preserved | Caught Missed `src/ahttpx/` | Caught Missed `_compat/v1.py` | False Positive on Shared Constant | Runtime (ms) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `V24_baseline` (`G5_v24`) | `True` | `False` | `False` | `False` | `22,188.5` |
| **`G7_full`** | **`True`** | **`True`** | **`True`** | **`False`** | `16,583.5` |
| `G7_without_AST_guard` | `True` | `False` | `False` | `False` | `13,711.5` |
| `G7_without_SQLite_memory` | `False` | `True` | `True` | `False` | `16,654.0` |

### 3. Additional Staged Candidates (Built & Validated Locally, Not Submitted)

| Candidate | Directory | Key Mechanism |
| :--- | :--- | :--- |
| **`G2`** | [`experiments/candidate_G2_rank1/`](experiments/candidate_G2_rank1/) | Lean 4-file single agent (`max_tool_calls: 36`), token-clock no-restatement rule, `{problem_description}` pinning. |
| **`G3`** | [`experiments/candidate_G3_rank1_data_driven/`](experiments/candidate_G3_rank1_data_driven/) | Lean-6 toolset (drops 3 graph tools to save ~600 schema tokens/turn) + 129-task Repo Architecture Map. |
| **`G4`** | [`experiments/candidate_G4_sequential_critic/`](experiments/candidate_G4_sequential_critic/) | Native ADK `SequentialAgent` pairing `temp=0.2` Solver (`swe_solver`) → `temp=0.0` fresh-context Critic (`patch_auditor`). |
| **`G5` / `G6`** | [`experiments/candidate_G5_v24_repotools/`](experiments/candidate_G5_v24_repotools/) / [`G6`](experiments/candidate_G6_grandmaster/) | Upstream MIT `V24 repo-tools` baseline (`G5`) + 129-task parallel/path rules & `6`-minute wall-clock cap (`G6`). |

---

## 🔍 Key Technical Takeaways & Limitations

1. **Why Clean Native Single-Agent Won Internally:** On `gemma-4-31b-it-qat-w4a16-ct`, simpler direct tool bindings (`G1`: `0.15 / 0.15`, `v7.1`: `0.18 / 0.13`) generalized substantially better than both `agent_tool` multi-agent delegation (`E1`/`E2`: `0.00 / 0.00`) and `run_skill_script` wrappers (`G7`: `0.13 / 0.08`).
2. **ADK Template Hazard Caught Before G1/E2 Re-Package:** Unescaped JSON curly braces inside `prompts/system.md` trigger Google ADK session-state placeholder parsing errors; every G-series prompt was audited to allow only valid ADK state variables (`{problem_description}`, `{hints?}`, `{solver_summary?}`).
3. **Local Hardware Boundary:** This repository documents local **schema, tool-contract, Git-apply, and ablation tests** run on CPU. Actual `gemma-4-31b-it-qat-w4a16-ct` inference requires `4 × NVIDIA L4` GPUs (`96 GB` VRAM) and the proprietary `swegemma` / `adk-submission` container harness.
4. **Upstream Data Excluded:** Competition dataset files (`tasks.jsonl`), downloaded third-party notebooks (`temp_*`, `reference_kernels/`), smoke-test dummy weights (`adapter_model.safetensors`), and binary ZIP duplicates are excluded via `.gitignore`.

---

## 📁 Repository Structure

```text
├── LICENSE                                  # MIT License (Copyright 2026 Ayush Shukla)
├── HARNESS_README.md                        # swegemma / adk-submission reference documentation
├── build_and_validate_submission.py         # Declarative YAML / !include schema validator & packager
├── experiments/
│   ├── kaggle_submissions_verified.csv      # Complete 9-submission Public + Private API ledger
│   ├── experiment_A_sampling/               # Sampling & thinking-budget ablations
│   ├── experiment_B_prompt/                 # Prompt, call-budget, and fast-exit ablations
│   ├── experiment_C_graph/                  # Graph tool selectivity & patcher contracts
│   ├── experiment_D_specialization/         # Handoff & tool-partitioning ablations
│   ├── experiment_E_combined/               # E1/E2/E3 release audits, E2.1 diagnostics, consistency audit
│   ├── experiment_F_forensic/               # Forensic root-cause report on E1 0.00 regression
│   ├── candidate_G1_single_agent/           # Best Private LB (0.15 / 0.15, Ref 59040042)
│   ├── candidate_G2_rank1/                  # 36-call token-clock + task-pinned single agent
│   ├── candidate_G3_rank1_data_driven/      # Lean-6 single agent + 129-task Repo Map
│   ├── candidate_G4_sequential_critic/      # Two-mode SequentialAgent (temp 0.2 -> 0.0)
│   ├── candidate_G5_v24_repotools/          # Upstream MIT V24 repo-tools (LICENSE.txt + NOTICE.txt)
│   ├── candidate_G6_grandmaster/            # V24 + 129-task rules + 6m cap
│   └── candidate_G7_apex/                   # V24 + AST parallel_warnings() + 4-arm ablation suite
├── kaggle_kernel_v7/                        # Best Public LB v7.1 notebook (0.18 / 0.13, Ref 57867048)
├── research/                                # Task classification, localization, and audit scripts
├── results/                                 # Experiment comparison CSVs & classification manifest
├── prompts/, skills/, sub_agents/           # Root workspace agent configs & scripts
└── submission_src/, submission_src_v9/      # Early single-agent source snapshots
```

---

## 🛠️ Reproducibility & Verification Commands

```bash
# 1. Verify Candidate G3 local schema, embedded /tmp/ff.py syntax, and task templating
python experiments/candidate_G3_rank1_data_driven/run_local_check.py

# 2. Run Candidate G7 4-arm deterministic tool & AST-guard ablation suite
python experiments/candidate_G7_apex/run_ablation_suite.py

# 3. Validate declarative submission schema for submission_src/
python build_and_validate_submission.py
```

---

## 🙏 Attribution & Third-Party Notices

- **`V24 repo-tools` (`experiments/candidate_G5_v24_repotools/`, `G6`, `G7`):** Created by **Luis Specian** (MIT License, upstream: [lspecian/gemma4-moving-failures](https://github.com/lspecian/gemma4-moving-failures)), preserved with original `LICENSE.txt` and `NOTICE.txt` intact.
- **Community Research References:** Informed by public analyses and baselines from **Ryan Holbrook** (competition starter & harness docs), **Igor Zharov** (`flexonafft`), **Wilmer E. Henao** (`verracodeguacas`), **honghanhhh**, **Mikkel Chávez Petersen** (`bliverrigpdoge`), **xingling**, **nobanks**, **Roman Rozen**, **Dmitrii Gluzdov**, **Hitarth Jain**, **robinamirbahar**, and **Evgenii Dvorkin** (`evgendvorkin`).

---

## 📄 License

Original scripts, documentation, configurations, and the `parallel_warnings()` AST verification extension in this repository are released under the **[MIT License](LICENSE)** (`Copyright (c) 2026 Ayush Shukla`). Upstream `V24 repo-tools` files inside `candidate_G5_v24_repotools/`, `candidate_G6_grandmaster/`, and `candidate_G7_apex/` retain their original MIT license (`Copyright (c) 2026 Luis Specian`) in `LICENSE.txt` and `NOTICE.txt`.
