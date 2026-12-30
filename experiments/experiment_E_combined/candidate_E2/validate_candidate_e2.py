#!/usr/bin/env python3
"""
Candidate E2 Static Validation & Manifest Generation Suite
Project Gemma - Phase 1 Architectural Recovery
"""

import hashlib
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
import yaml

CANDIDATE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = CANDIDATE_DIR.parents[2]
BASELINE_ARCHIVE = PROJECT_ROOT / "backup_022_baseline" / "submission_022.zip"
EXPECTED_BASELINE_SHA256 = "5de600fcad28892028295fcbca68e365049ba988d541ddc0665b683d046201a2"

HARNESS_VALID_TOOLS = {
    "run_command", "submit_patch", "get_status",
    "read_file", "edit_file", "write_file",
    "get_code_neighbors", "search_similar_code", "get_code_subgraph"
}

class IncludeLoader(yaml.SafeLoader):
    pass

IncludeLoader.add_constructor("!include", lambda loader, node: loader.construct_scalar(node))

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest().lower()

def run_checks():
    results = {}
    print("=" * 80)
    print("RUNNING CANDIDATE E2 STATIC VALIDATION SUITE")
    print("=" * 80)

    # 1. Baseline 0.22 SHA-256 verification
    if not BASELINE_ARCHIVE.exists():
        results["baseline_hash_check"] = {"status": "FAIL", "error": f"Missing baseline archive: {BASELINE_ARCHIVE}"}
    else:
        actual_hash = sha256_file(BASELINE_ARCHIVE)
        if actual_hash == EXPECTED_BASELINE_SHA256:
            results["baseline_hash_check"] = {
                "status": "PASS",
                "sha256": actual_hash,
                "verified": True
            }
            print(f"[PASS] 1. Baseline 0.22 SHA-256 verified: {actual_hash}")
        else:
            results["baseline_hash_check"] = {
                "status": "FAIL",
                "expected": EXPECTED_BASELINE_SHA256,
                "actual": actual_hash
            }
            print(f"[FAIL] 1. Baseline hash mismatch! Expected {EXPECTED_BASELINE_SHA256}, got {actual_hash}")

    # 2. YAML syntax and !include reference validation
    yaml_files = list(CANDIDATE_DIR.glob("**/*.yaml")) + list(CANDIDATE_DIR.glob("**/*.yml"))
    yaml_status = {}
    for yf in yaml_files:
        try:
            with open(yf, "r", encoding="utf-8") as f:
                content = f.read()
                data = yaml.load(content, Loader=IncludeLoader)
            # Find all !include targets
            includes = re.findall(r"!include\s+([^\s\n]+)", content)
            missing_includes = []
            for inc in includes:
                target = CANDIDATE_DIR / inc
                if not target.exists():
                    missing_includes.append(inc)
            if missing_includes:
                yaml_status[str(yf.relative_to(CANDIDATE_DIR))] = {
                    "status": "FAIL",
                    "missing_includes": missing_includes
                }
            else:
                yaml_status[str(yf.relative_to(CANDIDATE_DIR))] = {
                    "status": "PASS",
                    "includes_verified": includes
                }
        except Exception as e:
            yaml_status[str(yf.relative_to(CANDIDATE_DIR))] = {"status": "FAIL", "error": str(e)}

    all_yaml_ok = all(v["status"] == "PASS" for v in yaml_status.values())
    results["yaml_validation"] = {"status": "PASS" if all_yaml_ok else "FAIL", "details": yaml_status}
    print(f"[{'PASS' if all_yaml_ok else 'FAIL'}] 2. YAML syntax & !include checks across {len(yaml_files)} files.")

    # 3. Agent names and declarations
    agent_yaml_path = CANDIDATE_DIR / "agent.yaml"
    with open(agent_yaml_path, "r", encoding="utf-8") as f:
        agent_data = yaml.load(f, Loader=IncludeLoader)

    root_name = agent_data.get("name")
    root_model = agent_data.get("model")
    name_ok = (root_name == "lead_planner_architect") and (root_model == "gemma-4-31b-it-qat-w4a16-ct")
    results["agent_declaration"] = {
        "status": "PASS" if name_ok else "FAIL",
        "name": root_name,
        "model": root_model
    }
    print(f"[{'PASS' if name_ok else 'FAIL'}] 3. Agent declaration: name={root_name}, model={root_model}")

    # 4. Tool-binding names and schemas against harness
    raw_tools = agent_data.get("tools", [])
    direct_tools = []
    agent_tools = []
    for t in raw_tools:
        if isinstance(t, str):
            direct_tools.append(t)
        elif isinstance(t, dict) and "agent_tool" in t:
            agent_tools.append(t["agent_tool"])

    essential_tools = {"read_file", "edit_file", "write_file", "run_command", "get_status", "submit_patch"}
    missing_essential = essential_tools - set(direct_tools)
    invalid_direct = set(direct_tools) - HARNESS_VALID_TOOLS

    tool_bindings_ok = (len(missing_essential) == 0) and (len(invalid_direct) == 0) and (len(agent_tools) == 2)
    results["tool_bindings"] = {
        "status": "PASS" if tool_bindings_ok else "FAIL",
        "direct_tools": direct_tools,
        "missing_essential": list(missing_essential),
        "invalid_direct": list(invalid_direct),
        "agent_tools_count": len(agent_tools)
    }
    print(f"[{'PASS' if tool_bindings_ok else 'FAIL'}] 4. Tool bindings: {len(direct_tools)} direct tools, all 6 essential tools bound directly to Root.")

    # 5. Root-level access to essential tools (Root Autonomy)
    results["root_autonomy"] = {
        "status": "PASS" if len(missing_essential) == 0 else "FAIL",
        "has_read_file": "read_file" in direct_tools,
        "has_edit_file": "edit_file" in direct_tools,
        "has_write_file": "write_file" in direct_tools,
        "has_run_command": "run_command" in direct_tools,
        "has_get_status": "get_status" in direct_tools,
        "has_submit_patch": "submit_patch" in direct_tools
    }
    print(f"[{'PASS' if len(missing_essential) == 0 else 'FAIL'}] 5. Root autonomy check: Complete independent execution enabled.")

    # 6. Graph-tool capability detection & defense in prompts
    sys_prompt_path = CANDIDATE_DIR / "prompts" / "system.md"
    with open(sys_prompt_path, "r", encoding="utf-8") as f:
        sys_prompt = f.read()

    graph_defense_present = all(repo in sys_prompt for repo in ["fastapi", "rich", "requests", "httpx"]) and \
                           ("DEFENSIVE GRAPH" in sys_prompt or "Pre-computed code graphs exist ONLY" in sys_prompt)
    results["graph_defense"] = {
        "status": "PASS" if graph_defense_present else "FAIL",
        "defensive_guard_present": graph_defense_present
    }
    print(f"[{'PASS' if graph_defense_present else 'FAIL'}] 6. Defensive graph tool routing check in system prompt.")

    # 7. Removal of unverified skills/ paths in prompts
    prompt_files = list((CANDIDATE_DIR / "prompts").glob("*.md"))
    unverified_skills_refs = {}
    for pf in prompt_files:
        with open(pf, "r", encoding="utf-8") as f:
            txt = f.read()
        matches = re.findall(r"python3\s+skills/[^\s\n]+", txt)
        if matches:
            unverified_skills_refs[str(pf.name)] = matches

    skills_refs_ok = (len(unverified_skills_refs) == 0)
    results["skills_path_isolation"] = {
        "status": "PASS" if skills_refs_ok else "FAIL",
        "unverified_references": unverified_skills_refs
    }
    print(f"[{'PASS' if skills_refs_ok else 'FAIL'}] 7. In-container skills/ path isolation check (0 illegal script calls).")

    # 8. Forbidden-path protections in prompts
    forbidden_terms = ["tests/", "conftest.py", "pytest.ini", "pyproject.toml", "setup.cfg", "tox.ini"]
    has_forbidden_guards = all(term in sys_prompt for term in forbidden_terms)
    results["forbidden_path_guards"] = {
        "status": "PASS" if has_forbidden_guards else "FAIL",
        "checked_terms": forbidden_terms
    }
    print(f"[{'PASS' if has_forbidden_guards else 'FAIL'}] 8. Forbidden target path protections check.")

    # 9. Guarded write_file rules in prompts
    write_guards_present = ("write_file ONLY when" in sys_prompt or "Guarded New-File" in sys_prompt) and \
                           ("Confirm target file does NOT already exist" in sys_prompt or "Never overwrite" in sys_prompt)
    results["guarded_write_file"] = {
        "status": "PASS" if write_guards_present else "FAIL",
        "write_file_guarded": write_guards_present
    }
    print(f"[{'PASS' if write_guards_present else 'FAIL'}] 9. Guarded write_file check.")

    # 10. Sampling settings validation
    sampling_path = CANDIDATE_DIR / "configs" / "sampling.yaml"
    with open(sampling_path, "r", encoding="utf-8") as f:
        sampling_data = yaml.safe_load(f)

    temp = sampling_data.get("temperature")
    tb = sampling_data.get("thinking_config", {}).get("thinking_budget")
    it = sampling_data.get("thinking_config", {}).get("include_thoughts")
    sampling_ok = (temp == 0.0) and (tb == 1024) and (it is True)
    results["sampling_validation"] = {
        "status": "PASS" if sampling_ok else "FAIL",
        "temperature": temp,
        "thinking_budget": tb,
        "include_thoughts": it
    }
    print(f"[{'PASS' if sampling_ok else 'FAIL'}] 10. Sampling validation: temp={temp}, thinking_budget={tb}, include_thoughts={it}")

    # 11. Eval config validation
    eval_cfg_path = CANDIDATE_DIR / "eval_config.yaml"
    with open(eval_cfg_path, "r", encoding="utf-8") as f:
        eval_data = yaml.safe_load(f).get("evaluation", {})

    tc = eval_data.get("max_tool_calls")
    to = eval_data.get("timeout_seconds")
    tm = eval_data.get("max_time_minutes")
    turns = eval_data.get("max_turns")
    eval_ok = (tc == 28) and (to == 240) and (tm == 8) and (turns == 80)
    results["eval_config_validation"] = {
        "status": "PASS" if eval_ok else "FAIL",
        "max_tool_calls": tc,
        "timeout_seconds": to,
        "max_time_minutes": tm,
        "max_turns": turns
    }
    print(f"[{'PASS' if eval_ok else 'FAIL'}] 11. Evaluation config validation: tool_calls={tc}, timeout={to}s, time={tm}m, turns={turns}")

    # Compute candidate file manifest
    print("-" * 80)
    print("COMPUTING CANDIDATE FILE MANIFEST & CHECKSUMS")
    candidate_files = []
    for root, _, files in os.walk(CANDIDATE_DIR):
        for f in sorted(files):
            if f.endswith((".pyc", ".log", ".tmp")) or f == "E2_MANIFEST.json":
                continue
            fp = Path(root) / f
            rel = fp.relative_to(CANDIDATE_DIR).as_posix()
            size = fp.stat().st_size
            h = sha256_file(fp)
            candidate_files.append({
                "path": rel,
                "size_bytes": size,
                "sha256": h
            })

    all_pass = all(v["status"] == "PASS" for v in results.values())

    manifest = {
        "manifest_version": "1.0",
        "candidate_id": "candidate_E2_resilient_hybrid",
        "generation_timestamp": datetime.now(timezone.utc).isoformat(),
        "parent_baseline": {
            "archive": "backup_022_baseline/submission_022.zip",
            "expected_sha256": EXPECTED_BASELINE_SHA256,
            "verification_status": results["baseline_hash_check"]["status"]
        },
        "overall_validation_status": "PASS" if all_pass else "FAIL",
        "static_validation_results": results,
        "sampling_config": sampling_data,
        "evaluation_config": eval_data,
        "tool_binding_inventory": {
            "root_direct_tools": direct_tools,
            "advisory_sub_agents": [a.get("config_path") for a in agent_tools]
        },
        "unresolved_compatibility_issues": [],
        "files_count": len(candidate_files),
        "files": candidate_files
    }

    manifest_path = CANDIDATE_DIR / "E2_MANIFEST.json"
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    print(f"Candidate E2 Manifest written to: {manifest_path}")
    print(f"Total candidate files: {len(candidate_files)}")
    print(f"Overall Validation Result: {'ALL CHECKS PASSED' if all_pass else 'VALIDATION FAILED'}")
    print("=" * 80)
    return all_pass

if __name__ == "__main__":
    success = run_checks()
    sys.exit(0 if success else 1)
