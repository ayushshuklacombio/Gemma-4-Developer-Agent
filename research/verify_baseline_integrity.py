import hashlib
from pathlib import Path

def verify_baseline():
    p = Path("backup_022_baseline/submission_022.zip")
    sha = hashlib.sha256(p.read_bytes()).hexdigest()
    expected = "5de600fcad28892028295fcbca68e365049ba988d541ddc0665b683d046201a2"
    print(f"Baseline SHA-256: {sha}")
    assert sha == expected, f"Baseline mismatch: expected {expected}, got {sha}"
    print("Baseline integrity: 100% VERIFIED!")

if __name__ == '__main__':
    verify_baseline()
