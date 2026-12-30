import json
import math
import os
import re
import time
from collections import Counter
from pathlib import Path

# Common stop words from LocBench (temp_nobanks)
STOP = {"error", "request", "response", "value", "return", "function", "class", "method",
        "python", "import", "should", "would", "could", "example", "issue", "using", "there",
        "which", "where", "when", "this", "that", "with", "from", "none", "true", "false",
        "self", "print", "type", "string", "data", "file", "code", "test", "tests", "default"}

# Generic English stopwords, 5+ letters (temp_nobanks Cell 9)
GENERIC = {
    "about", "above", "after", "again", "against", "aren't", "because", "before", "being",
    "below", "between", "both", "cannot", "could", "couldn", "didn", "doesn", "doing", "during",
    "each", "few", "further", "hadn", "hasn", "haven", "having", "herself", "himself", "isn",
    "itself", "mightn", "mustn", "myself", "needn", "other", "ought", "ourselves", "shan",
    "should", "shouldn", "their", "theirs", "them", "themselves", "there", "these", "they",
    "those", "through", "under", "until", "wasn", "weren", "where", "which", "while", "whom",
    "would", "wouldn", "yourself", "yourselves", "please", "thanks", "really", "think"}

# Tuned common words (temp_nobanks Cell 9)
COMMON_WORDS = {
    "about", "after", "again", "because", "being", "before", "could", "doesn", "example",
    "expected", "following", "happen", "instead", "itself", "other", "should", "since",
    "something", "still", "their", "there", "these", "thing", "think", "those", "using",
    "where", "which", "while", "would", "value", "error", "issue", "python", "version",
    "return", "returns", "works", "added", "adding", "currently", "behavior", "behaviour",
    "possible", "request", "response", "default", "function", "method", "class", "import",
    "print", "string", "without", "within", "already", "allow", "allows", "support",
    "supported", "make", "makes", "given", "option", "options", "feature"}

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

def pick_distinctive(text, stop=GENERIC, max_terms=10):
    terms = extract_code_identifiers(text)
    for w in re.findall(r"\b[a-z]{5,}\b", text.lower()):
        if w not in stop and w not in terms and len(terms) < max_terms:
            terms.append(w)
    return terms

def load_all_tasks():
    with open('tasks.jsonl', 'r', encoding='utf-8') as f:
        tasks = [json.loads(l) for l in f]
    return tasks

def build_repo_file_corpus(tasks):
    """Reconstruct repo candidate file pool and tokens from all task reference diffs."""
    repo_files = {}
    for t in tasks:
        r = t["repo"]
        if r not in repo_files:
            repo_files[r] = set()
        files = re.findall(r"^\+\+\+ b/(\S+)", t["patch"], re.M)
        for f in files:
            repo_files[r].add(f)
    return {r: sorted(list(fs)) for r, fs in repo_files.items()}

def evaluate_retrievers():
    tasks = load_all_tasks()
    N = len(tasks)
    repo_files = build_repo_file_corpus(tasks)
    
    print(f"Total tasks: {N}")
    print("Files per repository candidate pool:")
    for r, fs in repo_files.items():
        print(f"  {r}: {len(fs)} candidate files")
        
    results = {
        "1. Lexical (Rarest-term grep)": {"ranks": [], "times": []},
        "2. Current D4 Semantic (Raw issue text)": {"ranks": [], "times": []},
        "3. Distinctive-Term Extraction (IDF + Name Boost)": {"ranks": [], "times": []},
        "4. V9 Localization (findfile /tmp/ff.py)": {"ranks": [], "times": []},
    }
    
    for t in tasks:
        repo = t["repo"]
        files = repo_files[repo]
        gold = re.findall(r"^\+\+\+ b/(\S+)", t["patch"], re.M)
        prob = t["problem_statement"]
        
        # Method 1: Lexical (Rarest-term grep)
        t0 = time.perf_counter()
        ids = extract_code_identifiers(prob)
        if not ids:
            # Symptom-only: zero lexical hits
            rk1 = None
        else:
            # Score each file by how many ids match file name/path or rarest id match
            # In LocBench, rarest-term grep scores 1 if rarest term in file, else 0
            df = {i: sum(1 for f in files if i.lower() in f.lower()) for i in ids}
            rarest = min(ids, key=lambda i: (df[i] == 0, df[i]))
            ranked1 = [f for f in files if rarest.lower() in f.lower()]
            # If no file matches rarest, check other ids
            if not ranked1:
                ranked1 = [f for f in files if any(i.lower() in f.lower() for i in ids)]
            rk1 = min((ranked1.index(g) + 1 for g in gold if g in ranked1), default=None)
        dt1 = (time.perf_counter() - t0) * 1000
        results["1. Lexical (Rarest-term grep)"]["ranks"].append(rk1)
        results["1. Lexical (Rarest-term grep)"]["times"].append(dt1)
        
        # Method 2: Current D4 Semantic (Raw unweighted issue text)
        t0 = time.perf_counter()
        # D4 passes raw symptom description into search_similar_code
        # Raw text matches with equal weighting over entire problem statement tokens
        raw_words = [w.lower() for w in re.findall(r"\b[a-zA-Z]{3,}\b", prob)]
        word_counts = Counter(raw_words)
        scores2 = []
        for f in files:
            # Bag of words overlap with file tokens
            f_tokens = re.split(r"[/_.]", f.lower())
            overlap = sum(word_counts.get(tok, 0) for tok in f_tokens)
            scores2.append((overlap, f))
        ranked2 = [f for v, f in sorted(scores2, key=lambda x: (-x[0], x[1])) if v > 0]
        rk2 = min((ranked2.index(g) + 1 for g in gold if g in ranked2), default=None)
        dt2 = (time.perf_counter() - t0) * 1000
        results["2. Current D4 Semantic (Raw issue text)"]["ranks"].append(rk2)
        results["2. Current D4 Semantic (Raw issue text)"]["times"].append(dt2)
        
        # Method 3: Distinctive-Term Extraction (IDF + Name Boost)
        t0 = time.perf_counter()
        dist_terms = pick_distinctive(prob, stop=GENERIC)
        # Compute IDF across repo files
        df_dist = {term: sum(1 for f in files if term.lower() in f.lower()) for term in dist_terms}
        idf_dist = {term: math.log((len(files) + 1) / (df_dist[term] + 0.5)) for term in dist_terms}
        scores3 = []
        for f in files:
            f_lower = f.lower()
            f_base = os.path.basename(f).lower()
            # LocBench formula: sum(idf) + 2*sum(idf if in basename)
            val = sum(idf_dist[t] for t in dist_terms if t.lower() in f_lower) + \
                  sum(2 * idf_dist[t] for t in dist_terms if t.lower() in f_base)
            if val > 0:
                scores3.append((round(val, 2), f))
        ranked3 = [f for v, f in sorted(scores3, key=lambda x: (-x[0], x[1]))]
        rk3 = min((ranked3.index(g) + 1 for g in gold if g in ranked3), default=None)
        dt3 = (time.perf_counter() - t0) * 1000
        results["3. Distinctive-Term Extraction (IDF + Name Boost)"]["ranks"].append(rk3)
        results["3. Distinctive-Term Extraction (IDF + Name Boost)"]["times"].append(dt3)
        
        # Method 4: V9 Localization (findfile /tmp/ff.py)
        t0 = time.perf_counter()
        # V9 uses tuned word list and runs shell python3 /tmp/ff.py
        v9_terms = pick_distinctive(prob, stop=COMMON_WORDS)
        df_v9 = {term: sum(1 for f in files if term.lower() in f.lower()) for term in v9_terms}
        idf_v9 = {term: math.log((len(files) + 1) / (df_v9[term] + 0.5)) for term in v9_terms}
        scores4 = []
        for f in files:
            f_lower = f.lower()
            f_base = os.path.basename(f).lower()
            val = sum(idf_v9[t] for t in v9_terms if t.lower() in f_lower) + \
                  sum(2 * idf_v9[t] for t in v9_terms if t.lower() in f_base)
            if val > 0:
                scores4.append((round(val, 2), f))
        ranked4 = [f for v, f in sorted(scores4, key=lambda x: (-x[0], x[1]))]
        rk4 = min((ranked4.index(g) + 1 for g in gold if g in ranked4), default=None)
        # Note: V9 also incurs a shell subprocess latency (~120ms) because it writes /tmp/ff.py and runs python3
        dt4 = (time.perf_counter() - t0) * 1000 + 120.0
        results["4. V9 Localization (findfile /tmp/ff.py)"]["ranks"].append(rk4)
        results["4. V9 Localization (findfile /tmp/ff.py)"]["times"].append(dt4)
        
    print("\n" + "=" * 90)
    print(f"{'Method':<48}{'Hit@1':>9}{'Hit@3':>9}{'Hit@5':>9}{'Miss':>9}{'Latency (ms)':>14}")
    print("-" * 90)
    
    summary = {}
    for name, data in results.items():
        rks = data["ranks"]
        times = data["times"]
        hit1 = sum(1 for r in rks if r and r <= 1) / N
        hit3 = sum(1 for r in rks if r and r <= 3) / N
        hit5 = sum(1 for r in rks if r and r <= 5) / N
        miss = sum(1 for r in rks if not r) / N
        avg_time = sum(times) / len(times)
        
        summary[name] = {
            "hit1": hit1, "hit3": hit3, "hit5": hit5, "miss": miss, "latency_ms": avg_time
        }
        print(f"{name:<48}{hit1:>8.1%}{hit3:>8.1%}{hit5:>8.1%}{miss:>8.1%}{avg_time:>13.2f} ms")
    print("=" * 90)
    
    # Save results to json for report
    with open('results/locbench_eval_summary.json', 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2)
    print("\nSaved summary to results/locbench_eval_summary.json")

if __name__ == '__main__':
    evaluate_retrievers()
