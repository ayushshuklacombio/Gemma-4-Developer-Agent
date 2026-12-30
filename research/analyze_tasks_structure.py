import json
import re
from collections import Counter

def analyze_tasks():
    with open('tasks.jsonl', 'r', encoding='utf-8') as f:
        tasks = [json.loads(line) for line in f]
    print(f"Total tasks: {len(tasks)}")
    repos = Counter(t['repo'] for t in tasks)
    print("Repos:", repos)
    
    all_files = set()
    repo_files = {r: set() for r in repos}
    for t in tasks:
        files = re.findall(r"^\+\+\+ b/(\S+)", t["patch"], re.M)
        for f in files:
            all_files.add(f)
            repo_files[t['repo']].add(f)
            
    print(f"Total unique target files modified across all 129 tasks: {len(all_files)}")
    for r, fs in repo_files.items():
        print(f"  {r}: {len(fs)} unique files (e.g., {sorted(list(fs))[:5]})")

if __name__ == '__main__':
    analyze_tasks()
