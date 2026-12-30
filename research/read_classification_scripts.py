from pathlib import Path

for script_name in ["research/analyze_localization_signals.py", "research/run_retrieval_comparison.py"]:
    p = Path(script_name)
    if p.exists():
        print(f"=== {script_name} ===")
        print(p.read_text(encoding='utf-8'))
