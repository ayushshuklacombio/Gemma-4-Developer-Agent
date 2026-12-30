import json
import re

with open('temp_nobanks/locbench-findfile-find-the-file-first.ipynb', 'r', encoding='utf-8') as f:
    nb = json.load(f)

for i, c in enumerate(nb['cells']):
    src = ''.join(c.get('source', []))
    # look for numbers with percent or table rows
    if "%" in src or "top1" in src or "Hit@" in src:
        print(f"Cell {i} ({c['cell_type']}):")
        for line in src.splitlines():
            if any(k in line for k in ["%", "top", "rank", "Hit", "miss"]):
                print("   ", line)
