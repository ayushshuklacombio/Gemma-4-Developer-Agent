import json
import re

def check_new_files():
    with open('tasks.jsonl', 'r', encoding='utf-8') as f:
        tasks = [json.loads(line) for line in f]
    
    new_files_by_task = {}
    for t in tasks:
        # Check for new file diff indicators
        # either "--- /dev/null" or "new file mode"
        patch = t["patch"]
        if "--- /dev/null" in patch or "new file mode" in patch:
            new_files = re.findall(r"(?:--- /dev/null\n\+\+\+ b/(\S+)|new file mode \d+\n--- /dev/null\n\+\+\+ b/(\S+))", patch)
            new_files_by_task[t["instance_id"]] = new_files
    print(f"Tasks with new files: {len(new_files_by_task)}")
    for inst, files in list(new_files_by_task.items())[:5]:
        print(f"  {inst}: {files}")

if __name__ == '__main__':
    check_new_files()
