import os
import json
from pathlib import Path

def check_env():
    print("Files in workspace root:", [p.name for p in Path(".").iterdir() if p.is_dir()])
    with open('tasks.jsonl', 'r', encoding='utf-8') as f:
        tasks = [json.loads(line) for line in f]
    print(f"Total tasks: {len(tasks)}")
    first_task = tasks[0]
    print("Task keys:", list(first_task.keys()))
    print("Sample task repo:", first_task.get("repo"), "instance_id:", first_task.get("instance_id"))
    
    # Check if there are repositories or extracted files anywhere
    for p in Path(".").glob("*"):
        if p.is_dir() and not p.name.startswith((".", "experiments", "research", "temp_")):
            print("Dir:", p.name)

if __name__ == '__main__':
    check_env()
