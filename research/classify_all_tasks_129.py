import json
import re
from pathlib import Path

def classify_all_tasks():
    with open('tasks.jsonl', 'r', encoding='utf-8') as f:
        tasks = [json.loads(l) for l in f]
        
    print(f"Total tasks: {len(tasks)}")
    
    # 11 known new-file tasks
    new_file_tasks = {
        "fastapi_15661", "fastapi_15030", "fastapi_15280", "fastapi_14978", 
        "fastapi_14099", "fastapi_14262", "fastapi_14186", "rich_3930", 
        "fastapi_15800", "fastapi_14953", "fastapi_13786"
    }
    
    manifest_records = []
    category_counts = {"NEW_FILE": 0, "EXPLICIT_LOCATED": 0, "SYMPTOM_BEHAVIORAL": 0}
    repo_category_counts = {}
    
    for t in tasks:
        inst = t['instance_id']
        repo = t['repo']
        prob = t['problem_statement']
        hints = t.get('hints_text', '')
        patch = t.get('patch', '')
        
        if repo not in repo_category_counts:
            repo_category_counts[repo] = {"NEW_FILE": 0, "EXPLICIT_LOCATED": 0, "SYMPTOM_BEHAVIORAL": 0}
            
        # Check signals in problem statement + hints
        full_text = prob + "\n" + hints
        file_hit = bool(re.search(r"[\w/\\-]+\.py\b", prob))
        tb_hit = "traceback" in prob.lower() or 'file "' in prob.lower() or "line " in prob.lower()
        sym_hit = bool(re.search(r"\b(def|class)\s+[A-Za-z_]\w*", prob)) or bool(re.search(r"\b[A-Za-z_]\w*\(\)", prob))
        
        # Determine mutually exclusive category
        if inst in new_file_tasks or "--- /dev/null" in patch or "new file mode" in patch:
            cat = "NEW_FILE"
            rationale = "Gold patch creates brand new files"
        elif file_hit or tb_hit or sym_hit:
            cat = "EXPLICIT_LOCATED"
            reasons = []
            if file_hit: reasons.append("mentions .py file")
            if tb_hit: reasons.append("contains traceback/line reference")
            if sym_hit: reasons.append("contains def/class or func() signature")
            rationale = "Explicit structural locator present: " + ", ".join(reasons)
        else:
            cat = "SYMPTOM_BEHAVIORAL"
            rationale = "Pure symptom/behavioral description: no file, no traceback, no def/class syntax"
            
        category_counts[cat] += 1
        repo_category_counts[repo][cat] += 1
        
        manifest_records.append({
            "instance_id": inst,
            "repo": repo,
            "primary_category": cat,
            "rationale": rationale,
            "signals": {
                "mentions_py_file": file_hit,
                "has_traceback": tb_hit,
                "has_def_or_class_or_call": sym_hit,
                "creates_new_file": cat == "NEW_FILE"
            }
        })
        
    print("\n--- Mutually Exclusive Population Breakdown (N=129) ---")
    for cat, count in category_counts.items():
        print(f"  {cat:<20}: {count:>3} tasks ({count/len(tasks):>6.2%})")
    assert sum(category_counts.values()) == len(tasks), "Categories do not partition dataset!"
    
    print("\n--- Breakdown by Repository ---")
    for r, counts in repo_category_counts.items():
        total_r = sum(counts.values())
        print(f"* {r} (Total {total_r}):")
        for cat, count in counts.items():
            print(f"    {cat:<18}: {count:>2} ({count/total_r:>5.1%})")
            
    # Save the manifest
    out_manifest = Path("results/task_classification_manifest_129.json")
    with open(out_manifest, 'w', encoding='utf-8') as f:
        json.dump(manifest_records, f, indent=2)
    print(f"\nSaved task classification manifest to {out_manifest}")
    
    return manifest_records, category_counts

if __name__ == '__main__':
    classify_all_tasks()
