#!/usr/bin/env python3
"""
Diagnostic Reproduction Suite for SymPy and Pytest
Investigating Package Shadowing and Descriptor Semantics
"""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

# Add Candidate E2 path
candidate_dir = Path(__file__).resolve().parent.parent / "candidate_E2"
sys.path.insert(0, str(candidate_dir))
from run_e2_phase2_screen import TASKS, apply_replacement

def run_sympy_diagnosis():
    print("=" * 70)
    print("INVESTIGATION A: SYMPY (sympy__sympy-20590)")
    print("=" * 70)
    t = TASKS[1]
    
    # 1. Unisolated run (Host site-packages shadowing)
    tmp1 = Path(tempfile.mkdtemp(prefix="sympy_unisolated_"))
    try:
        src = tmp1 / t["source_file"]
        src.parent.mkdir(parents=True, exist_ok=True)
        new_c, _, _ = apply_replacement(t["initial_code"], t["old_str"], t["new_str"])
        src.write_text(new_c, encoding="utf-8")
        
        v_unisolated = tmp1 / "verify.py"
        v_unisolated.write_text(t["verify_code"], encoding="utf-8")
        res1 = subprocess.run([sys.executable, str(v_unisolated)], cwd=tmp1, capture_output=True, text=True)
        print("[RUN 1 - UNISOLATED] Returncode:", res1.returncode)
        if res1.returncode != 0:
            print("  Failure trace (Host shadowing):\n ", res1.stderr.strip().splitlines()[-1])
    finally:
        shutil.rmtree(tmp1, ignore_errors=True)

    # 2. Hermetic run (Package roots defined & sys.path strictly prioritized)
    tmp2 = Path(tempfile.mkdtemp(prefix="sympy_isolated_"))
    try:
        src = tmp2 / t["source_file"]
        src.parent.mkdir(parents=True, exist_ok=True)
        # Ensure package tree is valid
        (tmp2 / "sympy" / "__init__.py").write_text("", encoding="utf-8")
        (tmp2 / "sympy" / "core" / "__init__.py").write_text("", encoding="utf-8")
        new_c, _, _ = apply_replacement(t["initial_code"], t["old_str"], t["new_str"])
        src.write_text(new_c, encoding="utf-8")
        
        v_code = (
            "import sys\n"
            "from pathlib import Path\n"
            "sys.path.insert(0, str(Path(__file__).parent))\n"
            "import sympy\n"
            "print('  Imported sympy from:', sympy.__file__)\n"
            f"{t['verify_code']}\n"
        )
        v_isolated = tmp2 / "verify.py"
        v_isolated.write_text(v_code, encoding="utf-8")
        res2 = subprocess.run([sys.executable, str(v_isolated)], cwd=tmp2, capture_output=True, text=True)
        print("[RUN 2 - ISOLATED] Returncode:", res2.returncode)
        print("  Stdout:", res2.stdout.strip())
        if res2.returncode != 0:
            print("  Stderr:", res2.stderr.strip())
    finally:
        shutil.rmtree(tmp2, ignore_errors=True)

def run_pytest_diagnosis():
    print("\n" + "=" * 70)
    print("INVESTIGATION B: PYTEST (pytest-dev__pytest-7373)")
    print("=" * 70)
    t = TASKS[3]
    
    # 1. Unisolated run (Host site-packages shadowing)
    tmp1 = Path(tempfile.mkdtemp(prefix="pytest_unisolated_"))
    try:
        src = tmp1 / t["source_file"]
        src.parent.mkdir(parents=True, exist_ok=True)
        new_c, _, _ = apply_replacement(t["initial_code"], t["old_str"], t["new_str"])
        src.write_text(new_c, encoding="utf-8")
        
        v_unisolated = tmp1 / "verify.py"
        v_unisolated.write_text(t["verify_code"], encoding="utf-8")
        res1 = subprocess.run([sys.executable, str(v_unisolated)], cwd=tmp1, capture_output=True, text=True)
        print("[RUN 1 - UNISOLATED] Returncode:", res1.returncode)
        if res1.returncode != 0:
            print("  Failure trace (Host shadowing):\n ", res1.stderr.strip().splitlines()[-1])
    finally:
        shutil.rmtree(tmp1, ignore_errors=True)

    # 2. Hermetic run (Package roots defined & sys.path strictly prioritized to src)
    tmp2 = Path(tempfile.mkdtemp(prefix="pytest_isolated_"))
    try:
        src = tmp2 / t["source_file"]
        src.parent.mkdir(parents=True, exist_ok=True)
        (tmp2 / "src" / "__init__.py").write_text("", encoding="utf-8")
        (tmp2 / "src" / "_pytest" / "__init__.py").write_text("", encoding="utf-8")
        (tmp2 / "src" / "_pytest" / "mark" / "__init__.py").write_text("", encoding="utf-8")
        new_c, _, _ = apply_replacement(t["initial_code"], t["old_str"], t["new_str"])
        src.write_text(new_c, encoding="utf-8")
        
        v_code = (
            "import sys\n"
            "from pathlib import Path\n"
            "sys.path.insert(0, str(Path(__file__).parent / 'src'))\n"
            "import _pytest\n"
            "print('  Imported _pytest from:', _pytest.__file__)\n"
            f"{t['verify_code']}\n"
        )
        v_isolated = tmp2 / "verify.py"
        v_isolated.write_text(v_code, encoding="utf-8")
        res2 = subprocess.run([sys.executable, str(v_isolated)], cwd=tmp2, capture_output=True, text=True)
        print("[RUN 2 - ISOLATED] Returncode:", res2.returncode)
        print("  Stdout:", res2.stdout.strip())
        if res2.returncode != 0:
            print("  Stderr:", res2.stderr.strip())
    finally:
        shutil.rmtree(tmp2, ignore_errors=True)

if __name__ == "__main__":
    import textwrap
    run_sympy_diagnosis()
    run_pytest_diagnosis()
