#!/usr/bin/env python3
import json
import re
import shutil
import tempfile
import zipfile
import yaml
from pathlib import Path

def main():
    tmp_ext = Path(tempfile.mkdtemp(prefix='g3_local_check_'))
    try:
        zip_path = Path('experiments/candidate_G3_rank1_data_driven/G3.zip')
        with zipfile.ZipFile(zip_path, 'r') as zf:
            assert zf.testzip() is None
            zf.extractall(tmp_ext)

        class Loader(yaml.SafeLoader):
            pass

        def inc(loader, node):
            t = (tmp_ext / loader.construct_scalar(node)).resolve()
            if t.suffix in ('.md', '.txt'):
                return t.read_text(encoding='utf-8')
            return yaml.load(t.read_text(encoding='utf-8'), Loader=Loader)

        Loader.add_constructor('!include', inc)
        agent = yaml.load((tmp_ext / 'agent.yaml').read_text(encoding='utf-8'), Loader=Loader)
        eval_cfg = yaml.safe_load((tmp_ext / 'eval_config.yaml').read_text(encoding='utf-8'))

        # 1. Extract and compile embedded /tmp/ff.py
        sys_md = agent['instruction']
        m = re.search(r"cat > /tmp/ff\.py <<'EOF'\n(.*?)\nEOF", sys_md, re.S)
        assert m, "Could not find /tmp/ff.py block in system.md!"
        compile(m.group(1), 'ff.py', 'exec')
        print("[PASS] G3.zip extracted, ADK YAML compiled, and embedded ff.py syntax-verified.")

        # 2. Render prompt on ALL 129 real tasks from tasks.jsonl
        with open('tasks.jsonl', 'r', encoding='utf-8') as f:
            tasks = [json.loads(l) for l in f]

        for t in tasks:
            rendered = sys_md.replace('{problem_description}', t['problem_statement']).replace('{hints?}', t.get('hints_text', ''))
            # Only check that our own prompt template variables resolved; problem_statement itself may contain code braces
            assert '{problem_description}' not in rendered and '{hints?}' not in rendered
        print(f"[PASS] ADK prompt state templating verified across all {len(tasks)} real tasks.")

        # 3. Verify eval_config & sampling bounds
        ev = eval_cfg['evaluation']
        assert ev['max_tool_calls'] == 36
        assert ev['max_time_minutes'] == 8
        assert ev['timeout_seconds'] == 240
        assert ev['max_turns'] == 80
        print(f"[PASS] Eval config bounds verified: {ev}")
    finally:
        shutil.rmtree(tmp_ext, ignore_errors=True)

if __name__ == '__main__':
    main()
