import json
from pathlib import Path

def inspect_sample_classification():
    with open('results/task_classification_manifest_129.json', 'r', encoding='utf-8') as f:
        class_manifest = {m['instance_id']: m for m in json.load(f)}
        
    with open('research/experiment_F_task_subset_25.jsonl', 'r', encoding='utf-8') as f:
        sample_tasks = [json.loads(l) for l in f]
        
    print(f"Sample size: {len(sample_tasks)}")
    sample_cat_counts = {"NEW_FILE": 0, "EXPLICIT_LOCATED": 0, "SYMPTOM_BEHAVIORAL": 0}
    sample_repo_counts = {}
    
    print("\n--- 25-Task Sample Breakdown ---")
    for t in sample_tasks:
        inst = t['instance_id']
        repo = t['repo']
        cat = class_manifest[inst]['primary_category']
        sample_cat_counts[cat] += 1
        sample_repo_counts[repo] = sample_repo_counts.get(repo, 0) + 1
        print(f"[{inst:<14}] ({repo:<16}) -> {cat:<18} | {t['problem_statement'][:50].strip()}...")
        
    print("\nSample Category Counts:")
    for cat, count in sample_cat_counts.items():
        print(f"  {cat:<18}: {count:>2} tasks ({count/len(sample_tasks):>5.1%})")
        
    print("\nSample Repo Counts:")
    for repo, count in sample_repo_counts.items():
        print(f"  {repo:<18}: {count:>2} tasks ({count/len(sample_tasks):>5.1%})")

if __name__ == '__main__':
    inspect_sample_classification()
