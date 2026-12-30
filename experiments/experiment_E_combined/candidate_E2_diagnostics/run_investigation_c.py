#!/usr/bin/env python3
"""
Investigation C: Patch Application Safety Audit & Path Normalization
"""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

candidate_dir = Path(__file__).resolve().parent.parent / "candidate_E2"
sys.path.insert(0, str(candidate_dir))
from run_e2_phase2_screen import TASKS, apply_replacement

FORBIDDEN_PREFIXES = (
    "tests/", "test/", "testing/", "test_", "_test",
    "conftest.py", "pytest.ini", "pyproject.toml", "setup.cfg", "tox.ini"
)

def run_audit():
    print("=" * 75)
    print("INVESTIGATION C: PATCH APPLICATION SAFETY AUDIT (WITHOUT --unsafe-paths)")
    print("=" * 75)
    
    audit_results = []
    for i, t in enumerate(TASKS, 1):
        tmp_a = Path(tempfile.mkdtemp(prefix=f"sec_a_{i}_"))
        tmp_b = Path(tempfile.mkdtemp(prefix=f"sec_b_{i}_"))
        try:
            subprocess.run(["git", "init"], cwd=tmp_a, check=True, capture_output=True)
            subprocess.run(["git", "config", "user.name", "test"], cwd=tmp_a, check=True)
            subprocess.run(["git", "config", "user.email", "test@test.com"], cwd=tmp_a, check=True)
            (tmp_a / ".git" / "info" / "exclude").parent.mkdir(parents=True, exist_ok=True)
            (tmp_a / ".git" / "info" / "exclude").write_text("__pycache__/\n*.pyc\n", encoding="utf-8")
            
            src = tmp_a / t["source_file"]
            src.parent.mkdir(parents=True, exist_ok=True)
            src.write_text(t["initial_code"], encoding="utf-8")
            subprocess.run(["git", "add", "-A"], cwd=tmp_a, check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "base"], cwd=tmp_a, check=True, capture_output=True)
            
            new_c, _, _ = apply_replacement(t["initial_code"], t["old_str"], t["new_str"])
            src.write_text(new_c, encoding="utf-8")
            subprocess.run(["git", "add", "-N", "."], cwd=tmp_a, check=True, capture_output=True)
            diff = subprocess.run(["git", "diff", "HEAD"], cwd=tmp_a, check=True, capture_output=True, text=True).stdout
            
            # Security checks on diff
            lines = diff.splitlines()
            touched_files = set()
            has_traversal = False
            has_absolute = False
            has_forbidden = False
            
            for l in lines:
                if l.startswith("--- a/") or l.startswith("+++ b/"):
                    p = l[6:].strip()
                    touched_files.add(p)
                    if ".." in p:
                        has_traversal = True
                    if p.startswith("/") or (len(p) > 2 and p[1] == ":"):
                        has_absolute = True
                    for fb in FORBIDDEN_PREFIXES:
                        if p.startswith(fb) or f"/{fb}" in p:
                            has_forbidden = True
                        
            # Apply in tmp_b WITHOUT --unsafe-paths (pure standard git apply)
            subprocess.run(["git", "clone", str(tmp_a), str(tmp_b)], check=True, capture_output=True)
            patch_file = tmp_b / "patch.diff"
            patch_file.write_text(diff, encoding="utf-8")
            
            apply_res = subprocess.run(["git", "apply", str(patch_file)], cwd=tmp_b, capture_output=True, text=True)
            clean = (apply_res.returncode == 0)
            
            # Verify file integrity after patch
            patched_file = tmp_b / t["source_file"]
            integrity_ok = patched_file.exists() and (patched_file.read_text(encoding="utf-8") == new_c)
            
            res_entry = {
                "task_id": t["task_id"],
                "repo": t["repo"],
                "touched_files": sorted(list(touched_files)),
                "has_traversal": has_traversal,
                "has_absolute": has_absolute,
                "has_forbidden": has_forbidden,
                "normal_git_apply_clean": clean,
                "file_integrity_verified": integrity_ok
            }
            audit_results.append(res_entry)
            
            print(f"Task {i} [{t['task_id']}]:")
            print(f"  Target File:            {t['source_file']}")
            print(f"  Path Traversal (..):    {'DETECTED (FAIL)' if has_traversal else 'NONE (PASS)'}")
            print(f"  Absolute Path:          {'DETECTED (FAIL)' if has_absolute else 'NONE (PASS)'}")
            print(f"  Forbidden Files:        {'TOUCHED (FAIL)' if has_forbidden else 'NONE (PASS)'}")
            print(f"  Standard git apply:     {'CLEAN (PASS)' if clean else 'FAILED: ' + apply_res.stderr}")
            print(f"  File Integrity Match:   {'EXACT (PASS)' if integrity_ok else 'MISMATCH (FAIL)'}")
            print("-" * 75)
        finally:
            shutil.rmtree(tmp_a, ignore_errors=True)
            shutil.rmtree(tmp_b, ignore_errors=True)
            
    all_secure = all(
        (not r["has_traversal"]) and (not r["has_absolute"]) and (not r["has_forbidden"]) and
        r["normal_git_apply_clean"] and r["file_integrity_verified"]
        for r in audit_results
    )
    print(f"Overall Patch Application Safety Status: {'ALL PATCHES 100% SECURE' if all_secure else 'SECURITY ISSUES DETECTED'}")
    print("=" * 75)
    return audit_results

if __name__ == "__main__":
    run_audit()
