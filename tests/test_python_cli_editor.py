from __future__ import annotations

import os
import stat
import subprocess
import sys
from pathlib import Path

import pytest

from code_tools.tools.python_cli_editor import (
    PythonAnalyzer,
    cleanup_files,
    create_edit_file,
    delete_element,
    merge_edit_file,
)


ROOT = Path(__file__).resolve().parents[1]


def run_editor(*args: str) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT)
    env["PYTHONIOENCODING"] = "utf-8"
    return subprocess.run(
        [sys.executable, "-m", "code_tools.cli", "python-cli-editor", *args],
        cwd=ROOT,
        env=env,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )


def test_merge_resolves_current_structure_instead_of_stale_marker_lines(tmp_path: Path) -> None:
    source = tmp_path / "sample.py"
    original = 'def first():\n    return "old"\n\ndef second():\n    return 2\n'
    source.write_text(original, encoding="utf-8")

    analyzer = PythonAnalyzer(str(source))
    assert analyzer.parse()
    edit_path = source.with_suffix(".edit.py")
    assert create_edit_file(analyzer, ["first"], edit_path)
    edit_path.write_text(
        edit_path.read_text(encoding="utf-8").replace('return "old"', 'return "new"'),
        encoding="utf-8",
    )

    # Simulate concurrent source drift after the edit file was generated.
    source.write_text("prefix = True\n\n" + original, encoding="utf-8")
    test_path = merge_edit_file(source, edit_path, test=True)

    assert test_path is not None
    merged = test_path.read_text(encoding="utf-8")
    assert merged.startswith("prefix = True")
    assert merged.count("def first") == 1
    assert 'return "new"' in merged
    assert "def second" in merged


def test_merge_does_not_rewrite_unrelated_emoji_by_default(tmp_path: Path) -> None:
    source = tmp_path / "sample.py"
    source.write_text('def first():\n    return "✅"\n', encoding="utf-8")
    analyzer = PythonAnalyzer(str(source))
    assert analyzer.parse()
    edit_path = source.with_suffix(".edit.py")
    assert create_edit_file(analyzer, ["first"], edit_path)

    assert merge_edit_file(source, edit_path, save=True) == source
    assert "✅" in source.read_text(encoding="utf-8")


def test_cleanup_removes_only_the_exact_generated_test_file(tmp_path: Path) -> None:
    source = tmp_path / "sample.py"
    generated = source.with_suffix(".test.py")
    unrelated = tmp_path / "sample.test_helper.py"
    source.write_text("x = 1\n", encoding="utf-8")
    generated.write_text("generated\n", encoding="utf-8")
    unrelated.write_text("unrelated\n", encoding="utf-8")

    removed = cleanup_files(source)

    assert removed == [generated]
    assert not generated.exists()
    assert unrelated.exists()


def test_missing_structural_target_fails_without_falling_back_to_file_end(tmp_path: Path) -> None:
    source = tmp_path / "sample.py"
    source.write_text("x = 1\n", encoding="utf-8")

    result = run_editor(str(source), "--add", "y = 2", "--before", "Missing", "--save")

    assert result.returncode != 0
    assert source.read_text(encoding="utf-8") == "x = 1\n"


def test_no_backup_is_honored_for_explicit_save(tmp_path: Path) -> None:
    source = tmp_path / "sample.py"
    source.write_text("x = 1\n", encoding="utf-8")

    result = run_editor(
        str(source), "--change-line", "1", "--content", "x = 2", "--save", "--no-backup"
    )

    assert result.returncode == 0, result.stderr + result.stdout
    assert source.read_text(encoding="utf-8").strip() == "x = 2"
    assert list(tmp_path.glob("sample.backup_*.py")) == []


def test_test_mode_refuses_to_overwrite_an_existing_test_file(tmp_path: Path) -> None:
    source = tmp_path / "sample.py"
    test_file = source.with_suffix(".test.py")
    source.write_text("x = 1\n", encoding="utf-8")
    test_file.write_text("user owned\n", encoding="utf-8")

    result = run_editor(
        str(source), "--change-line", "1", "--content", "x = 2", "--test"
    )

    assert result.returncode != 0
    assert test_file.read_text(encoding="utf-8") == "user owned\n"


def test_deleting_a_decorated_function_removes_its_decorator_too(tmp_path: Path) -> None:
    source = tmp_path / "sample.py"
    source.write_text(
        "def deco(func):\n    return func\n\n@deco\ndef target():\n    return 1\n",
        encoding="utf-8",
    )

    test_path = delete_element(source, "target", test=True)

    assert test_path is not None
    result = test_path.read_text(encoding="utf-8")
    assert "@deco" not in result
    assert "def target" not in result


def test_merge_refuses_a_concurrent_change_inside_the_same_element(tmp_path: Path) -> None:
    source = tmp_path / "sample.py"
    source.write_text('def target():\n    return "base"\n', encoding="utf-8")
    analyzer = PythonAnalyzer(str(source))
    assert analyzer.parse()
    edit_path = source.with_suffix(".edit.py")
    assert create_edit_file(analyzer, ["target"], edit_path)
    edit_path.write_text(
        edit_path.read_text(encoding="utf-8").replace('return "base"', 'return "edited"'),
        encoding="utf-8",
    )
    source.write_text('def target():\n    return "concurrent"\n', encoding="utf-8")

    assert merge_edit_file(source, edit_path, test=True) is None
    assert 'return "concurrent"' in source.read_text(encoding="utf-8")
    assert not source.with_suffix(".test.py").exists()


def test_edit_mode_refuses_to_overwrite_an_existing_edit_file(tmp_path: Path) -> None:
    source = tmp_path / "sample.py"
    edit_path = source.with_suffix(".edit.py")
    source.write_text("def target():\n    return 1\n", encoding="utf-8")
    edit_path.write_text("user owned\n", encoding="utf-8")

    result = run_editor(str(source), "--edit", "target")

    assert result.returncode != 0
    assert edit_path.read_text(encoding="utf-8") == "user owned\n"


def test_at_start_inserts_after_a_multiline_module_docstring(tmp_path: Path) -> None:
    source = tmp_path / "sample.py"
    source.write_text('"""First line.\n\nSecond line.\n"""\nVALUE = 1\n', encoding="utf-8")

    result = run_editor(str(source), "--add", "NEW = 2", "--at-start", "--test")

    assert result.returncode == 0, result.stderr + result.stdout
    generated = source.with_suffix(".test.py").read_text(encoding="utf-8")
    assert generated.startswith('"""First line.\n\nSecond line.\n"""\nNEW = 2\n')
    assert compile(generated, str(source), "exec")


def test_invalid_preview_returns_nonzero(tmp_path: Path) -> None:
    source = tmp_path / "sample.py"
    source.write_text("VALUE = 1\n", encoding="utf-8")

    result = run_editor(str(source), "--add", "if", "--at-end")

    assert result.returncode != 0


def test_change_line_preserves_crlf_line_endings(tmp_path: Path) -> None:
    source = tmp_path / "sample.py"
    source.write_bytes(b"VALUE = 1\r\nOTHER = 2\r\n")

    result = run_editor(
        str(source), "--change-line", "1", "--content", "VALUE = 3", "--save", "--no-backup"
    )

    assert result.returncode == 0, result.stderr + result.stdout
    assert source.read_bytes() == b"VALUE = 3\r\nOTHER = 2\r\n"


@pytest.mark.skipif(os.name != "posix", reason="POSIX executable bits are not meaningful here")
def test_structural_save_preserves_executable_mode(tmp_path: Path) -> None:
    source = tmp_path / "sample.py"
    source.write_text("VALUE = 1\n", encoding="utf-8")
    source.chmod(0o755)

    result = run_editor(
        str(source), "--change-line", "1", "--content", "VALUE = 2", "--save", "--no-backup"
    )

    assert result.returncode == 0, result.stderr + result.stdout
    assert stat.S_IMODE(source.stat().st_mode) == 0o755
