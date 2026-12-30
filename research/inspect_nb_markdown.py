import json
from pathlib import Path

def inspect_notebook_markdown(nb_path):
    with open(nb_path, 'r', encoding='utf-8') as f:
        nb = json.load(f)
    print(f"=== {nb_path} ===")
    for i, cell in enumerate(nb.get('cells', [])):
        if cell.get('cell_type') == 'markdown':
            src = ''.join(cell.get('source', []))
            lines = [l.strip() for l in src.split('\n') if l.strip()]
            for l in lines:
                if l.startswith('#'):
                    print(f"  [{i}] {l}")

if __name__ == '__main__':
    for nb in ['temp_hitarth/gemma-4-agent-what-took-lb-0-12-0-24.ipynb',
               'temp_xingling/a-300-second-budget-is-5-000-output-tokens.ipynb',
               'reference_kernels/dmitrii/gemma-4-public-agent-ideas-and-evidence.ipynb',
               'temp_victor/same-bytes-two-scores.ipynb',
               'temp_romanrozen/gemma-eda-baseline-for-a-start-lb-top-1.ipynb']:
        inspect_notebook_markdown(nb)
