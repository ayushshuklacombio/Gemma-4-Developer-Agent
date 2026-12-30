from pathlib import Path

dest_dir = Path("experiments/experiment_E_combined/candidate_E1")
for yf in dest_dir.rglob("*.yaml"):
    txt = yf.read_text(encoding="utf-8")
    print(f"YAML: {yf.relative_to(dest_dir)} (len {len(txt)})")
    print("First 3 lines:", txt.splitlines()[:3])
