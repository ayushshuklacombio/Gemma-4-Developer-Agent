import hashlib
from pathlib import Path

def verify_d4():
    p = Path("experiments/experiment_D_specialization/D4.zip")
    sha = hashlib.sha256(p.read_bytes()).hexdigest()
    print(f"D4 SHA-256: {sha}")
    expected = "e2e9aab673f8a0ac1e2658028da4ec5eb3f1b8fef3dd59dd0478727b9470aa9f"
    assert sha == expected, f"D4 mismatch: {sha}"
    print("D4 integrity: 100% VERIFIED!")

if __name__ == '__main__':
    verify_d4()
