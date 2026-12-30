import json
from pathlib import Path

def inspect_nb_outputs(nb_path):
    with open(nb_path, 'r', encoding='utf-8') as f:
        nb = json.load(f)
    print(f"=== {nb_path} ===")
    for i, cell in enumerate(nb.get('cells', [])):
        outputs = cell.get('outputs', [])
        if outputs:
            print(f"Cell {i} has {len(outputs)} output(s):")
            for out in outputs:
                if out.get('output_type') == 'stream':
                    text = ''.join(out.get('text', []))
                    print(text[:300] + ('...' if len(text) > 300 else ''))
                elif 'data' in out and 'text/plain' in out['data']:
                    text = ''.join(out['data']['text/plain'])
                    print(text[:300] + ('...' if len(text) > 300 else ''))

if __name__ == '__main__':
    inspect_nb_outputs('temp_nobanks/locbench-findfile-find-the-file-first.ipynb')
