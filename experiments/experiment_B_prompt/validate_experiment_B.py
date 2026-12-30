import os
import sys
import hashlib
import zipfile
import yaml
import json
from pathlib import Path

PARENT_A3_DIR = Path('experiments/experiment_A_sampling/variant_A3_combined')
VARIANTS = {
    'B1': Path('experiments/experiment_B_prompt/variant_B1_toolcalls40'),
    'B2': Path('experiments/experiment_B_prompt/variant_B2_fast_exit'),
    'B3': Path('experiments/experiment_B_prompt/variant_B3_combined')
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

print("=== STEP 3: EXPERIMENT B STATIC VALIDATION REPORT ===")
parent_files = {p.relative_to(PARENT_A3_DIR): get_hash(p) for p in PARENT_A3_DIR.rglob('*') if p.is_file()}
print(f"Parent A3 total files: {len(parent_files)}")

manifest = {
    'experiment': 'Experiment B — Tool Budget & Prompt Termination Isolation',
    'date': '2026-11-17',
    'parent_architecture': str(PARENT_A3_DIR),
    'variants': {}
}

for vname, vdir in VARIANTS.items():
    print(f"\n--- Validating Variant {vname} ({vdir.name}) ---")
    v_files = {p.relative_to(vdir): get_hash(p) for p in vdir.rglob('*') if p.is_file()}
    assert set(v_files.keys()) == set(parent_files.keys()), "File set mismatch with parent!"
    
    # Check diffs against parent A3
    diff_files = [f for f in v_files if v_files[f] != parent_files[f]]
    print(f"Files differing from parent A3: {[str(f) for f in diff_files]}")
    if vname == 'B1':
        assert set(diff_files) == {Path('eval_config.yaml'), Path('prompts/system.md')}
    elif vname == 'B2':
        assert set(diff_files) == {Path('prompts/system.md')}
    elif vname == 'B3':
        assert set(diff_files) == {Path('eval_config.yaml'), Path('prompts/system.md')}
    
    # Verify zero curly braces in prompts
    for p in vdir.glob('prompts/*.md'):
        txt = p.read_text(encoding='utf-8')
        assert '{' not in txt and '}' not in txt, f"Curly brace found in {p}!"
    print("  Zero unescaped curly braces in all prompts verified.")
    
    # Load and validate agent.yaml
    agent_cfg = load_yaml_with_includes(vdir, vdir / 'agent.yaml')
    assert agent_cfg['name'] == 'lead_planner_architect'
    assert agent_cfg['model'] == 'gemma-4-31b-it-qat-w4a16-ct'
    tools = agent_cfg['tools']
    assert len(tools) == 11  # 9 native tools + 2 agent_tools
    print(f"  Agent declared tools: {len(tools)} (including 3 graph tools + 2 sub-agents)")
    
    # Check sub-agents
    sub_agent_tools = [t['agent_tool']['config_path'] for t in tools if isinstance(t, dict) and 'agent_tool' in t]
    assert sub_agent_tools == ['sub_agents/code_explorer.yaml', 'sub_agents/precision_patcher.yaml']
    for sa in sub_agent_tools:
        sa_cfg = load_yaml_with_includes(vdir, vdir / sa)
        assert sa_cfg['model'] == 'gemma-4-31b-it-qat-w4a16-ct'
    print("  Sub-agents verified successfully.")
    
    # Check skills
    assert agent_cfg.get('skills') == ['skills/repo_navigation']
    assert (vdir / 'skills/repo_navigation/SKILL.md').is_file()
    print("  Skill repo_navigation verified.")
    
    # Check eval_config.yaml
    with open(vdir / 'eval_config.yaml', 'r', encoding='utf-8') as f:
        ev = yaml.safe_load(f)['evaluation']
    if vname in ('B1', 'B3'):
        assert ev['max_tool_calls'] == 40
    else:
        assert ev['max_tool_calls'] == 28
    print(f"  max_tool_calls: {ev['max_tool_calls']}")
    
    # Build test zip archive and test integrity
    zip_path = vdir.parent / f"{vname}.zip"
    with zipfile.ZipFile(zip_path, 'w', compression=zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(vdir.rglob('*')):
            if p.is_file():
                zf.write(p, p.relative_to(vdir).as_posix())
    assert zip_path.is_file()
    with zipfile.ZipFile(zip_path, 'r') as zf:
        assert zf.testzip() is None
        zsize = zip_path.stat().st_size
        zhash = get_hash(zip_path)
        print(f"  Zip archive {zip_path.name} built & CRC checked ({zsize} bytes, SHA-256: {zhash})")
        
    manifest['variants'][vname] = {
        'directory': str(vdir),
        'archive': str(zip_path),
        'archive_sha256': zhash,
        'archive_size': zsize,
        'diff_files': [str(f) for f in diff_files],
        'max_tool_calls': ev['max_tool_calls'],
        'termination': 'fast_Done' if vname in ('B2', 'B3') else 'standard_summary'
    }

with open('research/EXPERIMENT_B_MANIFEST.json', 'w', encoding='utf-8') as f:
    json.dump(manifest, f, indent=2)

print("\nALL THREE VARIANTS PASSED 100% OF EXPERIMENT B STATIC VALIDATION CHECKS!")
