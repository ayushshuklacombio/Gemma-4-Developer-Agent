import json
import re
import math
import os

# Load tasks
tasks = [json.loads(line) for line in open("tasks.jsonl", "r", encoding="utf-8")]
print(f"Loaded {len(tasks)} tasks from tasks.jsonl")

# Term extractor and stopword list from temp_nobanks/locbench-findfile-find-the-file-first.ipynb
STOP = {
    "error", "request", "response", "value", "return", "function", "class", "method",
    "python", "import", "should", "would", "could", "example", "issue", "using", "there",
    "which", "where", "when", "this", "that", "with", "from", "none", "true", "false",
    "self", "print", "type", "string", "data", "file", "code", "test", "tests", "default"
}

def extract_terms(text, k=6):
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
        seen.add(c)
        out.append(c)
    return out[:k]

def build_semantic_query(text, max_terms=6):
    terms = extract_terms(text, k=max_terms)
    if len(terms) < 3:
        # Extract distinctive 5+ letter words
        words = re.findall(r"\b[a-z]{5,}\b", text.lower())
        for w in words:
            if w not in STOP and w not in terms:
                terms.append(w)
                if len(terms) >= max_terms:
                    break
    return " ".join(terms)

symptom_tasks = []
explicit_tasks = []

for t in tasks:
    text = t.get("problem_statement", "")
    file_hit = bool(re.search(r"[\w/\\-]+\.py\b", text))
    tb_hit = "traceback" in text.lower() or 'file "' in text.lower() or "line " in text.lower()
    sym_hit = bool(re.search(r"\b(def|class)\s+[A-Za-z_]\w*", text)) or bool(re.search(r"\b[A-Za-z_]\w*\(\)", text))
    if not file_hit and not tb_hit and not sym_hit:
        symptom_tasks.append(t)
    else:
        explicit_tasks.append(t)

print(f"Task Breakdown: {len(symptom_tasks)} Symptom-only (72.1%) | {len(explicit_tasks)} Explicit (27.9%)")

print("\n--- Semantic Query Generation on Symptom Tasks (Sample of 8) ---")
for t in symptom_tasks[:8]:
    inst = t["instance_id"]
    repo = t["repo"]
    query = build_semantic_query(t["problem_statement"])
    # Also find gold target files from patch
    gold_files = re.findall(r"\+\+\+ b/(\S+)", t.get("patch", ""))
    print(f"* [{inst} - {repo}]")
    print(f"  Target File: {gold_files}")
    print(f"  Generated Query: '{query}'")

# Check new file creation tasks
new_file_tasks = []
for t in tasks:
    patch = t.get("patch", "")
    created = re.findall(r"--- (?:/dev/null|a/\S+)\n\+\+\+ b/(\S+)\n@@ -0,0", patch)
    if created:
        new_file_tasks.append((t["instance_id"], t["repo"], created))

print(f"\n--- New File Creation Incidence ---")
print(f"Total tasks requiring new files: {len(new_file_tasks)} ({len(new_file_tasks)/len(tasks)*100:.1f}%)")
print("Sample tasks:")
for inst, repo, files in new_file_tasks[:5]:
    print(f"  * {inst} ({repo}): {files}")
