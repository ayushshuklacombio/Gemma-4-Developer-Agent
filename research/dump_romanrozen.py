import json

def dump_romanrozen():
    with open('temp_romanrozen/gemma-eda-baseline-for-a-start-lb-top-1.ipynb', 'r', encoding='utf-8') as f:
        nb = json.load(f)
    for c_idx in range(21, 33):
        cell = nb['cells'][c_idx]
        print(f"=== CELL {c_idx} ({cell['cell_type']}) ===")
        src = ''.join(cell.get('source', []))
        print(src[:600])

if __name__ == '__main__':
    dump_romanrozen()
