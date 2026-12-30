import json

with open('temp_zbigniewkirchner/gemma-4-agent-do-gold-patches-pass-locally.ipynb', 'r', encoding='utf-8') as f:
    nb = json.load(f)

for c_idx in [2, 4, 6]:
    c = nb['cells'][c_idx]
    print(f"=== Zbigniew Kirchner Cell {c_idx} ({c['cell_type']}) ===")
    src = ''.join(c.get('source', []))
    print(src[:600])
