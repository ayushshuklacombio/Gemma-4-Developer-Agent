#!/usr/bin/env python3
"""
Independent Archive Extraction & Verification Suite
Project Gemma - Phase 3 Pre-Flight Packaging
"""

import filecmp
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path
import yaml

RELEASE_DIR = Path("experiments/experiment_E_combined/candidate_E2_release").resolve()
STAGING_DIR = RELEASE_DIR / "staging"
ZIP_PATH = RELEASE_DIR / "E2.zip"
PROJECT_ROOT = RELEASE_DIR.parents[2]
BASELINE_ARCHIVE = PROJECT_ROOT / "backup_022_baseline" / "submission_022.zip"
EXPECTED_BASELINE_SHA256 = "5de600fcad28892028295fcbca68e365049ba988d541ddc0665b683d046201a2"

MANDATORY_ARCHIVE_FILES = {
    "agent.yaml",
    "eval_config.yaml",
    "sampling.yaml",
    "configs/sampling.yaml",
    "prompts/system.md",
    "prompts/explorer.md",
    "prompts/patcher.md",
    "sub_agents/code_explorer.yaml",
    "sub_agents/precision_patcher.yaml",
    "skills/repo_navigation/SKILL.md",
    "skills/repo_navigation/scripts/fast_ast_grep.py",
    "skills/repo_navigation/scripts/sandbox_test_runner.py"
}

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

def run_preflight_audit():
    print("=" * 80)
    print("PROJECT GEMMA — CANDIDATE E2 PRE-FLIGHT INDEPENDENT EXTRACTION & AUDIT")
    print("=" * 80)
    
    audit_results = {}
    
    # 0. Baseline 0.22 SHA-256 Check
    b_hash = sha256_file(BASELINE_ARCHIVE)
    assert b_hash == EXPECTED_BASELINE_SHA256, f"Baseline hash mismatch! Got {b_hash}"
    audit_results["baseline_hash_verification"] = {
        "status": "PASS",
        "archive": "backup_022_baseline/submission_022.zip",
        "sha256": b_hash
    }
    print(f"[PASS] 0. Verified Protected Baseline SHA-256: {b_hash}")

    # 1. Archive Integrity Test
    assert ZIP_PATH.exists(), f"Missing archive: {ZIP_PATH}"
    zip_size = ZIP_PATH.stat().st_size
    zip_sha256 = sha256_file(ZIP_PATH)
    
    with zipfile.ZipFile(ZIP_PATH, "r") as zf:
        bad_file = zf.testzip()
        namelist = zf.namelist()
        
    assert bad_file is None, f"Zip integrity test failed on {bad_file}"
    audit_results["archive_integrity"] = {
        "status": "PASS",
        "zip_size_bytes": zip_size,
        "zip_sha256": zip_sha256,
        "bad_crc_file": bad_file
    }
    print(f"[PASS] 1. Archive integrity check: 0 CRC errors (Size: {zip_size:,} bytes, SHA-256: {zip_sha256[:16]}...)")

    # 2. Extract into disposable directory
    extract_dir = Path(tempfile.mkdtemp(prefix="e2_preflight_extract_"))
    try:
        with zipfile.ZipFile(ZIP_PATH, "r") as zf:
            zf.extractall(extract_dir)
            
        print(f"Extracted {len(namelist)} archive members into temporary sandbox: {extract_dir}")
        
        # 3. Path Traversal & Absolute Path Check
        illegal_paths = []
        for name in namelist:
            if name.startswith(("/", "\\", "..")) or ".." in name.split("/"):
                illegal_paths.append(name)
        assert len(illegal_paths) == 0, f"Illegal archive paths found: {illegal_paths}"
        audit_results["path_safety"] = {
            "status": "PASS",
            "illegal_paths_count": len(illegal_paths)
        }
        print(f"[PASS] 2. Path safety check: 0 absolute or traversal paths in archive.")

        # 4. Mandatory Files & Inventory Match Check
        extracted_files = set()
        for root, _, files in os.walk(extract_dir):
            for f in files:
                p = Path(root) / f
                extracted_files.add(p.relative_to(extract_dir).as_posix())
                
        missing_mandatory = MANDATORY_ARCHIVE_FILES - extracted_files
        unexpected_files = extracted_files - MANDATORY_ARCHIVE_FILES
        assert len(missing_mandatory) == 0, f"Missing mandatory files: {missing_mandatory}"
        assert len(unexpected_files) == 0, f"Unexpected files in archive: {unexpected_files}"
        
        audit_results["file_inventory"] = {
            "status": "PASS",
            "expected_count": len(MANDATORY_ARCHIVE_FILES),
            "actual_count": len(extracted_files),
            "missing_files": list(missing_mandatory),
            "unexpected_files": list(unexpected_files)
        }
        print(f"[PASS] 3. File inventory check: Exactly {len(extracted_files)} files, 0 missing, 0 unexpected.")

        # 5. Checksum Comparison with Staged Source
        checksum_mismatches = []
        file_hashes = {}
        for rel in sorted(list(MANDATORY_ARCHIVE_FILES)):
            src_f = STAGING_DIR / rel
            ext_f = extract_dir / rel
            h_src = sha256_file(src_f)
            h_ext = sha256_file(ext_f)
            file_hashes[rel] = {
                "size_bytes": ext_f.stat().st_size,
                "sha256": h_ext
            }
            if h_src != h_ext:
                checksum_mismatches.append(rel)
                
        assert len(checksum_mismatches) == 0, f"Extracted file checksum mismatch: {checksum_mismatches}"
        audit_results["checksum_verification"] = {
            "status": "PASS",
            "mismatches_count": len(checksum_mismatches)
        }
        print(f"[PASS] 4. Extracted checksums check: 100% byte-for-byte match against staged files.")

        # 6. YAML Syntax and !include Resolution Check
        yaml_files = list(extract_dir.glob("**/*.yaml"))
        yaml_issues = {}
        for yf in yaml_files:
            rel_y = yf.relative_to(extract_dir).as_posix()
            try:
                content = yf.read_text(encoding="utf-8")
                yaml.load(content, Loader=IncludeLoader)
                includes = re.findall(r"!include\s+([^\s\n]+)", content)
                for inc in includes:
                    target = extract_dir / inc
                    if not target.exists():
                        yaml_issues.setdefault(rel_y, []).append(f"Missing include target: {inc}")
            except Exception as e:
                yaml_issues.setdefault(rel_y, []).append(str(e))
                
        assert len(yaml_issues) == 0, f"YAML include issues: {yaml_issues}"
        audit_results["yaml_and_includes"] = {
            "status": "PASS",
            "yaml_files_checked": len(yaml_files),
            "issues": yaml_issues
        }
        print(f"[PASS] 5. YAML syntax and !include check: 100% valid across {len(yaml_files)} YAML files.")

        # 7. Agent Declaration & Model Alias Check
        with open(extract_dir / "agent.yaml", "r", encoding="utf-8") as f:
            agent_cfg = yaml.load(f, Loader=IncludeLoader)
            
        root_name = agent_cfg.get("name")
        root_model = agent_cfg.get("model")
        assert root_name == "lead_planner_architect"
        assert root_model == "gemma-4-31b-it-qat-w4a16-ct"
        audit_results["agent_declaration"] = {
            "status": "PASS",
            "root_name": root_name,
            "root_model": root_model
        }
        print(f"[PASS] 6. Agent declaration check: root_name={root_name}, model={root_model}.")

        # 8. Tool Bindings & Root Autonomy Check
        raw_tools = agent_cfg.get("tools", [])
        direct_tools = [t for t in raw_tools if isinstance(t, str)]
        sub_agent_tools = [t["agent_tool"]["config_path"] for t in raw_tools if isinstance(t, dict) and "agent_tool" in t]
        
        essential_tools = {"read_file", "edit_file", "write_file", "run_command", "get_status", "submit_patch"}
        missing_essential = essential_tools - set(direct_tools)
        assert len(missing_essential) == 0, f"Root agent missing essential tools: {missing_essential}"
        
        audit_results["tool_bindings"] = {
            "status": "PASS",
            "direct_tools": direct_tools,
            "sub_agent_tools": sub_agent_tools,
            "missing_essential": list(missing_essential)
        }
        print(f"[PASS] 7. Tool bindings & Root Autonomy check: All 6 core workspace tools directly bound to Root.")

        # 9. Sampling Configurations Consistency Check
        s1 = extract_dir / "sampling.yaml"
        s2 = extract_dir / "configs" / "sampling.yaml"
        assert filecmp.cmp(s1, s2, shallow=False), "sampling.yaml and configs/sampling.yaml do not match!"
        
        with open(s1, "r", encoding="utf-8") as f:
            sampling_cfg = yaml.safe_load(f)
            
        assert sampling_cfg.get("temperature") == 0.0
        assert sampling_cfg.get("thinking_config", {}).get("thinking_budget") == 1024
        assert sampling_cfg.get("thinking_config", {}).get("include_thoughts") is True
        
        audit_results["sampling_consistency"] = {
            "status": "PASS",
            "temperature": sampling_cfg.get("temperature"),
            "thinking_budget": sampling_cfg.get("thinking_config", {}).get("thinking_budget"),
            "include_thoughts": sampling_cfg.get("thinking_config", {}).get("include_thoughts")
        }
        print(f"[PASS] 8. Sampling configuration check: temp=0.0, thinking_budget=1024, include_thoughts=true.")

        # 10. Prompt Reference & In-Container Script Isolation Check
        prompt_files = list((extract_dir / "prompts").glob("*.md"))
        illegal_script_calls = {}
        for pf in prompt_files:
            txt = pf.read_text(encoding="utf-8")
            matches = re.findall(r"python3\s+skills/[^\s\n]+", txt)
            if matches:
                illegal_script_calls[pf.name] = matches
                
        assert len(illegal_script_calls) == 0, f"Illegal script calls found in prompts: {illegal_script_calls}"
        audit_results["prompt_isolation"] = {
            "status": "PASS",
            "illegal_calls_count": len(illegal_script_calls)
        }
        print(f"[PASS] 9. In-container script isolation check: 0 illegal 'python3 skills/' calls in prompts.")

        # 11. Secrets and Credentials Scan
        secret_patterns = [
            r"AIza[0-9A-Za-z-_]{35}", # Google API Key
            r"sk-[0-9A-Za-z]{20,}",   # OpenAI/generic API Key
            r"ghp_[0-9A-Za-z]{36}",   # GitHub Personal Token
            r"kaggle_[0-9a-f]{32}",   # Kaggle key
            r"(?:password|secret|private_key)\s*[:=]\s*['\"][^'\"]+['\"]"
        ]
        found_secrets = []
        for root, _, files in os.walk(extract_dir):
            for f in files:
                p = Path(root) / f
                try:
                    content = p.read_text(encoding="utf-8", errors="ignore")
                    for pat in secret_patterns:
                        if re.search(pat, content, re.IGNORECASE):
                            found_secrets.append(f"{p.relative_to(extract_dir)} matched {pat}")
                except Exception:
                    pass
                    
        assert len(found_secrets) == 0, f"Secrets detected in archive: {found_secrets}"
        audit_results["secrets_scan"] = {
            "status": "PASS",
            "secrets_found_count": len(found_secrets)
        }
        print(f"[PASS] 10. Secrets & credentials scan: 0 API keys or private tokens detected.")

        # 12. Harness-Loading Procedure Status
        # The competition libraries adk_submission / swegemma are not installed locally on Windows
        audit_results["harness_compilation_check"] = {
            "status": "NOT EXECUTED",
            "reason": "adk_submission and swegemma packages not installed in local Windows environment; available exclusively in Kaggle Docker runtime."
        }
        print(f"[INFO] 11. Live harness compilation check: NOT EXECUTED (Libraries available only in Kaggle container).")

    finally:
        shutil.rmtree(extract_dir, ignore_errors=True)
        
    all_passed = all(
        v["status"] == "PASS" for k, v in audit_results.items()
        if k != "harness_compilation_check"
    )
    print("=" * 80)
    print(f"PRE-FLIGHT AUDIT SUMMARY: {'100% PASSED — READY FOR PACKAGING' if all_passed else 'AUDIT FAILED'}")
    print("=" * 80)
    return all_passed, audit_results, file_hashes, zip_size, zip_sha256

if __name__ == "__main__":
    success, results, file_hashes, zip_size, zip_sha256 = run_preflight_audit()
    sys.exit(0 if success else 1)
