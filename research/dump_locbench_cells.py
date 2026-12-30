import json

def dump_cells(cells_to_dump):
    with open('temp_nobanks/locbench-findfile-find-the-file-first.ipynb', 'r', encoding='utf-8') as f:
        nb = json.load(f)
    for c_idx in cells_to_dump:
        print(f"=== CELL {c_idx} ===")
        src = ''.join(nb['cells'][c_idx].get('source', []))
        print(src)

if __name__ == '__main__':
    dump_cells([5, 7, 9, 11])
