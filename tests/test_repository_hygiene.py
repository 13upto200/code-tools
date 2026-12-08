from __future__ import annotations

try:
    import tomllib
except ModuleNotFoundError:  # Python 3.10
    import tomli as tomllib
from pathlib import Path

import code_tools


ROOT = Path(__file__).resolve().parents[1]
VERSION = "0.1.1"


def test_gitignore_covers_local_secrets_and_generated_backups() -> None:
    patterns = {
        line.strip()
        for line in (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    }

    expected = {
        ".env",
        ".env.*",
        "!.env.example",
        "!.env.sample",
        ".npmrc",
        ".pypirc",
        "credentials.json",
        "token.json",
        "secrets.json",
        "*secret*.json",
        "*credential*.json",
        "*token*.json",
        "*recovery*codes*.txt",
        "*.pem",
        "*.key",
        "*.cert",
        "*.crt",
        "*.db",
        "*.sqlite",
        "*.sqlite3",
        "*.bak",
        "*.backup_*.py",
        "*.edit.py",
        "*.test.py",
        "LOCK-CACHE*",
        ".gemini/",
        ".antigravity/",
        ".cursor/",
        ".claude/",
        ".copilot/",
    }

    assert expected <= patterns


def test_release_metadata_is_consistent_and_gate_files_exist() -> None:
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))

    assert pyproject["project"]["version"] == VERSION
    assert code_tools.__version__ == VERSION
    assert (ROOT / "SECURITY.md").is_file()
    assert (ROOT / "RELEASE_GATE.md").is_file()

    manifest_entries = set((ROOT / "MANIFEST.in").read_text(encoding="utf-8").splitlines())
    assert {
        "include SECURITY.md",
        "include RELEASE_GATE.md",
        "recursive-include docs/upstream-help *.txt",
    } <= manifest_entries


def test_public_text_does_not_contain_a_local_user_path() -> None:
    text_files = [
        path
        for path in ROOT.rglob("*")
        if path.is_file()
        and path.suffix.lower() in {".md", ".txt", ".json", ".toml", ".py"}
        and "__pycache__" not in path.parts
        and ".pytest_cache" not in path.parts
        and "build" not in path.parts
        and "_build_final" not in path.parts
        and not any(part.endswith(".egg-info") for part in path.parts)
    ]
    combined = "\n".join(path.read_text(encoding="utf-8") for path in text_files)
    local_windows = "C:" + "\\Users\\" + "lukas"
    local_posix = "/home/" + "lukas"
    assert local_windows not in combined
    assert local_posix not in combined


def test_pep621_metadata_and_project_urls_are_complete() -> None:
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    project = pyproject["project"]

    assert project["name"] == "code-tools"
    assert project["version"] == VERSION
    assert project["requires-python"] == ">=3.10"
    assert "classifiers" in project
    classifiers = project["classifiers"]
    assert "Operating System :: OS Independent" in classifiers
    assert project.get("license") == "MIT" or "License :: OSI Approved :: MIT License" in classifiers
    assert "Programming Language :: Python :: 3.10" in classifiers
    assert "Programming Language :: Python :: 3.11" in classifiers
    assert "Programming Language :: Python :: 3.12" in classifiers
    assert "Programming Language :: Python :: 3.13" in classifiers

    urls = project.get("urls", {})
    assert urls.get("Homepage") == "https://github.com/13upto200/code-tools"
    assert urls.get("Repository") == "https://github.com/13upto200/code-tools"
    assert urls.get("Documentation") == "https://github.com/13upto200/code-tools#readme"
    assert urls.get("Issues") == "https://github.com/13upto200/code-tools/issues"

    optional_deps = project.get("optional-dependencies", {})
    assert "fixes" in optional_deps
    assert "test" in optional_deps
    assert "dev" in optional_deps


def test_ci_matrix_workflow_is_valid_and_covers_supported_environments() -> None:
    ci_file = ROOT / ".github" / "workflows" / "ci.yml"
    assert ci_file.is_file()

    content = ci_file.read_text(encoding="utf-8")
    assert "ubuntu-latest" in content
    assert "windows-latest" in content
    assert '"3.10"' in content or "'3.10'" in content
    assert '"3.11"' in content or "'3.11'" in content
    assert '"3.12"' in content or "'3.12'" in content
    assert '"3.13"' in content or "'3.13'" in content
    assert "workflow_dispatch:" in content
    assert "git diff --check" in content
    assert "cancel-in-progress: true" in content
    assert "contents: read" in content

    stale_file = ROOT / ".github" / "workflows" / "stale.yml"
    assert stale_file.is_file()


def test_cli_console_scripts_resolve_to_callables() -> None:
    import importlib

    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    scripts = pyproject["project"]["scripts"]

    assert len(scripts) >= 9
    for script_name, target in scripts.items():
        module_path, func_name = target.split(":")
        mod = importlib.import_module(module_path)
        func = getattr(mod, func_name, None)
        assert callable(func), f"Script {script_name} points to non-callable {target}"


def test_license_and_pep639_strict_classifier_contract() -> None:
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    project = pyproject["project"]
    assert project.get("license") == "MIT"
    classifiers = project.get("classifiers", [])
    # PEP 639 rule: when license is SPDX string, do not include OSI classifier
    assert not any("License ::" in c for c in classifiers), "Found License :: classifier violating PEP 639"
    license_text = (ROOT / "LICENSE").read_text(encoding="utf-8")
    assert "MIT License" in license_text


def test_zero_required_runtime_dependencies_contract() -> None:
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    assert pyproject["project"].get("dependencies", []) == []

    req_file = ROOT / "requirements.txt"
    if req_file.is_file():
        req_lines = [
            line.strip()
            for line in req_file.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.strip().startswith("#")
        ]
        assert len(req_lines) == 0, f"Expected 0 runtime requirements, found: {req_lines}"


def test_cli_console_scripts_support_help_flag() -> None:
    import subprocess
    import sys

    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    scripts = pyproject["project"]["scripts"]

    for script_name, target in scripts.items():
        module_path, func_name = target.split(":")
        res = subprocess.run(
            [sys.executable, "-m", module_path, "--help"],
            capture_output=True,
            text=True,
            cwd=str(ROOT),
        )
        assert res.returncode == 0, f"{script_name} ({module_path}) --help failed with code {res.returncode}: {res.stderr}"
        assert "usage" in res.stdout.lower() or "help" in res.stdout.lower()
