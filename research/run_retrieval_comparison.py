import json
import re
from collections import Counter
from pathlib import Path

# Common stop words and generic terms from LocBench
STOP = {"error", "request", "response", "value", "return", "function", "class", "method",
        "python", "import", "should", "would", "could", "example", "issue", "using", "there",
        "which", "where", "when", "this", "that", "with", "from", "none", "true", "false",
        "self", "print", "type", "string", "data", "file", "code", "test", "tests", "default"}

GENERIC = {
    "about", "above", "after", "again", "against", "aren't", "because", "before", "being",
    "below", "between", "both", "cannot", "could", "couldn", "didn", "doesn", "doing", "during",
    "each", "few", "further", "hadn", "hasn", "haven", "having", "herself", "himself", "isn",
    "itself", "mightn", "mustn", "myself", "needn", "other", "ought", "ourselves", "shan",
    "should", "shouldn", "their", "theirs", "them", "themselves", "there", "these", "they",
    "those", "through", "under", "until", "wasn", "weren", "where", "which", "while", "whom",
    "would", "wouldn", "yourself", "yourselves", "please", "thanks", "really", "think"}

def extract_code_identifiers(text, k=6):
    cands = []
    cands += re.findall(r"`([^`\n]{3,40})`", text)
    cands += re.findall(r"\b[A-Z][a-z]+(?:[A-Z][a-z0-9]+)+\b", text)
    cands += re.findall(r"\b[a-z]+(?:_[a-z0-9]+)+\b", text)
    cands += re.findall(r"\b[a-z_]+\.[a-z_]+(?:\.[a-z_]+)*\b", text)
    seen, out = set(), []
    for c in cands:
        c = c.strip().strip("()")
        if "." in c and " " not in c:
            c = c.split("(")[0].split(".")[-1]
        if len(c) < 3 or c.lower() in STOP or c in seen:
            continue
        seen.add(c); out.append(c)
    return out[:k]

def pick_distinctive_terms(text, stop=GENERIC, max_terms=10):
    terms = extract_code_identifiers(text)
    for w in re.findall(r"\b[a-z]{5,}\b", text.lower()):
        if w not in stop and w not in terms and len(terms) < max_terms:
            terms.append(w)
    return terms

def run_analysis():
    with open('tasks.jsonl', 'r', encoding='utf-8') as f:
        tasks = [json.loads(line) for line in f]
    
    total = len(tasks)
    has_code_id = 0
    has_distinctive = 0
    mentions_gold_file_directly = 0
    symptom_only_tasks = []
    new_file_tasks = []
    
    # We collect all gold files per repo to build repository vocabulary universe
    repo_gold_files = {}
    for t in tasks:
        repo = t['repo']
        if repo not in repo_gold_files:
            repo_gold_files[repo] = set()
        files = re.findall(r"^\+\+\+ b/(\S+)", t["patch"], re.M)
        for f in files:
            repo_gold_files[repo].add(f)
            
    print(f"Total tasks: {total}")
    print("Gold files known per repo from public set:", {r: len(fs) for r, fs in repo_gold_files.items()})
    
    # Check each task
    for t in tasks:
        inst = t['instance_id']
        repo = t['repo']
        prob = t['problem_statement']
        gold_files = re.findall(r"^\+\+\+ b/(\S+)", t["patch"], re.M)
        is_new = "--- /dev/null" in t["patch"]
        if is_new:
            new_file_tasks.append(inst)
            
        code_ids = extract_code_identifiers(prob)
        dist_terms = pick_distinctive_terms(prob)
        
        if code_ids:
            has_code_id += 1
        else:
            symptom_only_tasks.append((inst, repo, prob[:100]))
            
        if dist_terms:
            has_distinctive += 1
            
        # Check direct mention of gold file or stem
        stems = [Path(p).stem.lower() for p in gold_files if Path(p).stem.lower() not in STOP and len(Path(p).stem) >= 4]
        if any(p.lower() in prob.lower() for p in gold_files) or any(s in prob.lower() for s in stems):
            mentions_gold_file_directly += 1

    print(f"\n--- Coverage Analysis ({total} tasks) ---")
    print(f"Tasks with extractable code identifiers: {has_code_id}/{total} ({has_code_id/total:.1%})")
    print(f"Tasks without code identifiers (Symptom-only): {len(symptom_only_tasks)}/{total} ({len(symptom_only_tasks)/total:.1%})")
    print(f"Tasks with distinctive domain terms: {has_distinctive}/{total} ({has_distinctive/total:.1%})")
    print(f"Tasks directly mentioning gold file path/stem: {mentions_gold_file_directly}/{total} ({mentions_gold_file_directly/total:.1%})")
    print(f"Tasks creating brand-new files: {len(new_file_tasks)}/{total} ({len(new_file_tasks)/total:.1%})")
    
    print("\nSample Symptom-Only Tasks:")
    for inst, repo, p_snippet in symptom_only_tasks[:5]:
        print(f"  [{inst}] ({repo}): {p_snippet.strip()}...")

if __name__ == '__main__':
    run_analysis()
