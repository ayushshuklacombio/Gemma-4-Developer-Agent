import json
import sys

def main():
    nb_path = 'temp_nobanks/locbench-findfile-find-the-file-first.ipynb'
    with open(nb_path, 'r', encoding='utf-8') as f:
        nb = json.load(f)
    print(f"Total cells: {len(nb.get('cells', []))}")
    for i, cell in enumerate(nb.get('cells', [])):
        src = ''.join(cell.get('source', []))
        lines = [l for l in src.split('\n') if l.strip()]
        header = lines[0] if lines else 'empty'
        print(f"Cell {i:2d} ({cell.get('cell_type')}): {header[:70]} ({len(lines)} lines)")

if __name__ == '__main__':
    main()
