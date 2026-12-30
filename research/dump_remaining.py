import json

def dump_remaining():
    with open('temp_nobanks/locbench-findfile-find-the-file-first.ipynb', 'r', encoding='utf-8') as f:
        nb = json.load(f)
    for c_idx in [0, 2, 4, 6, 8, 10, 12, 13, 14, 15, 16, 17]:
        print(f"=== CELL {c_idx} ({nb['cells'][c_idx]['cell_type']}) ===")
        src = ''.join(nb['cells'][c_idx].get('source', []))
        print(src)

if __name__ == '__main__':
    dump_remaining()
