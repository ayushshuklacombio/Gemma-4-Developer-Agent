import json

with open('reference_kernels/dmitrii/gemma-4-public-agent-ideas-and-evidence.ipynb', 'r', encoding='utf-8') as f:
    nb = json.load(f)

for c_idx in [12, 13, 14, 15]:
    c = nb['cells'][c_idx]
    print(f"=== Dmitrii Cell {c_idx} ({c['cell_type']}) ===")
    src = ''.join(c.get('source', []))
    print(src[:600])
