# Changelog

## Unreleased

- Public Release Preparation (`13upto200/code-tools`, 2026-12-08):
  - Package, module, and console scripts standardized as `code-tools` / `code_tools` with `code-tools-*` entrypoints.
  - Neutralized banner (`assets/banner.svg`, `assets/banner.png`), READMEs, SBOM, `SKILL.md`, `llms.txt`, and CI workflows for GitHub-hosted public runners.
  - Enabled GitHub Private Vulnerability Reporting in `SECURITY.md`.

- Discoverability & Visual Assets (2026-11-05):
  - Header-Banner & Vektor-Assets (`assets/banner.svg`, `assets/banner.png`): Responsives 1200x340 Header-Banner bilateral in `README.md` und `README_de.md` integriert.
  - Sprachumschalter & Badges: Zentrierter Sprachumschalter (`English · Deutsch`) an der Spitze beider READMEs, Badges für AST-Engine (`Python ast | Standard Library`) und Prüfstempel (`Verified 2026-11-05`) ergänzt.
  - Sequenzdiagramm für `pycutter`-Monolithen-Slicing: Linter-geprüftes Mermaid-Sequenzdiagramm (`sequenceDiagram` mit `autonumber` und 0 Semikolons) in beiden README-Dateien ergänzt.
  - Visueller Walkthrough erweitert: CLI-Beispiele für `python-cli-editor` (Base-Hash-geschützte AST-Mutationen) und `import-diagnose` (Subprozess-Zyklenprüfung) dokumentiert.
  - Automatisierte Asset-Vertragstests (`tests/test_metadata.py`): Hermetischer Test `test_visual_assets_and_banners_complete` zur Absicherung von Banner-Dateien, Mindestdateigröße (>50 KB), SVG-XML-Validität und bilateraler README-Einbettung.

- Repository-Hygiene & CI-Matrix-Härtung (2026-11-03):
  - CI-Matrix-Härtung (`.github/workflows/ci.yml`): Python 3.13 Matrix-Support auf Ubuntu und Windows ergänzt (`python-version: ["3.10", "3.11", "3.12", "3.13"]`), `workflow_dispatch`-Trigger und `git diff --check` Whitespace-/Merge-Marker-Hygiene-Gate integriert.
  - PEP 621 Metadaten (`pyproject.toml`): Classifier `Programming Language :: Python :: 3.13` und Projekt-URL `Documentation` ergänzt unter strikter Wahrung der PEP 639 Lizenzkonformität (`license = "MIT"`, 0 veraltete OSI-Trove-Classifier).
  - Multi-Agent & Lock-Defense (`.gitignore`): Sperrmuster `LOCK-CACHE*` sowie lokale Agenten-Arbeitsbereiche (`.gemini/`, `.antigravity/`, `.cursor/`, `.claude/`, `.copilot/`) gegen unabsichtliches Tracking gehärtet.
  - Vertragstest-Erweiterung (`tests/test_repository_hygiene.py`): Vertragstests (`test_license_and_pep639_strict_classifier_contract`, `test_zero_required_runtime_dependencies_contract`, `test_cli_console_scripts_support_help_flag`) implementiert.

- Discoverability (2026-09-19): Zweisprachige README-Architektur (`README.md`, `README_de.md`) mit 18-Punkte Schnellnavigation und synchronisierten HTML-Ankern (`<a id="..."></a>`).
- Badges & Discoverability: Shields.io-Badges für Version, Lizenz, Python 3.10+, 100% Test-Bestehensrate, CI-Matrix, Local-First, Zero-Egress, Level 1 SBOM, 48h Security SLA, Organisation `13upto200` und `llms.txt`.
- Mermaid-Diagramme: Duale, linter-geprüfte Diagramme für Systemarchitektur (`flowchart TD`) und Workflow-Lebenszyklus (`sequenceDiagram` mit `autonumber` und 0 Semikolons) unter strikter Einhaltung der Quoting-Regeln.
- Zielgruppen-Personas & High-Intent SEO: 4 Entwickler- und Agenten-Personas (`[PERSONA-01]` bis `[PERSONA-04]`) mit konkreten Suchanfragen für LLM-Agenten, CI/CD, Monolithen-Refactoring (`pycutter`) und Air-Gapped Labs.
- 10-Dimensionen-Vergleichsmatrix: Architekturvergleich gegen naive LLM-Textersetzung, traditionelle Linter, Black/isort und native AST-Skripte.
- Drittanbieter-SBOM (`THIRD_PARTY_LICENSES.md`): Level 1 konformes Software Bill of Materials mit 0 externen Laufzeit-Abhängigkeiten (100% Python Standard Library), `RunAsInvoker`-Sicherheitszertifizierung und Invarianten `INV-LOCAL-01` bis `INV-LOCAL-05`.
- Gesetzlicher Haftungshinweis: § 521 BGB Gefälligkeitsrecht in deutscher und englischer Dokumentation integriert.
- Automatisierte Metadaten-Vertragstests (`tests/test_metadata.py`): Tests für README-Navigationsanker, Mermaid-Diagrammsyntax, SBOM-Vollständigkeit, § 521 BGB, `llms.txt` und `pyproject.toml`-Lizenzen.

- CI-Matrix-Härtung: GitHub Actions Multi-OS Matrix (`.github/workflows/ci.yml`) für Python 3.10, 3.11 und 3.12 auf Ubuntu und Windows eingerichtet inkl. Syntaxvalidierung (`compileall`), CLI-Smoke-Check und `pytest -ra -v`.
- Stale-Workflow: `.github/workflows/stale.yml` für automatisierte Issue-/PR-Verwaltung integriert.
- PEP 621 Metadaten: `pyproject.toml` um standardisierte Classifiers, Projekt-URLs (Homepage, Repository, Issues, Changelog, Security) und optionale `test`/`dev`-Abhängigkeiten erweitert.
- `.gitignore`-Härtung: Sync-Konfliktmuster (`*-conflict-*`, `*.sync-temp-*`), Locks (`LOCK*`, `*.lock`) und Testabdeckungs-Artefakte (`.coverage`, `htmlcov/`) ergänzt.
- Vertragstest-Erweiterung: Automatisierte Vertragstests in `tests/test_repository_hygiene.py` für PEP 621-Metadaten, CI-Matrix-Abdeckung und CLI-Entrypoint-Auflösung implementiert.

- Fixed structural-edit merges so stale marker line numbers cannot replace the
  wrong source range; missing/changed targets now fail closed.
- Disabled implicit encoding/emoji rewrites, honored `--no-backup`, added unique
  atomic saves and refused collisions for test/extraction outputs.
- Restricted cleanup to the exact generated test file and included decorators
  in structural delete/edit ranges.
- Reworked import organization to preserve module docstrings, future/relative
  imports and scoped imports; duplicate statistics now reflect the input.
- Fixed runtime import diagnostics to validate targets, propagate child import
  failures and detect ordinary `import` circular edges.
- Fixed headless stdin routing, analyzer syntax-error reporting, multiline
  indentation checks and falsey generated CLI defaults.
- Added focused regression coverage and security/release-gate documentation.
- Modernized SPDX license metadata and included provenance/help/release documents
  in the source distribution manifest.
- Added base-hash conflict detection and exclusive edit-file creation, preserved
  source line endings and executable modes, and placed `--at-start` additions
  after complete module docstrings/import headers.
- Limited import sorting to the contiguous header, hardened subprocess success
  sentinels and relative-cycle analysis, preserved falsey generator defaults,
  and retained decorators in pycutter class extraction.
- Hardened `.gitignore` for local secret, credential, database and generated backup artifacts.

## 0.1.0 - 2026-06-19

- Initial standalone Python CLI tools package with dispatcher CLI, package metadata, README/README_de, and `SKILL.md`.
- Preserved original help texts in `docs/upstream-help/`.
- Added smoke tests for package import, CLI listing, analyzer API, and pycutter dispatch.
