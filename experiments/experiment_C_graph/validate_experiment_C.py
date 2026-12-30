import os
import sys
import yaml
import zipfile
import hashlib
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
EXP_DIR = BASE_DIR / "experiments" / "experiment_C_graph"
PARENT_DIR = BASE_DIR / "experiments" / "baseline_reference" / "submission_src_022"

VARIANTS = {
    "C1": EXP_DIR / "variant_C1_selective_graph",
    "C2": EXP_DIR / "variant_C2_precision_patcher",
    "C3": EXP_DIR / "variant_C3_combined",
}

# Custom YAML Loader to handle !include tags safely during validation
class IncludeLoader(yaml.SafeLoader):
    pass

def include_constructor(loader, node):
    return f"!include {node.value}"

IncludeLoader.add_constructor("!include", include_constructor)

def sha256_file(filepath):
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(8192):
            h.update(chunk)
    return h.hexdigest()

def validate_variant(name, path):
    print(f"\n==========================================")
    print(f"Validating Variant {name} at {path}")
    print(f"==========================================")
    
    # 1. Check agent.yaml
    agent_yaml_path = path / "agent.yaml"
    assert agent_yaml_path.is_file(), f"Missing agent.yaml in {name}"
    with open(agent_yaml_path, "r", encoding="utf-8") as f:
        agent_cfg = yaml.load(f, Loader=IncludeLoader)
    print(f"  [OK] agent.yaml parsed successfully: name={agent_cfg.get('name')}")
    
    # 2. Check configs/sampling.yaml
    sampling_path = path / "configs" / "sampling.yaml"
    assert sampling_path.is_file(), f"Missing configs/sampling.yaml in {name}"
    with open(sampling_path, "r", encoding="utf-8") as f:
        sampling_cfg = yaml.safe_load(f)
    print(f"  [OK] sampling.yaml parsed: temp={sampling_cfg.get('temperature')}, thinking_budget={sampling_cfg.get('thinking_config', {}).get('thinking_budget')}")
    
    # 3. Check sub_agents
    sub_agents_dir = path / "sub_agents"
    assert sub_agents_dir.is_dir(), f"Missing sub_agents directory in {name}"
    for sa_file in sorted(sub_agents_dir.glob("*.yaml")):
        with open(sa_file, "r", encoding="utf-8") as f:
            sa_cfg = yaml.load(f, Loader=IncludeLoader)
        print(f"  [OK] Sub-agent parsed: {sa_file.name} -> {sa_cfg.get('name')}, tools={sa_cfg.get('tools')}")
        
    # 4. Check skills
    skill_dir = path / "skills" / "repo_navigation"
    assert (skill_dir / "SKILL.md").is_file(), f"Missing SKILL.md in {name}"
    assert (skill_dir / "scripts" / "fast_ast_grep.py").is_file(), f"Missing fast_ast_grep.py in {name}"
    assert (skill_dir / "scripts" / "sandbox_test_runner.py").is_file(), f"Missing sandbox_test_runner.py in {name}"
    print(f"  [OK] repo_navigation skills verified")
    
    # 5. Check prompts
    prompts_dir = path / "prompts"
    for p in ["system.md", "explorer.md", "patcher.md"]:
        assert (prompts_dir / p).is_file(), f"Missing prompt {p} in {name}"
    print(f"  [OK] Prompts verified: system.md, explorer.md, patcher.md")
    
    # 6. Build zip package
    zip_path = EXP_DIR / f"{name}.zip"
    if zip_path.is_file():
        zip_path.unlink()
        
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(path):
            for file in sorted(files):
                full_p = Path(root) / file
                rel_p = full_p.relative_to(path)
                zf.write(full_p, arcname=str(rel_p).replace("\\", "/"))
                
    h = sha256_file(zip_path)
    sz = zip_path.stat().st_size
    print(f"  [CREATED] {zip_path.name} ({sz:,} bytes) | SHA-256: {h}")
    return h, sz

def main():
    results = {}
    for name, path in VARIANTS.items():
        h, sz = validate_variant(name, path)
        results[name] = {"sha256": h, "size": sz}
        
    print("\n==========================================")
    print("EXPERIMENT C (C1, C2, C3) VALIDATION SUMMARY")
    print("==========================================")
    for name, data in results.items():
        print(f"  {name}: {data['sha256']} ({data['size']} bytes)")

if __name__ == "__main__":
    main()
