from pathlib import Path

lines = Path("results/regression_report.md").read_text(encoding="utf-8").splitlines()
print(f"Total lines: {len(lines)}")
for l in lines[30:80]:
    print(l)
