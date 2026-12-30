import json
import math
import os
import re
from collections import Counter
from pathlib import Path

# Load stop words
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

def pick_distinctive(text, stop=GENERIC, max_terms=10):
    terms = extract_code_identifiers(text)
    for w in re.findall(r"\b[a-z]{5,}\b", text.lower()):
        if w not in stop and w not in terms and len(terms) < max_terms:
            terms.append(w)
    return terms

def run_hybrid_eval():
    with open('tasks.jsonl', 'r', encoding='utf-8') as f:
        tasks = [json.loads(l) for l in f]
    N = len(tasks)
    
    # Reconstruct candidate pools
    repo_files = {}
    for t in tasks:
        r = t["repo"]
        if r not in repo_files:
            repo_files[r] = set()
        for f in re.findall(r"^\+\+\+ b/(\S+)", t["patch"], re.M):
            repo_files[r].add(f)
            
    hybrid_ranks = []
    for t in tasks:
        repo = t["repo"]
        files = sorted(list(repo_files[repo]))
        gold = re.findall(r"^\+\+\+ b/(\S+)", t["patch"], re.M)
        prob = t["problem_statement"]
        
        # Hybrid Strategy (E1):
        # 1. Extract distinctive terms (identifiers + high-information keywords)
        dist_terms = pick_distinctive(prob, stop=GENERIC, max_terms=10)
        
        # 2. Check for explicit file / stem match boost (Tier 1)
        stems = {f: Path(f).stem.lower() for f in files}
        
        # 3. Score files combining:
        #    a) Raw text semantic overlap (dense coverage)
        #    b) Distinctive term IDF weight (precision)
        #    c) File/stem exact mention boost (direct localization)
        df_dist = {term: sum(1 for f in files if term.lower() in f.lower()) for term in dist_terms}
        idf_dist = {term: math.log((len(files) + 1) / (df_dist[term] + 0.5)) for term in dist_terms}
        
        raw_words = Counter([w.lower() for w in re.findall(r"\b[a-zA-Z]{3,}\b", prob)])
        
        scores = []
        for f in files:
            f_lower = f.lower()
            f_base = os.path.basename(f).lower()
            f_stem = stems[f]
            
            # Semantic token match
            f_tokens = re.split(r"[/_.]", f_lower)
            semantic_score = sum(raw_words.get(tok, 0) for tok in f_tokens)
            
            # Distinctive IDF score
            idf_score = sum(idf_dist[t] for t in dist_terms if t.lower() in f_lower) + \
                        sum(2.0 * idf_dist[t] for t in dist_terms if t.lower() in f_base)
                        
            # Direct stem/path boost
            direct_boost = 0.0
            if f_lower in prob.lower():
                direct_boost += 15.0
            elif f_stem not in STOP and len(f_stem) >= 4 and re.search(r"\b" + re.escape(f_stem) + r"\b", prob.lower()):
                direct_boost += 10.0
                
            total_score = direct_boost + idf_score + 0.5 * semantic_score
            if total_score > 0:
                scores.append((round(total_score, 2), f))
                
        ranked = [f for v, f in sorted(scores, key=lambda x: (-x[0], x[1]))]
        rk = min((ranked.index(g) + 1 for g in gold if g in ranked), default=None)
        hybrid_ranks.append(rk)
        
    hit1 = sum(1 for r in hybrid_ranks if r and r <= 1) / N
    hit3 = sum(1 for r in hybrid_ranks if r and r <= 3) / N
    hit5 = sum(1 for r in hybrid_ranks if r and r <= 5) / N
    miss = sum(1 for r in hybrid_ranks if not r) / N
    
    print("=" * 70)
    print("Hybrid Candidate E1 Retrieval Results on all 129 tasks:")
    print(f"  Hit@1: {hit1:.1%}")
    print(f"  Hit@3: {hit3:.1%}")
    print(f"  Hit@5: {hit5:.1%}")
    print(f"  Miss:  {miss:.1%}")
    print("=" * 70)

if __name__ == '__main__':
    run_hybrid_eval()
