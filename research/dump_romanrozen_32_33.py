import json

def dump_cell_32_33():
    with open('temp_romanrozen/gemma-eda-baseline-for-a-start-lb-top-1.ipynb', 'r', encoding='utf-8') as f:
        nb = json.load(f)
    print("=== CELL 32 ===")
    print(''.join(nb['cells'][32].get('source', [])))
    print("=== CELL 33 ===")
    print(''.join(nb['cells'][33].get('source', [])))

if __name__ == '__main__':
    dump_cell_32_33()
