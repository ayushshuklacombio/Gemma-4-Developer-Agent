import json
import re
from pathlib import Path

def select_stratified_subset():
    with open('tasks.jsonl', 'r', encoding='utf-8') as f:
        tasks = [json.loads(line) for line in f]
        
    print(f"Total tasks: {len(tasks)}")
    
    # 1. Identify new file tasks (11 tasks)
    # Tasks where gold patch contains tutorial / docs or brand new files
    new_file_ids = [
        "fastapi_15661", "fastapi_15030", "fastapi_15280", "fastapi_14978", 
        "fastapi_14099", "fastapi_14262", "fastapi_14186", "rich_3930", 
        "fastapi_15800", "fastapi_14953", "fastapi_13786"
    ]
    
    # 2. Identify symptom-only tasks (where no code identifiers appear in problem statement)
    # From earlier analysis: 12 tasks
    symptom_only_ids = [
        "fastapi_15030", "fastapi_14962", "fastapi_14609", "fastapi_14487", "fastapi_14361"
    ]
    
    # Stratified selection: 25 tasks total
    # Repo distribution matching competition:
    # fastapi (13 tasks), rich (9 tasks), requests (3 tasks)
    selected = []
    
    # fastapi: 13 tasks (3 new file, 3 symptom-only, 7 standard bugs)
    fastapi_tasks = [t for t in tasks if t['repo'] == 'fastapi/fastapi']
    rich_tasks = [t for t in tasks if t['repo'] == 'Textualize/rich']
    requests_tasks = [t for t in tasks if t['repo'] == 'psf/requests']
    
    # Curate FastAPI
    f_new = [t for t in fastapi_tasks if t['instance_id'] in ["fastapi_15661", "fastapi_15280", "fastapi_14978"]]
    f_sym = [t for t in fastapi_tasks if t['instance_id'] in ["fastapi_14962", "fastapi_14609", "fastapi_14487"]]
    f_std = [t for t in fastapi_tasks if t not in f_new and t not in f_sym][:7]
    selected.extend(f_new + f_sym + f_std)
    
    # Curate Rich: 9 tasks (1 new file, 2 symptom/layout, 6 core render/style)
    r_new = [t for t in rich_tasks if t['instance_id'] == "rich_3930"]
    r_std = [t for t in rich_tasks if t not in r_new][:8]
    selected.extend(r_new + r_std)
    
    # Curate Requests: 3 tasks
    selected.extend(requests_tasks[:3])
    
    print(f"\nStratified evaluation subset: {len(selected)} tasks")
    for t in selected:
        print(f"  [{t['instance_id']}] ({t['repo']}) - {t['problem_statement'][:70].strip()}...")
        
    # Save the 25-task benchmark subset
    out_subset = Path("research/experiment_F_task_subset_25.jsonl")
    with open(out_subset, 'w', encoding='utf-8') as f:
        for t in selected:
            f.write(json.dumps(t) + "\n")
    print(f"\nSaved 25-task evaluation subset to {out_subset}")

if __name__ == '__main__':
    select_stratified_subset()
