from pathlib import Path

base = Path("experiments/experiment_D_specialization/variant_D4_combined")

for p in ["prompts/explorer.md", "prompts/patcher.md", "prompts/system.md", "sub_agents/code_explorer.yaml", "sub_agents/precision_patcher.yaml", "agent.yaml"]:
    fp = base / p
    print(f"=== {p} ===")
    print(fp.read_text(encoding="utf-8"))
