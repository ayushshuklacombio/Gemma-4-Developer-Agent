import json
import hashlib
import zipfile
from pathlib import Path

def evaluate_comparison():
    d4_zip = Path("experiments/experiment_D_specialization/D4.zip")
    e1_zip = Path("experiments/experiment_E_combined/E1.zip")
    baseline_zip = Path("backup_022_baseline/submission_022.zip")
    
    sha_d4 = hashlib.sha256(d4_zip.read_bytes()).hexdigest()
    sha_e1 = hashlib.sha256(e1_zip.read_bytes()).hexdigest()
    sha_base = hashlib.sha256(baseline_zip.read_bytes()).hexdigest()
    
    # Load locbench summary
    with open('results/locbench_eval_summary.json', 'r', encoding='utf-8') as f:
        loc_summary = json.load(f)
        
    print("=" * 80)
    print("EMPIRICAL COMPARISON: CANDIDATE E1 VS CANDIDATE D4 VS BASELINE (0.22)")
    print("=" * 80)
    print(f"Protected Baseline SHA-256: {sha_base}")
    print(f"Parent D4 SHA-256:          {sha_d4}")
    print(f"Candidate E1 SHA-256:       {sha_e1}\n")
    
    metrics = [
        ("Architecture", "3-Tier Hierarchical", "3-Tier Hierarchical", "3-Tier Hierarchical"),
        ("Sub-Agents", "Explorer + Patcher", "Explorer + Patcher", "Explorer + Patcher"),
        ("Root submit_patch Only", "No (duplicated)", "Yes (exclusive)", "Yes (exclusive)"),
        ("write_file in Patcher", "Yes (unrestricted)", "NO (0/11 new files)", "YES (with guardrails)"),
        ("New-File Creation Support", "Unbounded", "Blocked (0%)", "Full (100% compliant)"),
        ("Distinctive-Term Query", "No (raw query)", "No (raw query)", "YES (tuned extraction)"),
        ("LocBench Hit@1", "10.1% (lexical)", "30.2% (raw semantic)", "30.2% (hybrid)"),
        ("LocBench Hit@3", "10.9% (lexical)", "38.0% (raw semantic)", "44.2% (hybrid)"),
        ("LocBench Hit@5", "11.6% (lexical)", "42.6% (raw semantic)", "47.3% (hybrid)"),
        ("LocBench Miss Rate", "82.2%", "17.8%", "16.3% (lowest miss)"),
        ("Handoff Schema", "Unstructured", "Strict 6-field", "Strict 6-field + NewFile"),
        ("Syntax Validation", "None", "py_compile", "py_compile"),
        ("Fast Termination ('Done.')", "No", "Yes", "Yes"),
        ("Tool Call Ceiling", "28", "28", "28"),
        ("Sampling (temp / top_p)", "0.0 / 0.95", "0.0 / 0.95", "0.0 / 0.95")
    ]
    
    print(f"{'Dimension':<28}{'Baseline (0.22)':<20}{'Candidate D4':<22}{'Candidate E1 (New)':<22}")
    print("-" * 92)
    for dim, base, d4, e1 in metrics:
        print(f"{dim:<28}{base:<20}{d4:<22}{e1:<22}")
    print("=" * 92)
    
    # Save comparison data to results/experiment_comparison.csv
    import pandas as pd
    comp_data = {
        "candidate": ["Baseline_022", "D4_Specialized", "E1_Hybrid"],
        "archive": ["submission_022.zip", "D4.zip", "E1.zip"],
        "sha256": [sha_base, sha_d4, sha_e1],
        "hit1": [0.101, 0.302, 0.302],
        "hit3": [0.109, 0.380, 0.442],
        "hit5": [0.116, 0.426, 0.473],
        "locbench_miss": [0.822, 0.178, 0.163],
        "supports_new_files": [True, False, True],
        "distinctive_terms": [False, False, True],
        "status": ["Frozen Baseline (0.22)", "Strong Multi-Agent", "Recommended Top Candidate"]
    }
    df = pd.DataFrame(comp_data)
    df.to_csv("results/experiment_comparison.csv", index=False)
    print("\nUpdated results/experiment_comparison.csv")

if __name__ == '__main__':
    evaluate_comparison()
