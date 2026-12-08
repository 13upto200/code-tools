from __future__ import annotations

import re
try:
    import tomllib
except ModuleNotFoundError:  # Python 3.10
    import tomli as tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_readme_navigation_anchors_match() -> None:
    readme_en = (ROOT / "README.md").read_text(encoding="utf-8")
    readme_de = (ROOT / "README_de.md").read_text(encoding="utf-8")

    # Extract Quick Navigation links from English README
    nav_match_en = re.search(r"## Quick Navigation\s*\n(.*?)(?=\n---|\n<a id=)", readme_en, re.DOTALL)
    assert nav_match_en is not None
    nav_links_en = re.findall(r"\[([^\]]+)\]\(#([^\)]+)\)", nav_match_en.group(1))
    assert len(nav_links_en) >= 15

    for label, target_id in nav_links_en:
        anchor_pattern = f'<a id="{target_id}"></a>'
        assert anchor_pattern in readme_en, f"Missing anchor {anchor_pattern} in README.md for {label}"
        assert anchor_pattern in readme_de, f"Missing anchor {anchor_pattern} in README_de.md for {label}"


def test_mermaid_diagrams_are_syntax_compliant() -> None:
    for filename in ["README.md", "README_de.md"]:
        content = (ROOT / filename).read_text(encoding="utf-8")
        blocks = re.findall(r"```mermaid\s*\n(.*?)\n```", content, re.DOTALL)
        assert len(blocks) >= 2, f"Expected at least 2 Mermaid diagrams in {filename}"

        for block in blocks:
            # Semicolon check in sequence diagrams (no statement-terminating semicolons)
            if "sequenceDiagram" in block:
                for line in block.splitlines():
                    clean_line = line.strip()
                    if clean_line.startswith("autonumber") or clean_line.startswith("actor") or clean_line.startswith("participant"):
                        continue
                    if "->>" in clean_line or "-->>" in clean_line or "-> " in clean_line:
                        # Message line should not end with semicolon
                        assert not clean_line.endswith(";"), f"Sequence message ends with semicolon: {clean_line}"
                        # In-message semicolons should be avoided unless entity
                        msg_part = clean_line.split(":", 1)[-1] if ":" in clean_line else clean_line
                        assert ";" not in msg_part, f"Sequence message contains semicolon: {clean_line}"


def test_sbom_and_third_party_licenses_complete() -> None:
    sbom_path = ROOT / "THIRD_PARTY_LICENSES.md"
    assert sbom_path.is_file()

    content = sbom_path.read_text(encoding="utf-8")
    assert "Software Bill of Materials (SBOM)" in content
    assert "Level 1 Compliant" in content
    assert "RunAsInvoker" in content
    assert "Zero-Copyleft Contagion" in content
    assert "INV-LOCAL-01" in content
    assert "PSF-2.0" in content


def test_statutory_disclaimer_bgb_521_present() -> None:
    readme_en = (ROOT / "README.md").read_text(encoding="utf-8")
    readme_de = (ROOT / "README_de.md").read_text(encoding="utf-8")

    assert "§ 521 BGB" in readme_en
    assert "Gefälligkeitsrecht" in readme_en
    assert "§ 521 BGB" in readme_de
    assert "Gefälligkeitsrecht" in readme_de


def test_llms_txt_structure() -> None:
    llms_path = ROOT / "llms.txt"
    assert llms_path.is_file()
    content = llms_path.read_text(encoding="utf-8")

    assert "code-tools" in content
    assert "pycutter" in content
    assert "python-cli-editor" in content
    assert "import-organizer" in content
    assert "import-diagnose" in content
    assert "code-analyzer" in content
    assert "method-analyzer" in content
    assert "indent-checker" in content
    assert "code-generator" in content


def test_pyproject_includes_third_party_licenses_in_license_files() -> None:
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    license_files = pyproject["project"].get("license-files", [])
    assert "THIRD_PARTY_LICENSES.md" in license_files


def test_visual_assets_and_banners_complete() -> None:
    svg_path = ROOT / 'assets' / 'banner.svg'
    png_path = ROOT / 'assets' / 'banner.png'

    assert svg_path.is_file(), 'assets/banner.svg missing'
    assert png_path.is_file(), 'assets/banner.png missing'
    assert png_path.stat().st_size > 50_000, 'assets/banner.png file is suspiciously small'

    svg_text = svg_path.read_text(encoding='utf-8')
    assert '<svg' in svg_text and '</svg>' in svg_text
    assert 'code-tools' in svg_text

    readme_en = (ROOT / 'README.md').read_text(encoding='utf-8')
    readme_de = (ROOT / 'README_de.md').read_text(encoding='utf-8')

    assert 'assets/banner.png' in readme_en or 'assets/banner.svg' in readme_en
    assert 'assets/banner.png' in readme_de or 'assets/banner.svg' in readme_de
