from __future__ import annotations

from pathlib import Path

from code_tools.tools.code_analyzer import CodeAnalyzer
from code_tools.tools.code_generator import CodeGenerator
from code_tools.tools.indent_checker import check_file
from code_tools.tools.method_analyzer import analyze_file, get_summary


def test_code_analyzer_reports_syntax_errors_as_issues(tmp_path: Path) -> None:
    source = tmp_path / "broken.py"
    source.write_text("def broken(:\n    pass\n", encoding="utf-8")

    result = CodeAnalyzer().analyze_file(str(source))

    assert any(issue["type"] == "syntax_error" for issue in result.issues)


def test_indent_checker_accepts_multiline_headers_and_inline_comments(tmp_path: Path) -> None:
    source = tmp_path / "valid.py"
    source.write_text(
        "def valid(\n    value: int,\n):\n    if value:  # valid inline comment\n        return value\n",
        encoding="utf-8",
    )

    errors = check_file(str(source))

    assert not [error for error in errors if error["type"] == "missing_colon"]


def test_method_analyzer_does_not_treat_method_order_as_runtime_init_order(tmp_path: Path) -> None:
    source = tmp_path / "ordered.py"
    source.write_text(
        "class Example:\n"
        "    def read(self):\n"
        "        return self.value\n\n"
        "    def __init__(self):\n"
        "        self.value = 1\n",
        encoding="utf-8",
    )

    summary = get_summary(analyze_file(str(source)))

    assert summary["issues"]["attribute_before_init"] == []


def test_generated_cli_preserves_falsey_defaults_and_quoted_help() -> None:
    generated = CodeGenerator().generate_cli(
        "demo",
        arguments=[
            {
                "name": "count",
                "type": "int",
                "default": 0,
                "help": 'Set the "count" value',
            }
        ],
    )

    compile(generated, "<generated-cli>", "exec")
    assert "default=0" in generated


def test_generated_function_class_and_method_preserve_falsey_defaults() -> None:
    generator = CodeGenerator()
    params = [
        {"name": "count", "type": "int", "default": 0},
        {"name": "enabled", "type": "bool", "default": False},
        {"name": "label", "type": "str", "default": ""},
    ]

    function = generator.generate_function("sample", params=params)
    generated_class = generator.generate_class("Sample", init_params=params)
    method = generator.generate_method("sample", params=params)

    compile(function, "<generated-function>", "exec")
    compile(generated_class, "<generated-class>", "exec")
    compile(f"class Holder:\n{method}", "<generated-method>", "exec")
    for generated in (function, generated_class, method):
        assert "count: int = 0" in generated
        assert "enabled: bool = False" in generated
        assert "label: str = ''" in generated
