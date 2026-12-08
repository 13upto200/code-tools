"""Command dispatcher for code-tools."""

from __future__ import annotations

import argparse
import runpy
import sys
from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class ToolSpec:
    module: str
    title: str
    description: str


TOOLS: dict[str, ToolSpec] = {
    "code-analyzer": ToolSpec(
        "code_analyzer",
        "Code analyzer",
        "AST-based Python file metrics, imports, classes, functions, issues and suggestions.",
    ),
    "code-generator": ToolSpec(
        "code_generator",
        "Code generator",
        "Template-based Python snippets for functions, classes, dataclasses, CLIs and tests.",
    ),
    "import-diagnose": ToolSpec(
        "import_diagnose",
        "Import diagnose",
        "Project import diagnostics, import order variation and circular-import checks.",
    ),
    "import-organizer": ToolSpec(
        "import_organizer",
        "Import organizer",
        "Sort, deduplicate and regroup Python imports.",
    ),
    "indent-checker": ToolSpec(
        "indent_checker",
        "Indent checker",
        "Find common Python indentation and block-structure mistakes.",
    ),
    "method-analyzer": ToolSpec(
        "method_analyzer",
        "Method analyzer",
        "Detect missing/unused definitions, imports, callbacks, self attributes and typo candidates.",
    ),
    "pycutter": ToolSpec(
        "pycutter",
        "pyCutter",
        "Split Python files into class text blocks plus helper-function context for LLM review.",
    ),
    "python-cli-editor": ToolSpec(
        "python_cli_editor",
        "Python CLI editor",
        "Inspect and structurally edit Python files with backups, test output and edit/merge flow.",
    ),
}

ALIASES = {
    "analyze": "code-analyzer",
    "editor": "python-cli-editor",
    "imports": "import-organizer",
    "diagnose-imports": "import-diagnose",
    "methods": "method-analyzer",
    "cut": "pycutter",
}


def normalize_tool_name(name: str) -> str:
    lowered = name.strip().lower().replace("_", "-")
    return ALIASES.get(lowered, lowered)


def run_tool(tool_name: str, tool_args: list[str]) -> None:
    normalized = normalize_tool_name(tool_name)
    if normalized not in TOOLS:
        available = ", ".join(sorted(TOOLS))
        raise SystemExit(f"Unknown tool '{tool_name}'. Available tools: {available}")

    module_name = TOOLS[normalized].module
    original_argv = sys.argv[:]
    try:
        sys.argv = [module_name] + tool_args
        runpy.run_module(f"code_tools.tools.{module_name}", run_name="__main__")
    finally:
        sys.argv = original_argv


def print_tool_list() -> None:
    print("code-tools")
    print()
    for name in sorted(TOOLS):
        spec = TOOLS[name]
        print(f"{name:18} {spec.description}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="code-tools",
        description="Standalone Python CLI tools for code analysis, editing, and LLM context extraction.",
    )
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("list", help="List bundled tools")

    run_parser = sub.add_parser("run", help="Run a bundled tool")
    run_parser.add_argument("tool", help="Tool name, e.g. python-cli-editor")
    run_parser.add_argument("args", nargs=argparse.REMAINDER, help="Arguments passed to the tool")

    return parser


def main(argv: list[str] | None = None) -> None:
    args = list(sys.argv[1:] if argv is None else argv)

    if args and normalize_tool_name(args[0]) in TOOLS:
        run_tool(args[0], args[1:])
        return

    parser = build_parser()
    ns = parser.parse_args(args)

    if ns.command == "list":
        print_tool_list()
    elif ns.command == "run":
        run_tool(ns.tool, ns.args)
    else:
        parser.print_help()


def _tool_entry(tool_name: str) -> Callable[[], None]:
    def _main() -> None:
        run_tool(tool_name, sys.argv[1:])

    return _main


code_analyzer_main = _tool_entry("code-analyzer")
code_generator_main = _tool_entry("code-generator")
import_diagnose_main = _tool_entry("import-diagnose")
import_organizer_main = _tool_entry("import-organizer")
indent_checker_main = _tool_entry("indent-checker")
method_analyzer_main = _tool_entry("method-analyzer")
pycutter_main = _tool_entry("pycutter")
python_cli_editor_main = _tool_entry("python-cli-editor")


if __name__ == "__main__":
    main()

