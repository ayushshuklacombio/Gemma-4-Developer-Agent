from pathlib import Path

p = Path("EXPERIMENT_D_MANIFEST.json")
if p.exists():
    print("=== D MANIFEST ===")
    print(p.read_text(encoding="utf-8")[:600])

p_rep = Path("EXPERIMENT_D_REPORT.md")
if p_rep.exists():
    print("=== D REPORT ===")
    print(p_rep.read_text(encoding="utf-8")[:600])
