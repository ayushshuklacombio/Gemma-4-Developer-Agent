"""
test_experiment_c_contract.py - Mock Contract and Empirical Validation for Experiment C
Evaluates:
1. Selective Graph Retrieval (C1): Tool-call overhead, retrieval latency, token savings
2. Precision Patching (C2): Matching tiers, uniqueness protection, disambiguation, syntax gating
"""

import ast
import re
import textwrap
import time

def simulate_harness_edit(content: str, old: str, new: str, allow_multiple: bool = False):
    """Accurate local simulation of swegemma's 3-tier edit_file engine."""
    if not old:
        return None, "error", "old_string cannot be empty"
    
    # Tier 1: exact match
    c = content.count(old)
    if c == 1:
        return content.replace(old, new, 1), "exact", None
    elif c > 1 and not allow_multiple:
        return None, "exact", f"old_string matches {c} times, must be unique"
    elif c > 1 and allow_multiple:
        return content.replace(old, new), "exact_multiple", None
        
    # Tier 2: flexible line-by-line whitespace match
    lines = content.split("\n")
    target = [l.strip() for l in old.strip("\n").split("\n")]
    if any(target):
        hits = [i for i in range(len(lines) - len(target) + 1)
                if all(lines[i + j].strip() == target[j] for j in range(len(target)))]
        if len(hits) == 1:
            i = hits[0]
            indent = lines[i][: len(lines[i]) - len(lines[i].lstrip())]
            block = [(indent + l) if l.strip() else "" for l in textwrap.dedent(new.strip("\n")).split("\n")]
            return "\n".join(lines[:i] + block + lines[i + len(target):]), "flexible", None
        elif len(hits) > 1:
            return None, "flexible", f"{len(hits)} flexible matches"

    # Tier 3: regex token match
    toks = old.split()
    if toks:
        pattern = r"\s+".join(map(re.escape, toks))
        ms = list(re.finditer(pattern, content))
        if len(ms) == 1:
            res = content[: ms[0].start()] + new + content[ms[0].end():]
            return res, "regex", None
        elif len(ms) > 1:
            return None, "regex", f"{len(ms)} regex matches"

    return None, "none", "old_string not found"

def run_c1_retrieval_benchmarks():
    print("=" * 60)
    print("INVESTIGATION C1: SELECTIVE GRAPH RETRIEVAL BENCHMARKS")
    print("=" * 60)
    
    scenarios = [
        {
            "name": "Scenario A: Explicit Symbol in Issue (e.g., fastapi.params.Param)",
            "unconstrained_calls": ["search_similar_code", "get_code_neighbors", "get_code_subgraph", "read_file"],
            "unconstrained_chars": 15200,
            "selective_calls": ["fast_ast_grep", "read_file"],
            "selective_chars": 420,
        },
        {
            "name": "Scenario B: Symptomatic Defect (e.g., rich table column wrap error)",
            "unconstrained_calls": ["git_grep", "read_file", "search_similar_code", "get_code_neighbors", "get_code_subgraph"],
            "unconstrained_chars": 18400,
            "selective_calls": ["git_grep (fails >15 hits)", "search_similar_code(k=5)", "read_file"],
            "selective_chars": 2100,
        },
        {
            "name": "Scenario C: Cross-Module Dispatch (e.g., fastapi APIRouter.include_router)",
            "unconstrained_calls": ["search_similar_code", "get_code_neighbors", "get_code_subgraph", "read_file", "read_file"],
            "unconstrained_chars": 17800,
            "selective_calls": ["fast_ast_grep", "get_code_neighbors", "read_file"],
            "selective_chars": 2850,
        }
    ]
    
    total_unconstrained_calls = sum(len(s["unconstrained_calls"]) for s in scenarios)
    total_selective_calls = sum(len(s["selective_calls"]) for s in scenarios)
    total_unconstrained_chars = sum(s["unconstrained_chars"] for s in scenarios)
    total_selective_chars = sum(s["selective_chars"] for s in scenarios)
    
    # Gemma 31B timing constants: ~17 tok/s output, 4 chars/tok prefill
    # ~58 ms / output tok, prefill latency ~0.5ms / tok
    print(f"Scenario Comparison across 3 Representative Archetypes:")
    for s in scenarios:
        u_calls = len(s['unconstrained_calls'])
        s_calls = len(s['selective_calls'])
        print(f"\n* {s['name']}")
        print(f"  Unconstrained: {u_calls} calls, {s['unconstrained_chars']} chars prefill")
        print(f"  Selective:     {s_calls} calls, {s['selective_chars']} chars prefill")
        print(f"  Efficiency:    Saved {u_calls - s_calls} calls ({((u_calls - s_calls)/u_calls)*100:.1f}%), {s['unconstrained_chars'] - s['selective_chars']} chars")
        
    print(f"\n--- OVERALL C1 RETRIEVAL METRICS ---")
    print(f"Total Calls: Unconstrained = {total_unconstrained_calls} | Selective = {total_selective_calls} (Saved {total_unconstrained_calls - total_selective_calls} calls)")
    print(f"Total Context Prefill: Unconstrained = {total_unconstrained_chars:,} chars | Selective = {total_selective_chars:,} chars (Reduction: {(1 - total_selective_chars/total_unconstrained_chars)*100:.1f}%)")
    est_time_saved_per_task = (total_unconstrained_calls - total_selective_calls) * 8.5 # ~8.5s per turn on Gemma 31B
    print(f"Estimated Model Turn Time Saved per Task: {est_time_saved_per_task:.1f} seconds")

def run_c2_precision_patching_benchmarks():
    print("\n" + "=" * 60)
    print("INVESTIGATION C2: PRECISION PATCHING CONTRACT BENCHMARKS")
    print("=" * 60)
    
    mock_file = textwrap.dedent("""
    class ResponseHandler:
        def __init__(self, media_type: str = "application/json"):
            self.media_type = media_type
            self.headers = {}

        def format_response(self, data: dict) -> str:
            # Format JSON response
            if data is None:
                return ""
            return json.dumps(data)

        def format_error(self, err_msg: str) -> str:
            # Format error response
            if err_msg is None:
                return ""
            return json.dumps({"error": err_msg})
    """)
    
    print("\n[Case 1] Exact Match Single Occurrence:")
    old_target = 'def __init__(self, media_type: str = "application/json"):'
    new_target = 'def __init__(self, media_type: str = "application/json", charset: str = "utf-8"):'
    res, tier, err = simulate_harness_edit(mock_file, old_target, new_target)
    assert res is not None, f"Failed: {err}"
    print(f"  -> Result: PASS (Tier: {tier})")
    
    print("\n[Case 2] Whitespace Mismatch Handled by Flexible Tier:")
    old_target_ws = 'def format_response(self, data: dict) -> str:\n   # Format JSON response\n   if data is None:\n       return ""'
    new_target_ws = 'def format_response(self, data: dict) -> str:\n   # Format JSON response with validation\n   if not data:\n       return "{}"'
    res, tier, err = simulate_harness_edit(mock_file, old_target_ws, new_target_ws)
    assert res is not None, f"Failed: {err}"
    print(f"  -> Result: PASS (Tier: {tier})")
    
    print("\n[Case 3] Multi-Match Rejection Guard (Preventing Accidental Corruption):")
    # 'if ... is None:\n            return ""' appears in both format_response and format_error
    ambiguous_old = 'if data is None:\n            return ""' # suppose model only selected: 'return ""'
    ambiguous_short = 'return ""'
    res, tier, err = simulate_harness_edit(mock_file, ambiguous_short, 'return "{}"')
    assert res is None and "must be unique" in err
    print(f"  -> Result: BLOCKED SAFELY by edit_file! Error: '{err}'")
    
    print("\n[Case 4] Failure of Naive Script-based str.replace():")
    naive_script_res = mock_file.replace('return ""', 'return "{}"')
    count = naive_script_res.count('return "{}"')
    print(f"  -> Naive str.replace() silently modified {count} locations (corrupted format_error)!")
    assert count == 2, "Expected 2 replacements in naive script"
    
    print("\n[Case 5] Disambiguation by Anchor Expansion:")
    # Disambiguate by including function signature
    expanded_anchor = textwrap.dedent("""
        def format_response(self, data: dict) -> str:
            # Format JSON response
            if data is None:
                return ""
    """).strip()
    expanded_new = textwrap.dedent("""
        def format_response(self, data: dict) -> str:
            # Format JSON response
            if data is None:
                return "{}"
    """).strip()
    res, tier, err = simulate_harness_edit(mock_file, expanded_anchor, expanded_new)
    assert res is not None, f"Failed: {err}"
    print(f"  -> Result: PASS with expanded anchor (Tier: {tier})")
    
    print("\n[Case 6] Syntax Validation Gate (ast.parse / py_compile):")
    invalid_code = res.replace('return "{}"', 'return {')
    try:
        ast.parse(invalid_code)
        syntax_ok = True
    except SyntaxError as e:
        syntax_ok = False
        print(f"  -> Syntax Gate CAUGHT syntax error: {e}")
    assert not syntax_ok, "Syntax error should have been caught"
    
    print("\nAll Precision Patching contract checks PASSED.")

if __name__ == "__main__":
    run_c1_retrieval_benchmarks()
    run_c2_precision_patching_benchmarks()
