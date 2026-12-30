import os
import sys
import hashlib
import zipfile
import yaml
from pathlib import Path

BASE_DIR = Path('backup_022_baseline/submission_src_022')
VARIANTS = {
    'A1': Path('experiments/experiment_A_sampling/variant_A1_thinking1024'),
    'A2': Path('experiments/experiment_A_sampling/variant_A2_temp0'),
    'A3': Path('experiments/experiment_A_sampling/variant_A3_combined')
}

def get_hash(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()

class IncludeLoader(yaml.SafeLoader):
    pass

def load_yaml_with_includes(root_dir: Path, filepath: Path):
    def inc_constructor(loader, node):
        rel = loader.construct_scalar(node)
        target = (root_dir / rel).resolve()
        assert target.is_file(), f"Included file missing: {rel}"
        if target.suffix in ('.yaml', '.yml'):
            with open(target, 'r', encoding='utf-8') as f:
                return yaml.load(f, IncludeLoader)
        else:
            return target.read_text(encoding='utf-8')
    IncludeLoader.add_constructor('!include', inc_constructor)
    with open(filepath, 'r', encoding='utf-8') as f:
        return yaml.load(f, IncludeLoader)

print("=== STEP 3: STATIC VALIDATION REPORT ===")
base_files = {p.relative_to(BASE_DIR): get_hash(p) for p in BASE_DIR.rglob('*') if p.is_file()}
print(f"Baseline total files: {len(base_files)}")

validation_results = {}

for vname, vdir in VARIANTS.items():
    print(f"\n--- Validating Variant {vname} ({vdir.name}) ---")
    v_files = {p.relative_to(vdir): get_hash(p) for p in vdir.rglob('*') if p.is_file()}
    assert set(v_files.keys()) == set(base_files.keys()), "File set mismatch!"
    
    # Check which files differ
    diff_files = [f for f in v_files if v_files[f] != base_files[f]]
    print(f"Files differing from baseline: {[str(f) for f in diff_files]}")
    assert diff_files == [Path('configs/sampling.yaml')], f"Unexpected files differed: {diff_files}"
    
    # Load and validate agent.yaml
    agent_cfg = load_yaml_with_includes(vdir, vdir / 'agent.yaml')
    assert agent_cfg['name'] == 'lead_planner_architect', "Agent name mismatch!"
    assert agent_cfg['model'] == 'gemma-4-31b-it-qat-w4a16-ct', "Model mismatch!"
    tools = agent_cfg['tools']
    print(f"Agent declared tools count: {len(tools)}")
    expected_tools = [
        'run_command', 'read_file', 'edit_file', 'write_file', 'get_status', 'submit_patch',
        'get_code_neighbors', 'search_similar_code', 'get_code_subgraph'
    ]
    for t in expected_tools:
        assert t in tools, f"Missing tool {t}"
    
    # Check sub-agents
    sub_agent_tools = [t['agent_tool']['config_path'] for t in tools if isinstance(t, dict) and 'agent_tool' in t]
    print(f"Sub-agent tools declared: {sub_agent_tools}")
    assert sub_agent_tools == ['sub_agents/code_explorer.yaml', 'sub_agents/precision_patcher.yaml']
    for sa in sub_agent_tools:
        sa_cfg = load_yaml_with_includes(vdir, vdir / sa)
        assert sa_cfg['model'] == 'gemma-4-31b-it-qat-w4a16-ct'
        name_str = sa_cfg['name']
        print(f"  Loaded sub-agent {name_str} ({sa}) successfully.")
        
    # Check skills
    assert agent_cfg.get('skills') == ['skills/repo_navigation']
    skill_md = vdir / 'skills/repo_navigation/SKILL.md'
    assert skill_md.is_file()
    print("  Skill skills/repo_navigation verified.")
    
    # Inspect sampling.yaml
    samp = agent_cfg['generate_content_config']
    print(f"  Active sampling config: {samp}")
    if vname == 'A1':
        assert samp['temperature'] == 0.2 and samp['thinking_config']['thinking_budget'] == 1024
    elif vname == 'A2':
        assert samp['temperature'] == 0.0 and samp['thinking_config']['thinking_budget'] == 4096
    elif vname == 'A3':
        assert samp['temperature'] == 0.0 and samp['thinking_config']['thinking_budget'] == 1024
    
    # Build test zip archive and test integrity
    zip_path = vdir.parent / f"{vname}.zip"
    with zipfile.ZipFile(zip_path, 'w', compression=zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(vdir.rglob('*')):
            if p.is_file():
                zf.write(p, p.relative_to(vdir).as_posix())
    assert zip_path.is_file()
    with zipfile.ZipFile(zip_path, 'r') as zf:
        assert zf.testzip() is None
        print(f"  Zip archive {zip_path.name} built & CRC checked ({zip_path.stat().st_size} bytes, SHA-256: {get_hash(zip_path)})")
        
    validation_results[vname] = {
        'status': 'PASSED',
        'archive': zip_path.name,
        'size': zip_path.stat().st_size,
        'sha256': get_hash(zip_path),
        'diff_files': [str(f) for f in diff_files],
        'sampling': samp
    }

print("\nALL THREE VARIANTS PASSED 100% OF STATIC VALIDATION CHECKS!")
