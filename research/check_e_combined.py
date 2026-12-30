from pathlib import Path

p = Path("experiments/experiment_E_combined")
for f in p.rglob("*"):
    print(f.relative_to(p))
