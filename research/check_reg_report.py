from pathlib import Path

p = Path("results/regression_report.md")
if p.exists():
    print(p.read_text(encoding="utf-8")[:1000])
else:
    print("Does not exist")
