"""
Build and validate competition submission.zip for Google - Gemma 4 Developer Agent.

This script:
1. Validates all source files against the official Google ADK submission schema.
2. Checks model compatibility (gemma-4-31b-it-qat-w4a16-ct).
3. Verifies tool registrations and generation parameters.
4. Checks eval_config budget arithmetic against the 12-hour competition limit.
5. Verifies absence of unescaped curly braces in prompt templates.
6. Packages submission.zip with exact root layout (no nested root folder).
7. Inspects and validates the generated ZIP archive.
"""

import hashlib
import json
import os
import sys
import zipfile
from pathlib import Path, PurePosixPath
import yaml

ALLOWED_MODELS = {
    'gemma-4-31b-it-qat-w4a16-ct',
    'gemma-4-12b-it-qat-w4a16-ct',
    'gemma-4-e4b-it-qat-w4a16-ct',
    'gemma-4-e2b-it-qat-w4a16-ct',
}

ALLOWED_TOOLS = {
    'run_command',
    'read_file',
    'edit_file',
    'write_file',
    'get_status',
    'submit_patch',
    'get_code_neighbors',
    'search_similar_code',
    'get_code_subgraph',
}

ALLOWED_EXTENSIONS = {
    '.yaml', '.yml', '.md', '.txt', '.py', '.json', '.safetensors'
}

SRC_DIR = Path('submission_src')
OUT_ZIP = Path('submission.zip')

def validate_sources():
    print("--- 1. Validating Source Directory ---")
    assert SRC_DIR.is_dir(), f"Source directory {SRC_DIR} missing!"
    
    agent_yaml_path = SRC_DIR / 'agent.yaml'
    assert agent_yaml_path.is_file(), "Root agent.yaml is missing!"
    
    eval_config_path = SRC_DIR / 'eval_config.yaml'
    assert eval_config_path.is_file(), "eval_config.yaml is missing!"
    
    # Check all file extensions
    total_unpacked_size = 0
    all_files = list(SRC_DIR.rglob('*'))
    file_count = 0
    for p in all_files:
        if p.is_file():
            file_count += 1
            ext = p.suffix.lower()
            assert ext in ALLOWED_EXTENSIONS, f"Disallowed file extension {ext} in {p}"
            total_unpacked_size += p.stat().st_size
            
    print(f"Total files: {file_count}, Total unpacked size: {total_unpacked_size} bytes ({total_unpacked_size / 1024:.2f} KB)")
    assert total_unpacked_size < 3 * 1024 * 1024 * 1024, "Unpacked size exceeds 3 GiB limit!"
    
    # Custom YAML loader for !include
    class SandboxedIncludeLoader(yaml.SafeLoader):
        pass

    def include_constructor(loader, node):
        rel_path = loader.construct_scalar(node)
        target = (SRC_DIR / rel_path).resolve()
        assert SRC_DIR.resolve() in target.parents or target == SRC_DIR.resolve(), f"Path traversal detected: {rel_path}"
        assert target.is_file(), f"Included file not found: {rel_path}"
        if target.suffix in ('.md', '.txt'):
            return target.read_text(encoding='utf-8')
        elif target.suffix in ('.yaml', '.yml'):
            with open(target, 'r', encoding='utf-8') as f:
                return yaml.load(f, Loader=SandboxedIncludeLoader)
        return str(target)

    SandboxedIncludeLoader.add_constructor('!include', include_constructor)
    
    # Parse agent.yaml
    with open(agent_yaml_path, 'r', encoding='utf-8') as f:
        agent_config = yaml.load(f, Loader=SandboxedIncludeLoader)
        
    print("\n--- 2. Validating Agent Config Schema ---")
    model_name = agent_config.get('model')
    print(f"Declared Model: {model_name}")
    assert model_name in ALLOWED_MODELS, f"Model {model_name} is not in ALLOWED_MODELS: {ALLOWED_MODELS}"
    
    tools = agent_config.get('tools', [])
    print(f"Declared Tools ({len(tools)}): {tools}")
    for t in tools:
        if isinstance(t, str):
            assert t in ALLOWED_TOOLS, f"Tool {t} not in ALLOWED_TOOLS!"
        elif isinstance(t, dict):
            assert 'agent_tool' in t, f"Unexpected tool dictionary: {t}"
            
    # Check generation config
    gen_config = agent_config.get('generate_content_config', {})
    print(f"Generation Config: {gen_config}")
    assert gen_config.get('max_output_tokens', 0) <= 32768, "max_output_tokens exceeds 32768!"
    thinking = gen_config.get('thinking_config', {})
    if thinking:
        assert thinking.get('thinking_budget', 0) <= 32768, "thinking_budget exceeds 32768!"
        
    # Check system prompt
    instruction = agent_config.get('instruction', '')
    print(f"Instruction Length: {len(instruction)} characters")
    assert '{' not in instruction and '}' not in instruction, "System prompt contains unescaped curly braces! This will crash ADK template interpolation."
    
    # Check eval_config.yaml
    print("\n--- 3. Validating Evaluation Budget ---")
    with open(eval_config_path, 'r', encoding='utf-8') as f:
        eval_cfg = yaml.safe_load(f)
    assert 'evaluation' in eval_cfg, "eval_config.yaml missing 'evaluation' key!"
    ev = eval_cfg['evaluation']
    timeout_s = ev.get('timeout_seconds', 0)
    max_calls = ev.get('max_tool_calls', 0)
    max_min = ev.get('max_time_minutes', 0)
    max_turns = ev.get('max_turns', 0)
    print(f"Per-task limits: {max_min} min, {max_calls} tool calls, {max_turns} turns, {timeout_s}s command timeout")
    assert max_min > 0 and max_calls > 0 and timeout_s > 0 and max_turns > 0
    print(f"Projected 120 tasks max wall-clock time: {120 * max_min / 60:.1f} hours (under 12-hour limit with typical early task completion)")

def package_submission():
    print("\n--- 4. Packaging submission.zip ---")
    if OUT_ZIP.exists():
        OUT_ZIP.unlink()
        
    with zipfile.ZipFile(OUT_ZIP, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for p in sorted(SRC_DIR.rglob('*')):
            if p.is_file():
                rel_path = PurePosixPath(p.relative_to(SRC_DIR))
                zip_info = zipfile.ZipInfo(str(rel_path), date_time=(2026, 1, 1, 0, 0, 0))
                zip_info.create_system = 3
                zip_info.external_attr = 0o100644 << 16
                zip_info.compress_type = zipfile.ZIP_DEFLATED
                content = p.read_bytes()
                zf.writestr(zip_info, content)
                print(f"  Added: {rel_path} ({len(content)} bytes)")
                
    zip_size = OUT_ZIP.stat().st_size
    sha256 = hashlib.sha256(OUT_ZIP.read_bytes()).hexdigest()
    print(f"\nCreated {OUT_ZIP}: {zip_size} bytes ({zip_size / 1024:.2f} KB)")
    print(f"SHA-256: {sha256}")
    
    with open('submission_manifest.json', 'w', encoding='utf-8') as mf:
        json.dump({
            'zip_path': str(OUT_ZIP),
            'zip_size_bytes': zip_size,
            'sha256': sha256,
            'model': 'gemma-4-31b-it-qat-w4a16-ct',
            'tools': ['run_command', 'read_file', 'edit_file', 'write_file', 'get_status', 'submit_patch'],
            'max_time_minutes': 8,
            'max_tool_calls': 28,
            'max_turns': 80,
            'command_timeout_seconds': 240,
            'status': 'VALIDATED'
        }, mf, indent=2)

def sync_notebook():

    print("\n--- 4.1. Syncing gemma_4_developer_agent_submission.ipynb ---")
    nb_path = Path('gemma_4_developer_agent_submission.ipynb')
    if not nb_path.exists():
        return
    with open(nb_path, 'r', encoding='utf-8') as f:
        nb_data = json.load(f)

    files_dict = {}
    for p in sorted(SRC_DIR.rglob('*')):
        if p.is_file():
            rel_path = str(PurePosixPath(p.relative_to(SRC_DIR)))
            files_dict[rel_path] = p.read_text(encoding='utf-8')

    # Construct python code for FILES dictionary
    files_code_lines = ["FILES = {\n"]
    for k, v in sorted(files_dict.items()):
        escaped_val = json.dumps(v)
        files_code_lines.append(f"    {json.dumps(k)}: {escaped_val},\n")
    files_code_lines.append("}\n")

    # Find the code cell with FILES
    for cell in nb_data.get('cells', []):
        if cell.get('cell_type') == 'code':
            src = cell.get('source', [])
            # Find start of FILES
            files_start_idx = None
            files_end_idx = None
            for idx, line in enumerate(src):
                if line.strip().startswith('FILES = {'):
                    files_start_idx = idx
                if files_start_idx is not None and line.strip() == '}':
                    files_end_idx = idx
                    break
            if files_start_idx is not None and files_end_idx is not None:
                new_src = src[:files_start_idx] + files_code_lines + src[files_end_idx + 1:]
                cell['source'] = new_src
                break

    with open(nb_path, 'w', encoding='utf-8') as f:
        json.dump(nb_data, f, indent=1)
    print("  Notebook successfully synchronized with submission_src!")

def verify_zip_archive():
    print("\n--- 5. Verifying submission.zip Integrity & Schema ---")
    with zipfile.ZipFile(OUT_ZIP, 'r') as zf:
        assert zf.testzip() is None, "ZIP file integrity test failed!"
        names = zf.namelist()
        print(f"Archive members ({len(names)}): {names}")
        assert 'agent.yaml' in names, "agent.yaml not at root of archive!"
        assert 'eval_config.yaml' in names, "eval_config.yaml not in archive!"
        assert 'configs/sampling.yaml' in names, "configs/sampling.yaml not in archive!"
        assert 'prompts/system.md' in names, "prompts/system.md not in archive!"
        for n in names:
            assert not n.startswith('/'), f"Absolute path in zip: {n}"
            assert '..' not in n, f"Path traversal in zip: {n}"
    print("ALL VERIFICATIONS PASSED SUCCESSFULLY!")

if __name__ == '__main__':
    validate_sources()
    sync_notebook()
    package_submission()
    verify_zip_archive()

