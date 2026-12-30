import json
import glob
from pathlib import Path

def scan_all_notebooks():
    nb_files = glob.glob("**/*.ipynb", recursive=True)
    print(f"Total notebooks found: {len(nb_files)}")
    for nb_path in sorted(nb_files):
        try:
            with open(nb_path, 'r', encoding='utf-8') as f:
                nb = json.load(f)
            cells_with_out = [c for c in nb.get('cells', []) if c.get('outputs')]
            total_cells = len(nb.get('cells', []))
            print(f"{nb_path}: {len(cells_with_out)}/{total_cells} cells have outputs")
            if cells_with_out:
                for idx, c in enumerate(cells_with_out[:3]):
                    for out in c.get('outputs', []):
                        if out.get('output_type') == 'stream':
                            txt = ''.join(out.get('text', []))[:120].strip().replace('\n', ' ')
                            print(f"    stream: {txt}")
                        elif 'text/plain' in out.get('data', {}):
                            txt = ''.join(out['data']['text/plain'])[:120].strip().replace('\n', ' ')
                            print(f"    text: {txt}")
        except Exception as e:
            print(f"{nb_path}: error {e}")

if __name__ == '__main__':
    scan_all_notebooks()
