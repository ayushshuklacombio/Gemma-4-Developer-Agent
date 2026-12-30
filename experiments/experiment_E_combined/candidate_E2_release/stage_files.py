#!/usr/bin/env python3
"""
Stage Clean Candidate E2 Submission Files
Project Gemma - Phase 3 Pre-Flight Packaging
"""

import filecmp
import hashlib
import os
import shutil
from pathlib import Path

SOURCE_DIR = Path("experiments/experiment_E_combined/candidate_E2").resolve()
STAGING_DIR = Path("experiments/experiment_E_combined/candidate_E2_release/staging").resolve()

# Exact submission files required by swegemma / adk-submission
SUBMISSION_FILES = [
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
    "skills/repo_navigation/scripts/sandbox_test_runner.py",
]

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest().lower()

def stage():
    print("=" * 70)
    print("STAGING CANDIDATE E2 RELEASE FILES")
    print("=" * 70)
    
    # Ensure staging directory exists
    STAGING_DIR.mkdir(parents=True, exist_ok=True)
    
    staged_inventory = []
    for rel_path in SUBMISSION_FILES:
        src = SOURCE_DIR / rel_path
        dst = STAGING_DIR / rel_path
        assert src.exists(), f"Missing required file: {src}"
        
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        
        h_src = sha256_file(src)
        h_dst = sha256_file(dst)
        assert h_src == h_dst, f"Copy mismatch for {rel_path}!"
        size = dst.stat().st_size
        
        staged_inventory.append({
            "path": rel_path,
            "size_bytes": size,
            "sha256": h_dst
        })
        print(f"Staged: {rel_path:<48} ({size:>5} B) | SHA-256: {h_dst[:16]}...")
        
    print("-" * 70)
    # Verify sampling.yaml and configs/sampling.yaml are identical
    f1 = STAGING_DIR / "sampling.yaml"
    f2 = STAGING_DIR / "configs" / "sampling.yaml"
    assert filecmp.cmp(f1, f2, shallow=False), "sampling.yaml and configs/sampling.yaml are not identical!"
    print("[PASS] Verified: sampling.yaml and configs/sampling.yaml are 100% byte-for-byte identical.")
    
    # Confirm exactly 12 files staged
    actual_staged = []
    for root, _, files in os.walk(STAGING_DIR):
        for f in files:
            p = Path(root) / f
            actual_staged.append(p.relative_to(STAGING_DIR).as_posix())
            
    assert len(actual_staged) == len(SUBMISSION_FILES), f"Unexpected file count! Expected {len(SUBMISSION_FILES)}, got {len(actual_staged)}"
    print(f"[PASS] Exact file count confirmed: {len(actual_staged)} files.")
    print("=" * 70)
    return staged_inventory

if __name__ == "__main__":
    stage()
