#!/usr/bin/env python3
"""
fast_ast_grep.py - High-Performance AST Code Search for Autonomous SWE Agents.
Bans slow file dumps / cat commands by extracting exact symbol signatures, classes,
functions, call sites, and assignments via Abstract Syntax Tree traversal.
"""

import ast
import os
import re
import sys
import argparse
from pathlib import Path

IGNORED_DIRS = {
    ".git", "__pycache__", ".pytest_cache", "build", "dist",
    "node_modules", "venv", ".venv", ".tox", ".eggs", ".mypy_cache"
}

def format_arg(arg: ast.arg) -> str:
    """Formats an AST argument node into readable string."""
    anno = ""
    if arg.annotation:
        try:
            anno = f": {ast.unparse(arg.annotation)}"
        except Exception:
            anno = ": ..."
    return f"{arg.arg}{anno}"

def get_func_signature(node: ast.FunctionDef | ast.AsyncFunctionDef) -> str:
    """Formats function parameters and return type concisely."""
    args = []
    # Positional args
    for a in node.args.posonlyargs:
        args.append(format_arg(a))
    if node.args.posonlyargs:
        args.append("/")
    for a in node.args.args:
        args.append(format_arg(a))
    if node.args.vararg:
        args.append(f"*{format_arg(node.args.vararg)}")
    elif node.args.kwonlyargs:
        args.append("*")
    for a in node.args.kwonlyargs:
        args.append(format_arg(a))
    if node.args.kwarg:
        args.append(f"**{format_arg(node.args.kwarg)}")

    sig = f"({', '.join(args)})"
    if node.returns:
        try:
            sig += f" -> {ast.unparse(node.returns)}"
        except Exception:
            sig += " -> ..."
    return sig

class SymbolVisitor(ast.NodeVisitor):
    def __init__(self, filepath: str, symbol_query: str, regex_pattern: re.Pattern | None, search_type: str):
        self.filepath = filepath
        self.symbol_query = symbol_query.lower() if symbol_query else None
        self.regex = regex_pattern
        self.search_type = search_type
        self.matches = []

    def _matches_name(self, name: str) -> bool:
        if not name:
            return False
        if self.regex:
            return bool(self.regex.search(name))
        if self.symbol_query:
            return self.symbol_query in name.lower()
        return True

    def visit_ClassDef(self, node: ast.ClassDef):
        if self.search_type in ("all", "class") and self._matches_name(node.name):
            bases = []
            for b in node.bases:
                try:
                    bases.append(ast.unparse(b))
                except Exception:
                    bases.append("...")
            base_str = f"({', '.join(bases)})" if bases else ""
            doc = ast.get_docstring(node)
            first_doc = f" - \"{doc.splitlines()[0].strip()[:60]}\"" if doc else ""
            self.matches.append({
                "file": self.filepath,
                "line": node.lineno,
                "col": node.col_offset,
                "kind": "class",
                "desc": f"class {node.name}{base_str}{first_doc}"
            })
        self.generic_visit(node)

    def visit_FunctionDef(self, node: ast.FunctionDef):
        if self.search_type in ("all", "func") and self._matches_name(node.name):
            sig = get_func_signature(node)
            doc = ast.get_docstring(node)
            first_doc = f" - \"{doc.splitlines()[0].strip()[:60]}\"" if doc else ""
            self.matches.append({
                "file": self.filepath,
                "line": node.lineno,
                "col": node.col_offset,
                "kind": "def",
                "desc": f"def {node.name}{sig}{first_doc}"
            })
        self.generic_visit(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef):
        if self.search_type in ("all", "func", "async_func") and self._matches_name(node.name):
            sig = get_func_signature(node)
            doc = ast.get_docstring(node)
            first_doc = f" - \"{doc.splitlines()[0].strip()[:60]}\"" if doc else ""
            self.matches.append({
                "file": self.filepath,
                "line": node.lineno,
                "col": node.col_offset,
                "kind": "async def",
                "desc": f"async def {node.name}{sig}{first_doc}"
            })
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call):
        if self.search_type in ("all", "call"):
            func_name = ""
            try:
                func_name = ast.unparse(node.func)
            except Exception:
                pass
            if func_name and self._matches_name(func_name):
                self.matches.append({
                    "file": self.filepath,
                    "line": node.lineno,
                    "col": node.col_offset,
                    "kind": "call",
                    "desc": f"{func_name}(...)"
                })
        self.generic_visit(node)

    def visit_Assign(self, node: ast.Assign):
        if self.search_type in ("all", "assign"):
            for target in node.targets:
                target_name = ""
                try:
                    target_name = ast.unparse(target)
                except Exception:
                    pass
                if target_name and self._matches_name(target_name):
                    val_repr = ""
                    try:
                        val_repr = ast.unparse(node.value)
                        if len(val_repr) > 40:
                            val_repr = val_repr[:37] + "..."
                    except Exception:
                        val_repr = "..."
                    self.matches.append({
                        "file": self.filepath,
                        "line": node.lineno,
                        "col": node.col_offset,
                        "kind": "assign",
                        "desc": f"{target_name} = {val_repr}"
                    })
        self.generic_visit(node)

def scan_file(filepath: Path, symbol: str, regex: re.Pattern | None, search_type: str) -> list[dict]:
    try:
        content = filepath.read_text(encoding="utf-8", errors="ignore")
        tree = ast.parse(content, filename=str(filepath))
        visitor = SymbolVisitor(str(filepath), symbol, regex, search_type)
        visitor.visit(tree)
        return visitor.matches
    except (SyntaxError, UnicodeDecodeError):
        return []

def main():
    parser = argparse.ArgumentParser(description="AST Code Search - Fast, targeted symbol extraction.")
    parser.add_argument("--symbol", "-s", type=str, default="", help="Symbol name or substring to match")
    parser.add_argument("--regex", "-r", type=str, default="", help="Regex pattern to match symbol name")
    parser.add_argument("--path", "-p", type=str, default=".", help="Root directory or file to search")
    parser.add_argument("--type", "-t", type=str, default="all", choices=["all", "class", "func", "async_func", "call", "assign"], help="Filter by node type")
    parser.add_argument("--max-results", "-m", type=int, default=30, help="Max results to display")
    parser.add_argument("--summary", action="store_true", help="Print summary statistics only")

    args = parser.parse_args()

    regex_compiled = None
    if args.regex:
        try:
            regex_compiled = re.compile(args.regex, re.IGNORECASE)
        except re.error as e:
            print(f"ERROR: Invalid regex pattern '{args.regex}': {e}", file=sys.stderr)
            sys.exit(1)

    target_path = Path(args.path)
    if not target_path.exists():
        print(f"ERROR: Path '{args.path}' does not exist.", file=sys.stderr)
        sys.exit(1)

    python_files = []
    if target_path.is_file() and target_path.suffix == ".py":
        python_files.append(target_path)
    elif target_path.is_dir():
        for root, dirs, files in os.walk(target_path):
            dirs[:] = [d for d in dirs if d not in IGNORED_DIRS and not d.startswith(".")]
            for f in files:
                if f.endswith(".py"):
                    python_files.append(Path(root) / f)

    total_files = len(python_files)
    all_matches = []
    for pf in python_files:
        matches = scan_file(pf, args.symbol, regex_compiled, args.type)
        all_matches.extend(matches)
        if not args.summary and len(all_matches) >= args.max_results:
            break

    if args.summary:
        print(f"=== AST SCAN SUMMARY ===")
        print(f"Files scanned: {total_files}")
        print(f"Total symbol matches: {len(all_matches)}")
        kind_counts = {}
        for m in all_matches:
            kind_counts[m['kind']] = kind_counts.get(m['kind'], 0) + 1
        for k, v in sorted(kind_counts.items()):
            print(f"  - {k}: {v}")
        return

    # Print results formatted for token economy
    print(f"=== AST GREP RESULTS ({min(len(all_matches), args.max_results)} of {len(all_matches)} matches) ===")
    for m in all_matches[:args.max_results]:
        rel = m['file'].replace("\\", "/")
        print(f"{rel}:{m['line']}:{m['col']} [{m['kind']}] {m['desc']}")

    if len(all_matches) > args.max_results:
        print(f"... [Truncated: {len(all_matches) - args.max_results} additional matches omitted to save tokens]")

if __name__ == "__main__":
    main()

