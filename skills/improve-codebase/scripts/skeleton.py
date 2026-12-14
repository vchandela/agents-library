#!/usr/bin/env python3
"""Print a codebase's skeleton: every file with its classes and function signatures, no bodies.

    skeleton.py [path ...]

A whole area then fits in context at once, so links between files are visible. Python files are
read with the ast module (classes, functions, methods, with their line numbers). Other files fall
back to the lines that declare something (function, class, interface, type, export, func, def),
which covers JavaScript, TypeScript and Go well enough to see the shape. Files git ignores, and
anything under .git or node_modules, are skipped.
"""

from __future__ import annotations

import ast
import re
import subprocess
import sys
from pathlib import Path

_DECL = re.compile(r"^\s*(export\s+)?(async\s+)?(function|class|interface|type|func|def|const\s+\w+\s*=\s*\()")
_SOURCE = {".py", ".js", ".mjs", ".ts", ".tsx", ".jsx", ".go"}


def python_outline(text: str) -> list[str]:
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return ["  (does not parse)"]
    lines = []

    def walk(nodes, depth):
        for node in nodes:
            if isinstance(node, ast.ClassDef):
                lines.append(f"{'  ' * depth}{node.lineno}: class {node.name}")
                walk(node.body, depth + 1)
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                args = ", ".join(a.arg for a in node.args.args)
                prefix = "async def" if isinstance(node, ast.AsyncFunctionDef) else "def"
                lines.append(f"{'  ' * depth}{node.lineno}: {prefix} {node.name}({args})")

    walk(tree.body, 1)
    return lines


def other_outline(text: str) -> list[str]:
    return [f"  {i}: {line.strip()[:120]}" for i, line in enumerate(text.splitlines(), 1) if _DECL.match(line)]


def files(paths: list[str]) -> list[Path]:
    out = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard", *paths],
                         capture_output=True, text=True)
    if out.returncode == 0:
        return [Path(p) for p in out.stdout.splitlines() if Path(p).suffix in _SOURCE]
    found = [p for root in paths or ["."] for p in Path(root).rglob("*") if p.suffix in _SOURCE]
    return [p for p in found if not {".git", "node_modules"} & set(p.parts)]


def main() -> int:
    for path in sorted(files(sys.argv[1:])):
        text = path.read_text(errors="replace")
        outline = python_outline(text) if path.suffix == ".py" else other_outline(text)
        print(f"{path} ({len(text.splitlines())} lines)")
        print("\n".join(outline))
    return 0


if __name__ == "__main__":
    sys.exit(main())
