#!/usr/bin/env python3
"""
sandbox_test_runner.py - Automated In-Sandbox Validation Harness.
Executes targeted tests in the hermetic sandbox, parses failure modes,
and extracts compact, high-signal stack traces to enable rapid regression loops.
"""

import os
import re
import sys
import time
import argparse
import subprocess
import py_compile
from pathlib import Path

def check_syntax_on_modified_files() -> list[str]:
    """Runs py_compile on git modified and staged python files."""
    errors = []
    try:
        res = subprocess.run(
            ["git", "status", "--porcelain"],
            capture_output=True,
            text=True,
            timeout=10
        )
        if res.returncode == 0:
            for line in res.stdout.splitlines():
                parts = line.strip().split()
                if len(parts) >= 2:
                    filepath = parts[-1]
                    if filepath.endswith(".py") and os.path.isfile(filepath):
                        try:
                            py_compile.compile(filepath, doraise=True)
                        except py_compile.PyCompileError as pe:
                            errors.append(f"SyntaxError in {filepath}: {pe.msg}")
    except Exception:
        pass
    return errors

def extract_clean_trace(raw_output: str) -> tuple[str, list[str]]:
    """Extracts failure summary and compact non-boilerplate trace."""
    lines = raw_output.splitlines()
    failed_tests = []
    root_cause = ""
    trace_frames = []

    for line in lines:
        if "FAILED " in line and "::" in line:
            parts = line.split("FAILED ")
            if len(parts) > 1:
                test_node = parts[1].split()[0].strip()
                if test_node not in failed_tests:
                    failed_tests.append(test_node)
        elif line.startswith("E   ") or line.startswith("E  "):
            err_line = line[4:].strip()
            if not root_cause and ("Error:" in err_line or "Exception:" in err_line or "assert" in err_line):
                root_cause = err_line

    in_trace = False
    for line in lines:
        if line.strip().startswith("File \"") and ", line " in line:
            if "_pytest" not in line and "pluggy" not in line and "site-packages" not in line:
                in_trace = True
                trace_frames.append(line.strip())
        elif in_trace and line.startswith("    "):
            trace_frames.append(line.strip())
            in_trace = False
        elif line.startswith("E   "):
            trace_frames.append(line.strip())

    if not root_cause:
        for line in reversed(lines):
            if any(e in line for e in ["Error:", "Exception:", "AssertionError", "Failed"]):
                root_cause = line.strip()
                break

    compact_trace = trace_frames[-12:] if len(trace_frames) > 12 else trace_frames
    return root_cause or "Test assertion failed", failed_tests, compact_trace

def run_tests(test_target: str, keyword: str, timeout: int) -> dict:
    syntax_errors = check_syntax_on_modified_files()
    if syntax_errors:
        return {
            "status": "SYNTAX_ERROR",
            "duration": 0.0,
            "error_msg": "\n".join(syntax_errors),
            "failed_tests": [],
            "trace": []
        }

    # Decide execution strategy: pytest vs direct python script
    is_pytest_target = test_target.startswith("tests/") or test_target.startswith("tests\\") or "::" in test_target
    if is_pytest_target:
        cmd = [
            sys.executable, "-m", "pytest",
            test_target,
            "-x", "-q", "--tb=short",
            "-p", "no:anyio",
            "-o", "timeout=0"
        ]
        if keyword:
            cmd.extend(["-k", keyword])
    else:
        # Direct execution of verification/reproduction script
        cmd = [sys.executable, test_target]

    start_time = time.time()
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout
        )
        duration = time.time() - start_time
        combined_output = proc.stdout + "\n" + proc.stderr

        if proc.returncode == 0:
            return {
                "status": "PASSED",
                "duration": round(duration, 2),
                "error_msg": "",
                "failed_tests": [],
                "trace": []
            }
        else:
            root_cause, failed_tests, trace = extract_clean_trace(combined_output)
            return {
                "status": "FAILED",
                "duration": round(duration, 2),
                "error_msg": root_cause,
                "failed_tests": failed_tests or [test_target],
                "trace": trace
            }

    except subprocess.TimeoutExpired:
        duration = time.time() - start_time
        return {
            "status": "TIMEOUT",
            "duration": round(duration, 2),
            "error_msg": f"Test execution timed out after {timeout} seconds",
            "failed_tests": [test_target],
            "trace": []
        }
    except Exception as exc:
        return {
            "status": "ERROR",
            "duration": 0.0,
            "error_msg": str(exc),
            "failed_tests": [test_target],
            "trace": []
        }

def main():
    parser = argparse.ArgumentParser(description="Automated Sandbox Test Harness")
    parser.add_argument("--test", "-t", type=str, required=True, help="Test path, test file, or test node (e.g. tests/test_foo.py::test_bar)")
    parser.add_argument("--keyword", "-k", type=str, default="", help="Keyword filter expression for pytest (-k)")
    parser.add_argument("--timeout", type=int, default=60, help="Test execution timeout in seconds")

    args = parser.parse_args()

    result = run_tests(args.test, args.keyword, args.timeout)

    print("=" * 60)
    print("SANDBOX TEST VALIDATION REPORT")
    print("=" * 60)
    print(f"STATUS:   {result['status']}")
    print(f"DURATION: {result['duration']}s")

    if result["status"] == "PASSED":
        print("RESULT:   All targeted assertions passed cleanly.")
    elif result["status"] == "SYNTAX_ERROR":
        print(f"SYNTAX ERRORS DETECTED:\n{result['error_msg']}")
    else:
        print(f"PRIMARY ROOT CAUSE:")
        print(f"  {result['error_msg']}")
        if result["failed_tests"]:
            print("FAILED TEST NODES:")
            for node in result["failed_tests"]:
                print(f"  - {node}")
        if result["trace"]:
            print("COMPACT TRACE:")
            for line in result["trace"]:
                print(f"  {line}")

    print("=" * 60)
    sys.exit(0 if result["status"] == "PASSED" else 1)

if __name__ == "__main__":
    main()
