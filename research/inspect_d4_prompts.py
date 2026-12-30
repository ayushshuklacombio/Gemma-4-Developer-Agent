from pathlib import Path

def inspect_d4():
    p = Path("experiments/experiment_D_specialization/candidate_D4/prompts/explorer.md")
    if p.exists():
        print(f"=== {p} ===")
        print(p.read_text(encoding="utf-8"))
    p_arch = Path("experiments/experiment_D_specialization/candidate_D4/prompts/lead_architect.md")
    if p_arch.exists():
        print(f"=== {p_arch} ===")
        print(p_arch.read_text(encoding="utf-8"))
    p_patcher = Path("experiments/experiment_D_specialization/candidate_D4/prompts/precision_patcher.md")
    if p_patcher.exists():
        print(f"=== {p_patcher} ===")
        print(p_patcher.read_text(encoding="utf-8"))

if __name__ == '__main__':
    inspect_d4()
