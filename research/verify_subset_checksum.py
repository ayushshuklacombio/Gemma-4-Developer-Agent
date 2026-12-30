import hashlib
import json
from pathlib import Path

def verify_task_subset():
    p = Path("research/experiment_F_task_subset_25.jsonl")
    assert p.exists(), "Task subset file missing!"
    
    raw_bytes = p.read_bytes()
    sha256 = hashlib.sha256(raw_bytes).hexdigest()
    lines = [json.loads(l) for l in p.read_text(encoding='utf-8').splitlines() if l.strip()]
    
    print(f"Task subset file: {p}")
    print(f"File size:        {len(raw_bytes)} bytes")
    print(f"SHA-256 Checksum: {sha256}")
    print(f"Total tasks:      {len(lines)}")
    
    repos = {}
    for t in lines:
        r = t['repo']
        repos[r] = repos.get(r, 0) + 1
    print("Repo distribution:", repos)

if __name__ == '__main__':
    verify_task_subset()
