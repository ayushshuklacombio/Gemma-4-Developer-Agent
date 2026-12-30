"""
Offline test harness to evaluate task parsing and contract extraction across tasks.jsonl.
"""

import json
import re
from collections import Counter

def extract_issue_contracts(problem_statement: str):
    """Simulates the agent's Step 0 contract extraction."""
    # Look for exception classes
    exceptions = re.findall(r'\b([A-Z][a-zA-Z0-9]*(?:Error|Exception))\b', problem_statement)
    # Look for file paths
    file_paths = re.findall(r'([a-zA-Z0-9_\-\./]+\.py)\b', problem_statement)
    # Look for quoted literals
    quoted_strings = re.findall(r'[`\'"]([a-zA-Z0-9_\-\.]{3,})[`\'"]', problem_statement)
    # Look for functions or methods
    functions = re.findall(r'\bdef\s+([a-zA-Z0-9_]+)\b', problem_statement)
    
    return {
        'exceptions': sorted(set(exceptions)),
        'file_paths': sorted(set(file_paths)),
        'keywords': sorted(set(quoted_strings))[:10],
        'functions': sorted(set(functions)),
    }

def run_task_analysis():
    with open('tasks.jsonl', 'r', encoding='utf-8') as f:
        tasks = [json.loads(line) for line in f]
        
    print(f"Loaded {len(tasks)} tasks from tasks.jsonl.")
    
    total_exceptions_found = 0
    total_files_found = 0
    total_keywords_found = 0
    
    for i, t in enumerate(tasks):
        prob = t.get('problem_statement', '')
        contract = extract_issue_contracts(prob)
        if contract['exceptions']:
            total_exceptions_found += 1
        if contract['file_paths']:
            total_files_found += 1
        if contract['keywords']:
            total_keywords_found += 1
            
        if i < 3:
            print(f"\n--- Task {i+1}: {t['instance_id']} ({t['repo']}) ---")
            print("Extracted Contract:")
            print("  Exceptions:", contract['exceptions'])
            print("  File paths mentioned:", contract['file_paths'])
            print("  Key literals:", contract['keywords'][:5])
            
    print("\n--- Summary Across 129 Tasks ---")
    print(f"Tasks with explicit exception types in problem statement: {total_exceptions_found} / {len(tasks)} ({total_exceptions_found/len(tasks)*100:.1f}%)")
    print(f"Tasks with explicit .py paths in problem statement: {total_files_found} / {len(tasks)} ({total_files_found/len(tasks)*100:.1f}%)")
    print(f"Tasks with extractable quoted code identifiers: {total_keywords_found} / {len(tasks)} ({total_keywords_found/len(tasks)*100:.1f}%)")

if __name__ == '__main__':
    run_task_analysis()
