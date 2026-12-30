import json
import re

tasks = []
with open("tasks.jsonl", "r", encoding="utf-8") as f:
    for line in f:
        tasks.append(json.loads(line))

print(f"Analyzing all {len(tasks)} tasks in tasks.jsonl...")

has_file_mention = 0
has_traceback = 0
has_code_block = 0
has_func_or_class = 0
symptom_only = 0

repo_counts = {}
repo_signals = {}

for t in tasks:
    text = t.get("problem_statement", t.get("issue_description", ""))
    repo = t.get("repo", t.get("repository", "unknown"))
    repo_counts[repo] = repo_counts.get(repo, 0) + 1
    if repo not in repo_signals:
        repo_signals[repo] = {"file": 0, "traceback": 0, "symbol": 0, "symptom": 0}
    
    file_hit = bool(re.search(r"[\w/\\-]+\.py\b", text))
    if file_hit:
        has_file_mention += 1
        repo_signals[repo]["file"] += 1
        
    tb_hit = "traceback" in text.lower() or 'file "' in text.lower() or "line " in text.lower()
    if tb_hit:
        has_traceback += 1
        repo_signals[repo]["traceback"] += 1
        
    cb_hit = "```" in text or ">>>" in text
    if cb_hit:
        has_code_block += 1
        
    sym_hit = bool(re.search(r"\b(def|class)\s+[A-Za-z_]\w*", text)) or bool(re.search(r"\b[A-Za-z_]\w*\(\)", text))
    if sym_hit:
        has_func_or_class += 1
        repo_signals[repo]["symbol"] += 1
        
    if not file_hit and not sym_hit and not tb_hit:
        symptom_only += 1
        repo_signals[repo]["symptom"] += 1

print(f"\nOverall Results across {len(tasks)} tasks:")
print(f"  Explicit .py file mentioned: {has_file_mention} ({has_file_mention/len(tasks)*100:.1f}%)")
print(f"  Traceback / Stack trace included: {has_traceback} ({has_traceback/len(tasks)*100:.1f}%)")
print(f"  Code block (repro snippet): {has_code_block} ({has_code_block/len(tasks)*100:.1f}%)")
print(f"  Explicit function/class syntax: {has_func_or_class} ({has_func_or_class/len(tasks)*100:.1f}%)")
print(f"  Pure Symptom-only (No file, no symbol, no traceback): {symptom_only} ({symptom_only/len(tasks)*100:.1f}%)")

print("\nPer-Repository Breakdown:")
for r, total in repo_counts.items():
    sig = repo_signals[r]
    print(f"* {r} (Total: {total} tasks):")
    print(f"    File mention: {sig['file']}/{total} ({sig['file']/total*100:.1f}%)")
    print(f"    Traceback:    {sig['traceback']}/{total} ({sig['traceback']/total*100:.1f}%)")
    print(f"    Symbol:       {sig['symbol']}/{total} ({sig['symbol']/total*100:.1f}%)")
    print(f"    Symptom-only: {sig['symptom']}/{total} ({sig['symptom']/total*100:.1f}%)")
