import tempfile
import subprocess
import os
import shutil
from pathlib import Path

# Create disposable isolated directory
tmpdir = Path(tempfile.mkdtemp(prefix="gemma_test_file_creation_"))
tmpdir_b = Path(tempfile.mkdtemp(prefix="gemma_test_container_b_"))
print(f"Disposable workspace Container A: {tmpdir}")
print(f"Disposable workspace Container B: {tmpdir_b}")

try:
    # 1. Initialize git repo in Container A
    subprocess.run(["git", "init"], cwd=tmpdir, check=True, capture_output=True)
    subprocess.run(["git", "config", "user.name", "test"], cwd=tmpdir, check=True)
    subprocess.run(["git", "config", "user.email", "test@test.com"], cwd=tmpdir, check=True)
    
    # Create baseline commit
    (tmpdir / "existing.py").write_text("def existing():\n    return 42\n", encoding="utf-8")
    subprocess.run(["git", "add", "existing.py"], cwd=tmpdir, check=True)
    subprocess.run(["git", "commit", "-m", "Initial commit"], cwd=tmpdir, check=True, capture_output=True)
    
    # 2. Test Shell Creation via bash/python run_command
    # Case: Creating a new file inside nested directory
    nested_dir = tmpdir / "pkg" / "subpkg"
    nested_dir.mkdir(parents=True, exist_ok=True)
    new_file = nested_dir / "new_module.py"
    
    complex_content = (
        "# Complex python code with quotes, docstrings, and backslashes\n"
        "import os, sys, re\n\n"
        "REGEX = r'\\b[a-z_]+\\b'\n\n"
        "def compute(val: str = \"default\"):\n"
        "    \"\"\"Docstring with 'single' and \"double\" quotes.\"\"\"\n"
        "    return f'Result: {val} $100'\n"
    )
    new_file.write_text(complex_content, encoding="utf-8")
    
    # 3. Test git add -N . && git diff HEAD (the exact swegemma submit_patch command)
    subprocess.run(["git", "add", "-N", "."], cwd=tmpdir, check=True)
    diff_res = subprocess.run(["git", "diff", "HEAD"], cwd=tmpdir, check=True, capture_output=True, text=True)
    
    patch = diff_res.stdout
    print("\n--- Generated Git Patch ---")
    for line in patch.splitlines():
        print(" ", line)
        
    assert "diff --git a/pkg/subpkg/new_module.py b/pkg/subpkg/new_module.py" in patch
    assert "--- /dev/null" in patch or "--- a/pkg/subpkg/new_module.py" in patch
    assert "+++ b/pkg/subpkg/new_module.py" in patch
    assert "@@ -0,0" in patch
    
    # 4. Test Phase 2 Grader: Apply patch in fresh Container B checkout
    subprocess.run(["git", "clone", str(tmpdir), str(tmpdir_b)], check=True, capture_output=True)
    
    patch_file = tmpdir_b / "agent.patch"
    patch_file.write_text(patch, encoding="utf-8")
    apply_res = subprocess.run(["git", "apply", str(patch_file)], cwd=tmpdir_b, capture_output=True, text=True)
    print("\nGit apply in fresh Container B exit code:", apply_res.returncode)
    assert apply_res.returncode == 0, f"Git apply failed: {apply_res.stderr}"
    
    applied_content = (tmpdir_b / "pkg" / "subpkg" / "new_module.py").read_text(encoding="utf-8")
    assert applied_content == complex_content
    print("Verification: applied_content == complex_content -> EXACT MATCH!")
    print("\n[RESULT 1]: git add -N . && git diff HEAD perfectly captures newly created files!")
    print("[RESULT 2]: Phase 2 Container B git apply seamlessly reconstructs the new file!")

    # 5. Now evaluate the reliability comparison between:
    # A) Shell-based creation via run_command (e.g. bash heredoc or python -c)
    # B) Native write_file tool
    print("\n--- Mechanism Comparison: run_command vs write_file ---")
    print("Evaluating shell invocation risks in autonomous LLM execution:")
    print("1. Parent directory creation: run_command requires explicit 'mkdir -p' before writing;")
    print("   if the LLM forgets 'mkdir -p', shell redirection fails with 'No such file or directory'.")
    print("2. Shell escaping: Dollar signs ($), backticks (`), and double quotes (\") in code require")
    print("   heredoc quoting (<<'EOF'); if the LLM emits unquoted (<<EOF), variables expand unexpectedly.")
    print("3. Tool calls: Shell creation costs 1 run_command call; write_file costs 1 write_file call.")
    print("4. Uniqueness / Git Hygiene: In D4, Precision Patcher is specialized for code changes.")
    print("   Granting write_file to Precision Patcher provides a clean, structured JSON API:")
    print("   write_file(filepath='...', content='...') automatically creates parent dirs and avoids shell escapes!")

finally:
    shutil.rmtree(tmpdir, ignore_errors=True)
    shutil.rmtree(tmpdir_b, ignore_errors=True)
