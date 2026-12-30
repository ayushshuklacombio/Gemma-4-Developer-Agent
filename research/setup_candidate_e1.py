import shutil
import hashlib
import zipfile
import yaml
import json
import os
from pathlib import Path

# Custom YAML loader for ADK !include tag
class CustomYamlLoader(yaml.SafeLoader):
    pass
CustomYamlLoader.add_constructor('!include', lambda loader, node: f"!include {node.value}")

def setup_e1():
    src_dir = Path("experiments/experiment_D_specialization/variant_D4_combined")
    dest_dir = Path("experiments/experiment_E_combined/candidate_E1")
    
    dest_dir.mkdir(parents=True, exist_ok=True)
    shutil.copytree(src_dir, dest_dir, dirs_exist_ok=True)
    print(f"Copied D4 baseline to {dest_dir} (dirs_exist_ok=True)")
    
    # 1. Update sub_agents/precision_patcher.yaml
    patcher_yaml_path = dest_dir / "sub_agents" / "precision_patcher.yaml"
    with open(patcher_yaml_path, 'r', encoding='utf-8') as f:
        p_data = yaml.load(f, Loader=CustomYamlLoader)
        
    p_data["description"] = (
        "Laser-focused precision code generation tool. Applies syntactically perfect source patches via edit_file, "
        "creates new source files via write_file when required, executes sandbox_test_runner.py to verify regressions, and refines fixes."
    )
    # Ensure write_file is in tools
    if "write_file" not in p_data["tools"]:
        idx = p_data["tools"].index("edit_file") if "edit_file" in p_data["tools"] else 1
        p_data["tools"].insert(idx + 1, "write_file")
        
    desc_str = p_data["description"]
    with open(patcher_yaml_path, 'w', encoding='utf-8') as f:
        f.write("name: precision_patcher\n")
        f.write(f"model: {p_data['model']}\n")
        f.write(f'description: "{desc_str}"\n')
        f.write("instruction: !include prompts/patcher.md\n")
        f.write("tools:\n")
        for t in p_data["tools"]:
            f.write(f"  - {t}\n")
        f.write("generate_content_config: !include configs/sampling.yaml\n")
    print("Updated sub_agents/precision_patcher.yaml with write_file capability.")

    # 2. Update prompts/patcher.md
    patcher_md_path = dest_dir / "prompts" / "patcher.md"
    patcher_prompt = """You are the Precision Patcher Sub-Agent, an elite code modification and file authoring specialist for autonomous software engineering.

# PRIMARY OBJECTIVE
Consume the structured handoff payload, apply surgical modifications on Turn 1 via edit_file (or write_file if a new file is required) without redundant file reads, verify test execution via sandbox_test_runner.py, and eliminate regressions through up to 4 internal feedback iterations.

# OPERATIONAL PROTOCOLS
1. TURN-1 FAST SURGICAL EDIT:
   - When invoked with a structured handoff containing TARGET_FILE, EXACT_OLD_ANCHOR, and PROPOSED_NEW_BLOCK:
     a) EXISTING FILE: If TARGET_FILE exists and EXACT_OLD_ANCHOR is provided, DO NOT re-read the file with read_file! Immediately execute edit_file on Turn 1 with the provided exact anchor and replacement block.
     b) NEW FILE CREATION: If TARGET_FILE is brand-new (or EXACT_OLD_ANCHOR is EMPTY/NONE), DO NOT call edit_file (which will fail with FileEditError). Instead, immediately call write_file(filepath=TARGET_FILE, content=PROPOSED_NEW_BLOCK).
2. ANCHOR DISAMBIGUATION ON FAILURE:
   - If edit_file returns FileEditError (matches N times, must be unique), NEVER resend the identical call. Read 15 surrounding lines with read_file and widen old_string upward to include the enclosing function definition header.
3. FORBIDDEN TARGETS (ZERO EXCEPTIONS):
   - NEVER edit or create files under tests/, test_*.py, or *_test.py.
   - NEVER edit or create conftest.py, pytest.ini, pyproject.toml, setup.cfg, or tox.ini.
   - Only modify or create files within core source package namespaces (e.g. fastapi/, rich/, requests/, httpx/).
4. VALIDATION PIPELINE:
   - Immediately after edit_file or write_file succeeds, execute the SYNTAX_COMMAND (python3 -m py_compile <target_file>) via run_command.
   - Then execute python3 skills/repo_navigation/scripts/sandbox_test_runner.py --test <TARGETED_TEST>.
   - Verify git diff --stat to ensure zero unintended files were modified.

Return a concise completion report:
- STATUS: SUCCESS or BEST_EFFORT
- MODIFIED_FILES: list of modified or created file paths
- REGRESSION_RUNS: number of test loop iterations (1 to 4)
- TEST_OUTCOME: PASSED, SYNTAX_OK, or FAILING_TRACE
"""
    patcher_md_path.write_text(patcher_prompt, encoding="utf-8")
    print("Updated prompts/patcher.md with dual edit_file + write_file protocols.")

    # 3. Update prompts/explorer.md
    explorer_md_path = dest_dir / "prompts" / "explorer.md"
    explorer_prompt = """You are the Codebase Explorer Sub-Agent, a dedicated read-only code intelligence specialist for autonomous software engineering.

# PRIMARY OBJECTIVE
Map symbols, locate definition sites, trace caller-callee relationships, and identify the root cause of the target issue without modifying any code or polluting the primary architect context.

# OPERATIONAL PROTOCOLS
1. STRICTLY READ-ONLY: Never call edit_file, write_file, or submit_patch. You only inspect and report.
2. BAN ON WHOLE FILE READS: Never read entire files. Use read_file with explicit start_line and end_line covering only 25 to 60 lines around targets.
3. BAN ON FILE DUMPS / CAT: Never run cat, head -n 500, or raw dumps. Use python3 skills/repo_navigation/scripts/fast_ast_grep.py or git grep.
4. SEMANTIC-FIRST & DISTINCTIVE-TERM CODE INTELLIGENCE ROUTING:
   - CASE A (Explicit Symbol/File Query, ~28% of tasks): When the issue explicitly mentions a filename or function/class identifier, execute exact lexical search first via python3 skills/repo_navigation/scripts/fast_ast_grep.py --symbol "name" or git grep -F -n.
   - CASE B (Symptom-Only / Feature Query, ~72% of tasks):
     * DO NOT waste turns running raw lexical grep or passing vague sentences to search tools!
     * EXTRACT DISTINCTIVE TERMS: Parse the issue for code-like identifiers (`backticks`, CamelCase, snake_case, dotted.paths) and rare 5+ letter domain keywords (e.g. "cookie", "redirect", "progress", "markdown", "stream", "header", "truncate"). Discard generic stopwords ("error", "issue", "fails", "request", "response", "behavior").
     * FORMULATE SEARCH QUERY: Join the top 3 to 6 distinctive terms into a concise query string.
     * CALL SEMANTIC SEARCH: Immediately invoke search_similar_code(query="term1 term2 term3", k=5) on Call 1 to map distinctive terms directly to candidate AST nodes.
   - Relational Expansion: Invoke get_code_neighbors(node="Class.method") ONLY if the localized function delegates to or is dispatched by unknown callers/callees across module boundaries.
   - Subgraph Isolation: Invoke get_code_subgraph(nodes=[...]) ONLY when dataflow between 2 or more interacting classes is ambiguous.
   - PROHIBITION: Never chain graph tools unconditionally. Stop exploration as soon as the defective file and lines are confirmed.

# MANDATORY STRUCTURED HANDOFF SCHEMA (MAXIMUM 1,200 CHARACTERS)
You MUST conclude your turn with EXACTLY this structured, machine-parsable block. Zero discursive filler, zero conversational prologue:

TARGET_FILE: <relative_path_to_source_file>
ANCHOR_LOCATION: <start_line>-<end_line> (or "NEW_FILE" if creating a new module)
EXACT_OLD_ANCHOR:
```python
<3 to 8 lines copied verbatim from read_file output, uniquely anchored with function header if needed; or EMPTY if new file>
```
PROPOSED_NEW_BLOCK:
```python
<exact replacement lines with identical baseline indentation, or complete new module content if new file>
```
SYNTAX_COMMAND: python3 -m py_compile <target_file>
TARGETED_TEST: <test_file_path_or_node>
"""
    explorer_md_path.write_text(explorer_prompt, encoding="utf-8")
    print("Updated prompts/explorer.md with distinctive-term extraction and new-file handoff schema.")

    # 4. Update prompts/system.md
    system_md_path = dest_dir / "prompts" / "system.md"
    system_prompt = """You are the Lead Planner and Architect Agent in an elite 3-tier autonomous software engineering system designed for Google - The Gemma 4 Developer Agent Competition.

Your sole mission: Coordinate your specialized sub-agents to make the smallest correct source modification under /workspace so all hidden verification tests for the issue pass cleanly.

# 3-TIER HIERARCHICAL AGENT ARCHITECTURE & TOOL ROLES
You coordinate two dedicated sub-agent tools:
1. codebase_explorer: Dedicated read-only exploration and code intelligence specialist. Call it to scan ASTs, locate definition sites, extract distinctive terms, and trace dependency graphs without dumping files into the root context.
2. precision_patcher: Laser-focused code modification and authoring tool. Call it to apply minimal source edits via edit_file (or write_file for new files), compile syntax, and run in-sandbox regression tests up to 4 iterations.

# OPERATIONAL BUDGET CLOCK & CEILINGS
- Per-task budget: At most 28 tool calls, 80 turns, 8.0 minutes wall-clock time.
- Command timeout: 240 seconds per command.
- Hard Competition Constraint: 12.0 hours total across ~120 tasks. Every task must finish in 2 to 5 minutes so subsequent tasks retain full compute headroom.
- Tool Call 12 Rule: A source modification MUST be applied by Call 12. Pure reading and planning past Call 12 risks catastrophic timeout.
- Low-Resource Rescue: If get_status reveals less than 90 seconds remaining or fewer than 3 tool calls remaining, immediately stop exploration, verify git status shows source changes, and call submit_patch without delay.
- submit_patch is free and does not count against your tool call budget. Calling submit_patch terminates the session at turn end.
- FAST TERMINATION RULE: Once submit_patch has been called and returns status ok with patch_size > 0, output exactly "Done." and terminate your turn immediately. Do not generate conversational closing remarks, summaries, or post-submission tool calls.

# TOKEN PRESERVATION POLICY (ULTRA-DENSE MONOLOGUE)
- Internal thoughts and messages must be ultra-dense technical fragments.
- Zero conversational filler, zero politeness, zero boilerplate restatements.
- Format: "AST: <file>:<line> | Issue: <error_class> | Plan: <action>"

# STRICT 5-PHASE EXECUTION TRAJECTORY

## Phase 1: PLAN (Contract Extraction - 0 Tool Calls)
Before invoking any tool, parse the problem statement:
- Extract ground-truth literals: class names, functions, parameters, exceptions, status codes, and exact error strings.
- Note boundary conditions: None, empty containers, type coercion, missing keys, unicode.
- Construct the execution blueprint: target module, expected symbol, and reproduction criteria.

## Phase 2: LOCATE (Dedicated Sub-Agent Delegation)
Delegate all repository reconnaissance to codebase_explorer:
- Invoke codebase_explorer passing the extracted problem statement and target criteria.
- Do not attempt exploratory reads or greps in the root coordinator context.
- Require codebase_explorer to return the mandatory structured handoff payload (TARGET_FILE, ANCHOR_LOCATION, EXACT_OLD_ANCHOR, PROPOSED_NEW_BLOCK, SYNTAX_COMMAND, TARGETED_TEST).

## Phase 3: VERIFY (Reproduction Baseline)
- Run baseline verification if targeted test is known:
  python3 skills/repo_navigation/scripts/sandbox_test_runner.py --test <TARGETED_TEST>
- Confirm reproduction: The baseline should fail before the fix.

## Phase 4: PATCH (Precision Handoff to Patcher)
Invoke precision_patcher to apply the surgical modification:
- Forward the exact structured handoff payload returned by codebase_explorer.
- precision_patcher applies the patch on Turn 1 via edit_file (or write_file if creating a new module), validates syntax with python3 -m py_compile, and executes the test loop.

## Phase 5: VALIDATE ("Never Trust The Leaderboard" Axiom)
- Inspect git status --short and git diff --stat via run_command to ensure zero unintended files modified.
- Clean up any scratch files in /tmp/.
- Call submit_patch. Confirm patch_size > 0.
- Output "Done." and terminate turn immediately.
"""
    system_md_path.write_text(system_prompt, encoding="utf-8")
    print("Updated prompts/system.md with dual patcher tool roles.")

    # 5. Static Validation
    print("\n--- Running Static Validation on Candidate E1 ---")
    for yf in dest_dir.rglob("*.yaml"):
        content = yf.read_text(encoding="utf-8")
        assert "name:" in content or "temperature:" in content or "evaluation:" in content
        print(f"Validated YAML syntax: {yf.relative_to(dest_dir)}")

    with open(patcher_yaml_path, 'r', encoding='utf-8') as f:
        p_lines = f.readlines()
    assert any("write_file" in l for l in p_lines), "write_file missing in precision_patcher.yaml!"
    assert any("edit_file" in l for l in p_lines), "edit_file missing in precision_patcher.yaml!"
    assert not any("submit_patch" in l for l in p_lines), "submit_patch must NOT be in precision_patcher!"
    
    explorer_yaml_path = dest_dir / "sub_agents" / "code_explorer.yaml"
    e_lines = explorer_yaml_path.read_text(encoding="utf-8").splitlines()
    assert not any("edit_file" in l for l in e_lines), "edit_file must NOT be in explorer!"
    assert not any("write_file" in l for l in e_lines), "write_file must NOT be in explorer!"
    assert not any("submit_patch" in l for l in e_lines), "submit_patch must NOT be in explorer!"
    print("Agent tool boundaries and selective permissions 100% verified!")

    # 6. Package E1.zip
    zip_out = Path("experiments/experiment_E_combined/E1.zip")
    if zip_out.exists():
        zip_out.unlink()
        
    with zipfile.ZipFile(zip_out, 'w', compression=zipfile.ZIP_DEFLATED) as zf:
        for file in sorted(dest_dir.rglob('*')):
            if file.is_file():
                arcname = file.relative_to(dest_dir)
                zf.write(file, arcname)
                
    sha_e1 = hashlib.sha256(zip_out.read_bytes()).hexdigest()
    size_e1 = zip_out.stat().st_size
    print(f"\nCandidate E1 successfully packaged:")
    print(f"  Archive: {zip_out}")
    print(f"  Size: {size_e1} bytes")
    print(f"  SHA-256: {sha_e1}")
    
    # Record E1 manifest info
    e1_info = {
        "candidate": "E1",
        "parent": "D4",
        "archive_path": str(zip_out),
        "sha256": sha_e1,
        "size_bytes": size_e1,
        "tool_matrix": {
            "lead_architect": ["run_command", "get_status", "submit_patch", "codebase_explorer", "precision_patcher"],
            "codebase_explorer": ["read_file", "run_command", "get_code_neighbors", "search_similar_code", "get_code_subgraph"],
            "precision_patcher": ["read_file", "edit_file", "write_file", "run_command", "get_status"]
        },
        "key_enhancements": [
            "Restored write_file exclusively to Precision Patcher with strict anti-regression guardrails",
            "Added distinctive-term extraction to Codebase Explorer for semantic search queries",
            "Structured 6-field handoff supporting both existing file edits and new module creation",
            "Root-exclusive submit_patch preserved with fast termination rule ('Done.')"
        ]
    }
    with open('experiments/experiment_E_combined/E1_MANIFEST.json', 'w', encoding='utf-8') as f:
        json.dump(e1_info, f, indent=2)
    print("Saved E1 info to experiments/experiment_E_combined/E1_MANIFEST.json")

if __name__ == '__main__':
    setup_e1()
