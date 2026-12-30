import hashlib
from pathlib import Path

files = {
    "Baseline": ("backup_022_baseline/submission_022.zip", "5de600fcad28892028295fcbca68e365049ba988d541ddc0665b683d046201a2"),
    "D4": ("experiments/experiment_D_specialization/D4.zip", "e2e9aab673f8a0ac1e2658028da4ec5eb3f1b8fef3dd59dd0478727b9470aa9f"),
    "E1": ("experiments/experiment_E_combined/E1.zip", "5ba11502e625059b702c685565e4adc90ee77f9e98e3ed12adb5875ae3d38ad8"),
}

for name, (path, expected) in files.items():
    p = Path(path)
    assert p.exists(), f"File {path} does not exist!"
    sha = hashlib.sha256(p.read_bytes()).hexdigest()
    assert sha == expected, f"Hash mismatch for {name}: expected {expected}, got {sha}"
    print(f"Verified {name} ({p.name}): {sha} ({p.stat().st_size} bytes)")
print("\nAll files 100% verified!")
