#!/usr/bin/env python3
"""
Controlled 4-Arm Tool & Reliability Ablation Suite:
  1. V24 Baseline (G5_v24)
  2. G7 (Full: V24 + AST parallel_warnings + Repo Rules + 6m cap)
  3. G7 without AST parallel_warnings guard
  4. G7 without SQLite flow memory persistence
"""

import csv
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
G5_SCRIPTS = ROOT / "experiments" / "candidate_G5_v24_repotools" / "skills" / "repo-tools" / "scripts"
G7_SCRIPTS = ROOT / "experiments" / "candidate_G7_apex" / "skills" / "repo-tools" / "scripts"
OUT_DIR = Path(__file__).resolve().parent


def setup_repo(tmp: Path):
    subprocess.run(["git", "init"], cwd=tmp, check=True, capture_output=True)
    subprocess.run(["git", "config", "user.name", "ablation"], cwd=tmp, check=True)
    subprocess.run(["git", "config", "user.email", "ablation@test.local"], cwd=tmp, check=True)
    (tmp / "src" / "httpx").mkdir(parents=True)
    (tmp / "src" / "ahttpx").mkdir(parents=True)
    (tmp / "fastapi" / "_compat").mkdir(parents=True)
    (tmp / "src" / "httpx" / "__init__.py").write_text("", encoding="utf-8")
    (tmp / "src" / "ahttpx" / "__init__.py").write_text("", encoding="utf-8")
    (tmp / "fastapi" / "__init__.py").write_text("", encoding="utf-8")
    (tmp / "fastapi" / "_compat" / "__init__.py").write_text("", encoding="utf-8")
    (tmp / "src" / "httpx" / "_pool.py").write_text("class Pool:\n    def timeout(self):\n        return 5\n", encoding="utf-8")
    (tmp / "src" / "ahttpx" / "_pool.py").write_text("class AsyncPool:\n    async def timeout(self):\n        return 5\n", encoding="utf-8")
    (tmp / "fastapi" / "_compat" / "v2.py").write_text("VAL = 1\n", encoding="utf-8")
    (tmp / "fastapi" / "_compat" / "v1.py").write_text("VAL = 1\n", encoding="utf-8")
    (tmp / "src" / "httpx" / "_client.py").write_text(
        "HELPER = 1\n\nclass Client:\n    def get(self):\n        return HELPER\n\nclass AsyncClient:\n    async def get(self):\n        return HELPER\n",
        encoding="utf-8",
    )
    subprocess.run(["git", "add", "-A"], cwd=tmp, check=True, capture_output=True)
    subprocess.run(["git", "commit", "-m", "base"], cwd=tmp, check=True, capture_output=True)


def run_arm(name: str, scripts_dir: Path, wipe_state_each_call: bool = False, strip_ast_guard: bool = False):
    tmp = Path(tempfile.mkdtemp(prefix="abl_repo_"))
    ext_tmp = Path(tempfile.mkdtemp(prefix="abl_tmp_"))
    work_scripts = scripts_dir
    tmp_scripts_root = None

    try:
        if strip_ast_guard:
            tmp_scripts_root = Path(tempfile.mkdtemp(prefix="abl_noast_"))
            shutil.copytree(scripts_dir, tmp_scripts_root / "scripts")
            work_scripts = tmp_scripts_root / "scripts"
            cp_file = work_scripts / "check_patch.py"
            txt = cp_file.read_text(encoding="utf-8")
            txt = txt.replace("warnings += parallel_warnings(changed)", "# AST guard disabled")
            cp_file.write_text(txt, encoding="utf-8")

        setup_repo(tmp)
        env = os.environ.copy()
        env["WORKSPACE"] = str(tmp)
        env["TMPDIR"] = str(ext_tmp)
        env["PYTHONPATH"] = str(tmp / "src") + os.pathsep + str(tmp)

        t0 = time.perf_counter()

        def maybe_wipe():
            if wipe_state_each_call:
                st_dir = tmp / ".git" / "repo_tools"
                if st_dir.exists():
                    shutil.rmtree(st_dir, ignore_errors=True)

        # Task 1: Locate + edit ONLY httpx (miss ahttpx) & edit v2.py (miss v1.py)
        subprocess.run([sys.executable, str(work_scripts / "locate.py"), "timeout", "Pool"], cwd=tmp, env=env, check=True, capture_output=True)
        maybe_wipe()
        subprocess.run([sys.executable, str(work_scripts / "edit.py"), "src/httpx/_pool.py", "3", "3", "        return 10"], cwd=tmp, env=env, check=True, capture_output=True)
        maybe_wipe()
        subprocess.run([sys.executable, str(work_scripts / "edit.py"), "fastapi/_compat/v2.py", "1", "1", "VAL = 2"], cwd=tmp, env=env, check=True, capture_output=True)
        maybe_wipe()

        st = subprocess.run([sys.executable, str(work_scripts / "status.py")], cwd=tmp, env=env, check=True, capture_output=True, text=True)
        state_preserved = ("calls so far: 3" in st.stdout and "edits: 2 ok" in st.stdout)

        cp = subprocess.run([sys.executable, str(work_scripts / "check_patch.py")], cwd=tmp, env=env, check=True, capture_output=True, text=True)
        caught_ahttpx = ("src/ahttpx/_pool.py was NOT modified" in cp.stdout)
        caught_v1 = ("fastapi/_compat/v1.py was NOT modified" in cp.stdout)

        # False positive test on shared HELPER
        subprocess.run([sys.executable, str(work_scripts / "edit.py"), "src/httpx/_client.py", "1", "1", "HELPER = 2"], cwd=tmp, env=env, check=True, capture_output=True)
        cp2 = subprocess.run([sys.executable, str(work_scripts / "check_patch.py")], cwd=tmp, env=env, check=True, capture_output=True, text=True)
        false_pos = ("AsyncClient in the same file was NOT modified" in cp2.stdout)

        elapsed_ms = round((time.perf_counter() - t0) * 1000, 1)
        return {
            "candidate": name,
            "state_preserved": state_preserved,
            "caught_missed_ahttpx": caught_ahttpx,
            "caught_missed_v1": caught_v1,
            "false_positive_on_shared": false_pos,
            "runtime_ms": elapsed_ms,
        }
    finally:
        for d in [p for p in (tmp, ext_tmp, tmp_scripts_root) if p is not None]:
            subprocess.run(["cmd", "/c", "rmdir", "/s", "/q", str(d)], capture_output=True)


def main():
    rows = [
        run_arm("V24_baseline", G5_SCRIPTS, wipe_state_each_call=False, strip_ast_guard=False),
        run_arm("G7_full", G7_SCRIPTS, wipe_state_each_call=False, strip_ast_guard=False),
        run_arm("G7_without_AST_guard", G7_SCRIPTS, wipe_state_each_call=False, strip_ast_guard=True),
        run_arm("G7_without_SQLite_memory", G7_SCRIPTS, wipe_state_each_call=True, strip_ast_guard=False),
    ]
    csv_path = OUT_DIR / "ablation_results.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    for r in rows:
        print(
            f"{r['candidate']:26} | state={str(r['state_preserved']):5} | "
            f"ahttpx_caught={str(r['caught_missed_ahttpx']):5} | v1_caught={str(r['caught_missed_v1']):5} | "
            f"false_pos={str(r['false_positive_on_shared']):5} | {r['runtime_ms']} ms"
        )


if __name__ == "__main__":
    main()
