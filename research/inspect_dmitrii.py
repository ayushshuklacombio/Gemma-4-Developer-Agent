import json

with open('reference_kernels/dmitrii/gemma-4-public-agent-ideas-and-evidence.ipynb', 'r', encoding='utf-8') as f:
    nb = json.load(f)

for i in range(len(nb['cells'])):
    c = nb['cells'][i]
    src = ''.join(c.get('source', []))
    if any(k in src for k in ["0.22", "0.24", "0.29", "score", "pass", "ablation", "Hit@"]):
        print(f"=== Dmitrii Cell {i} ({c['cell_type']}) ===")
        print(src[:600])
        print("...")
