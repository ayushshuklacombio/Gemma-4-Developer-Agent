---
name: repo_navigation
description: High-performance repository navigation, AST-based symbol extraction, and sandboxed test validation tools.
---

# Repository Navigation Skill

This skill provides high-speed, token-efficient repository inspection and sandboxed test execution inside the competition environment.

## Available Scripts

### 1. `scripts/fast_ast_grep.py`
High-speed Python Abstract Syntax Tree (AST) search tool. Replaces token-expensive file dumping and broad `cat` commands with targeted symbol extraction.
Usage:
```bash
python3 skills/repo_navigation/scripts/fast_ast_grep.py --symbol <name> [--path <dir>] [--type <class|func|call|assign|all>]
```

### 2. `scripts/sandbox_test_runner.py`
Automated validation harness that intercepts code modifications, executes targeted pytest/unittest cases in the isolated container sandbox, and extracts minimal, high-signal failure traces.
Usage:
```bash
python3 skills/repo_navigation/scripts/sandbox_test_runner.py --test <test_path_or_node> [--timeout 60]
```

