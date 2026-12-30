import json
from pathlib import Path

def inspect_submission_nb():
    for p in ["gemma_4_developer_agent_submission.ipynb", "kaggle_kernel_v7/gemma_4_developer_agent_submission.ipynb"]:
        fp = Path(p)
        if fp.exists():
            with open(fp, 'r', encoding='utf-8') as f:
                nb = json.load(f)
            print(f"=== {p} ({len(nb.get('cells', []))} cells) ===")
            for idx, c in enumerate(nb.get('cells', [])):
                src = ''.join(c.get('source', []))
                print(f"Cell {idx} ({c.get('cell_type')}): {src[:300]}")

if __name__ == '__main__':
    inspect_submission_nb()
