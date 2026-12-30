import json
import hashlib
from pathlib import Path

def compute_sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def main():
    print("=== AUDIT 1: CHECK ARCHIVES AND SUBSET SHA256 ===")
    files_to_check = [
        "backup_022_baseline/submission_022.zip",
        "experiments/experiment_E_combined/E1.zip",
        "experiments/experiment_D_specialization/D4.zip",
        "research/experiment_F_task_subset_25.jsonl"
    ]
    for p in files_to_check:
        if Path(p).exists():
            print(f"{p}: {compute_sha256(p)}")
        else:
            print(f"{p}: NOT FOUND")

    print("\n=== AUDIT 2: 25-TASK SUBSET SELECTION DETAILS ===")
    with open('research/experiment_F_task_subset_25.jsonl', 'r', encoding='utf-8') as f:
        subset = [json.loads(line) for line in f]

    with open('results/task_classification_manifest_129.json', 'r', encoding='utf-8') as f:
        manifest_129 = json.load(f)

    class_map = {item['instance_id']: item for item in manifest_129}

    print(f"Total subset tasks: {len(subset)}")
    cat_counts = {}
    repo_counts = {}
    for i, t in enumerate(subset):
        iid = t['instance_id']
        repo = t['repo']
        info = class_map.get(iid, {})
        cat = info.get('primary_category', 'UNKNOWN')
        cat_counts[cat] = cat_counts.get(cat, 0) + 1
        repo_counts[repo] = repo_counts.get(repo, 0) + 1
        sigs = info.get('signals', {})
        print(f"[{i+1:02d}] {iid:15s} | Repo: {repo:20s} | Cat: {cat:20s} | NewFile: {sigs.get('creates_new_file')} | py: {sigs.get('mentions_py_file')} | tb: {sigs.get('has_traceback')} | def/cls: {sigs.get('has_def_or_class_or_call')}")

    print("\nCategory Distribution in 25-task subset:")
    for k, v in cat_counts.items():
        print(f"  {k}: {v} ({v/len(subset)*100:.1f}%)")

    print("\nRepo Distribution in 25-task subset:")
    for k, v in repo_counts.items():
        print(f"  {k}: {v} ({v/len(subset)*100:.1f}%)")

    print("\nPopulation Category Distribution (129 tasks):")
    pop_cat = {}
    for item in manifest_129:
        c = item['primary_category']
        pop_cat[c] = pop_cat.get(c, 0) + 1
    for k, v in pop_cat.items():
        print(f"  {k}: {v} ({v/129*100:.2f}%)")

if __name__ == '__main__':
    main()
