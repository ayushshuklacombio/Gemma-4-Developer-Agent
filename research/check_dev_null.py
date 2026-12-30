import json

def check_all_patches():
    with open('tasks.jsonl', 'r', encoding='utf-8') as f:
        tasks = [json.loads(line) for line in f]
    
    in_patch = []
    in_test_patch = []
    for t in tasks:
        p = t.get("patch", "")
        tp = t.get("test_patch", "")
        if "/dev/null" in p or "new file" in p:
            in_patch.append((t["instance_id"], [l for l in p.splitlines() if "+++" in l or "---" in l or "new file" in l]))
        if "/dev/null" in tp or "new file" in tp:
            in_test_patch.append((t["instance_id"], [l for l in tp.splitlines() if "+++" in l or "---" in l or "new file" in l][:3]))
            
    print(f"Tasks with new files in gold model patch: {len(in_patch)}")
    print(f"Tasks with new files in test patch: {len(in_test_patch)}")
    if in_patch:
        print("Sample in gold patch:", in_patch[:3])
    if in_test_patch:
        print("Sample in test patch:", in_test_patch[:3])

if __name__ == '__main__':
    check_all_patches()
