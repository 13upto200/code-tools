from __future__ import annotations

import ast
import os
import stat
import subprocess
import sys
from pathlib import Path

import pytest

from code_tools.tools.import_diagnose import ImportDiagnostics
from code_tools.tools.import_organizer import organize_imports
from code_tools.tools.pycutter import extract_python_components


ROOT = Path(__file__).resolve().parents[1]


def test_organizer_preserves_docstring_future_relative_and_nested_imports() -> None:
    source = '''"""Module docs."""
from __future__ import annotations

import zebra
from .helpers import value
import alpha
import zebra

def load_optional():
    import optional_dependency
    return optional_dependency
'''

    organized, stats = organize_imports(source)

    assert organized is not None
    compile(organized, "<organized>", "exec", ast.PyCF_ONLY_AST)
    assert organized.startswith('"""Module docs."""\nfrom __future__ import annotations')
    assert "from .helpers import value" in organized
    assert organized.count("import optional_dependency") == 1
    assert "def load_optional():\n    import optional_dependency" in organized
    assert organized.count("import zebra") == 1
    assert stats["duplicates_removed"] == 1


def test_circular_import_detection_includes_plain_import_statements(tmp_path: Path) -> None:
    (tmp_path / "alpha.py").write_text("import beta\nclass Alpha: pass\n", encoding="utf-8")
    (tmp_path / "beta.py").write_text("import alpha\nclass Beta: pass\n", encoding="utf-8")
    diagnostics = ImportDiagnostics(str(tmp_path), [("alpha", "Alpha")], json_output=True)

    diagnostics.detect_circular_imports()

    pairs = {
        frozenset((item["module_a"], item["module_b"]))
        for item in diagnostics.results["circular_imports"]
    }
    assert frozenset(("alpha", "beta")) in pairs


def test_failed_isolated_import_has_nonzero_child_exit_code(tmp_path: Path) -> None:
    (tmp_path / "sample.py").write_text("class Present: pass\n", encoding="utf-8")
    diagnostics = ImportDiagnostics(str(tmp_path), [("sample", "Missing")], json_output=True)

    success, exit_code, output = diagnostics.run_isolated_import("sample", "Missing")

    assert not success
    assert exit_code != 0
    assert "ImportError" in output


def test_explicit_file_wins_over_piped_stdin_for_import_organizer(tmp_path: Path) -> None:
    source = tmp_path / "sample.py"
    source.write_text("import zebra\nimport alpha\n", encoding="utf-8")
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT)
    env["PYTHONIOENCODING"] = "utf-8"

    result = subprocess.run(
        [sys.executable, "-m", "code_tools.cli", "import-organizer", str(source)],
        cwd=ROOT,
        env=env,
        input="import should_not_replace_file\n",
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )

    assert result.returncode == 0, result.stderr + result.stdout
    assert source.read_text(encoding="utf-8") == "import alpha\nimport zebra\n"


def test_pycutter_refuses_to_overwrite_an_existing_output(tmp_path: Path) -> None:
    source = tmp_path / "sample.py"
    output = tmp_path / "out"
    output.mkdir()
    owned = output / "Example.txt"
    source.write_text("class Example:\n    pass\n", encoding="utf-8")
    owned.write_text("user owned\n", encoding="utf-8")

    result = extract_python_components(str(source), str(output))

    assert "error" in result
    assert owned.read_text(encoding="utf-8") == "user owned\n"


def test_pycutter_cli_returns_nonzero_for_a_missing_source(tmp_path: Path) -> None:
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT)
    env["PYTHONIOENCODING"] = "utf-8"
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "code_tools.cli",
            "pycutter",
            str(tmp_path / "missing.py"),
            "--json",
        ],
        cwd=ROOT,
        env=env,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )

    assert result.returncode != 0


def test_import_organizer_analyze_mode_reports_invalid_syntax_cleanly(tmp_path: Path) -> None:
    source = tmp_path / "broken.py"
    source.write_text("def broken(:\n", encoding="utf-8")
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT)
    env["PYTHONIOENCODING"] = "utf-8"

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "code_tools.cli",
            "import-organizer",
            str(source),
            "--analyze",
        ],
        cwd=ROOT,
        env=env,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )

    assert result.returncode != 0
    assert "syntax" in result.stdout.lower()
    assert "Traceback" not in result.stderr


def test_organizer_does_not_move_a_delayed_top_level_import() -> None:
    source = "import zebra\nREADY = True\nimport delayed\n"

    organized, stats = organize_imports(source)

    assert organized == "import zebra\n\nREADY = True\nimport delayed\n"
    assert organized.index("READY = True") < organized.index("import delayed")
    assert stats["imports_found"] == 1


def test_organizer_preserves_crlf_line_endings() -> None:
    source = "import zebra\r\nimport alpha\r\nREADY = True\r\n"

    organized, _ = organize_imports(source)

    assert organized == "import alpha\r\nimport zebra\r\n\r\nREADY = True\r\n"
    assert "\n" not in organized.replace("\r\n", "")


def test_relative_package_cycle_is_detected(tmp_path: Path) -> None:
    package = tmp_path / "pkg"
    package.mkdir()
    (package / "__init__.py").write_text("", encoding="utf-8")
    (package / "alpha.py").write_text("from . import beta\n", encoding="utf-8")
    (package / "beta.py").write_text("from . import alpha\n", encoding="utf-8")
    diagnostics = ImportDiagnostics(str(tmp_path), [], json_output=True)

    diagnostics.detect_circular_imports()

    pairs = {
        frozenset((item["module_a"], item["module_b"]))
        for item in diagnostics.results["circular_imports"]
    }
    assert frozenset(("pkg.alpha", "pkg.beta")) in pairs


def test_isolated_import_success_cannot_be_spoofed_by_old_sentinel(tmp_path: Path) -> None:
    (tmp_path / "spoof.py").write_text(
        'print("SUCCESS")\nraise SystemExit(0)\n', encoding="utf-8"
    )
    diagnostics = ImportDiagnostics(str(tmp_path), [("spoof", None)], json_output=True)

    success, exit_code, output = diagnostics.run_isolated_import("spoof")

    assert not success
    assert exit_code == 0
    assert "SUCCESS" in output


def test_pycutter_includes_a_class_decorator_only_in_the_class_output(tmp_path: Path) -> None:
    source = tmp_path / "sample.py"
    output = tmp_path / "out"
    source.write_text(
        "def decorate(cls):\n    return cls\n\n@decorate\nclass Example:\n    pass\n",
        encoding="utf-8",
    )

    result = extract_python_components(str(source), str(output))

    assert "error" not in result
    assert (output / "Example.txt").read_text(encoding="utf-8").startswith(
        "@decorate\nclass Example:"
    )
    helper = (output / "Hilfsfunktionen.txt").read_text(encoding="utf-8")
    assert helper.count("@decorate") == 0


@pytest.mark.skipif(os.name != "posix", reason="POSIX executable bits are not meaningful here")
def test_import_organizer_save_preserves_executable_mode(tmp_path: Path) -> None:
    source = tmp_path / "sample.py"
    source.write_text("import zebra\nimport alpha\n", encoding="utf-8")
    source.chmod(0o755)
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT)
    result = subprocess.run(
        [sys.executable, "-m", "code_tools.cli", "import-organizer", str(source)],
        cwd=ROOT,
        env=env,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )

    assert result.returncode == 0, result.stderr + result.stdout
    assert stat.S_IMODE(source.stat().st_mode) == 0o755
