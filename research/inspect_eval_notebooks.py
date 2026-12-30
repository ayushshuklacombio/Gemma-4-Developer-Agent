import json

def inspect_eval_notebooks():
    for nb_path in [
        'temp_zbigniewkirchner/gemma-4-agent-do-gold-patches-pass-locally.ipynb',
        'temp_hitarth/gemma-4-agent-what-took-lb-0-12-0-24.ipynb',
        'reference_kernels/dmitrii/gemma-4-public-agent-ideas-and-evidence.ipynb'
    ]:
        with open(nb_path, 'r', encoding='utf-8') as f:
            nb = json.load(f)
        print(f"=== {nb_path} ===")
        for i, c in enumerate(nb.get('cells', [])):
            src = ''.join(c.get('source', []))
            lines = [l for l in src.splitlines() if l.strip()]
            header = lines[0] if lines else 'empty'
            print(f"  Cell {i:2d} ({c.get('cell_type')}): {header[:80]}")

if __name__ == '__main__':
    inspect_eval_notebooks()
