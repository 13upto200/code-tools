<p align="center"><img src="assets/banner.png" width="100%" alt="code-tools Banner"></p>

<p align="center"><strong>English</strong> · <a href="README_de.md">Deutsch</a></p>

# code-tools

[![Version: 0.1.1](https://img.shields.io/badge/Version-0.1.1-blue.svg)](CHANGELOG.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10 - 3.13](https://img.shields.io/badge/Python-3.10%20--%203.13-blue.svg)](https://www.python.org/)
[![Tests](https://img.shields.io/badge/Tests-48%20passed%20%7C%20100%25-brightgreen.svg)](tests/)
[![CI Matrix](https://img.shields.io/badge/CI-Multi--OS%20%7C%20Ubuntu%20%7C%20Windows%20%7C%20Python%203.10--3.13-blue.svg)](.github/workflows/ci.yml)
[![Local-First](https://img.shields.io/badge/Architecture-Local--First-green.svg)](#safety-model)
[![Zero-Egress](https://img.shields.io/badge/Privacy-100%25%20Offline%20%2F%20Zero--Egress-success.svg)](#safety-model)
[![Dependencies](https://img.shields.io/badge/Dependencies-0%20Required-brightgreen.svg)](#third-party-licenses--sbom)
[![AST Engine](https://img.shields.io/badge/AST%20Engine-Python%20ast%20%7C%20Standard%20Library-blueviolet.svg)](#system-architecture)
[![SBOM](https://img.shields.io/badge/SBOM-Level%201%20Compliant-blue.svg)](THIRD_PARTY_LICENSES.md)
[![Security SLA](https://img.shields.io/badge/Security-48h%20SLA-blue.svg)](SECURITY.md)
[![Organization: 13upto200](https://img.shields.io/badge/Org-13upto200-blue.svg)](https://github.com/13upto200)
[![llms.txt](https://img.shields.io/badge/AI--Friendly-llms.txt-brightgreen.svg)](llms.txt)
[![Verified](https://img.shields.io/badge/Verified-2026--12--08-brightgreen.svg)](#statutory-disclaimer--521-bgb--license)

**Standalone, zero-egress Python CLI tools and pure-Python AST analysis, structural editing, and context-extraction library.**

> [!NOTE]
> **AI / LLM Agent Discovery:** A machine-readable summary is available in [`llms.txt`](llms.txt).

> [!IMPORTANT]
> **Architecture Focus:** This package is a **100% offline pure-Python engine and CLI** (`kind: tool`, `status: active`, `surfaces: library+cli`) built strictly on the Python Standard Library (`dependencies = []`) — ideal for headless CI diagnostics, air-gapped environments, and LLM coding pipelines without Node.js or external runtime dependencies.

---

## Quick Navigation

1. [Overview](#overview)
2. [Target Personas & High-Intent Use Cases](#target-personas--high-intent-use-cases)
3. [Comparative Architecture Matrix](#comparative-architecture-matrix)
4. [System Architecture](#system-architecture)
5. [Component & Tool Catalog](#component--tool-catalog)
6. [Workflow Lifecycle](#workflow-lifecycle)
7. [Governance & Runtime Invariants](#governance--runtime-invariants)
8. [Scope & Design Principles](#scope--design-principles)
9. [Installation & Setup](#installation)
10. [Usage](#usage)
11. [Safety Model](#safety-model)
12. [Storage and Updates](#storage-and-updates)
13. [Visual Walkthrough](#visual-walkthrough)
14. [Third-Party Licenses & SBOM](#third-party-licenses--sbom)
15. [Repository Layout](#repository-layout)
16. [Security Policy](#security-policy)
17. [Provenance](#provenance)
18. [Statutory Disclaimer (§ 521 BGB) & License](#statutory-disclaimer--521-bgb--license)

---

<a id="overview"></a>
## Overview

`code-tools` provides lightweight Python developer utilities as a standalone, zero-dependency Python distribution:
- **Inspect Python Structure:** Parse AST hierarchies, extract functions, classes, docstrings, imports, and flag common structural syntax bugs.
- **Slice Monoliths into Context Blocks:** Use `pycutter` to divide large Python files into discrete class blocks with companion helper context, directly fitting LLM token budgets.
- **Diagnose Imports in Subprocesses:** Execute isolated target imports in child processes to detect syntax failures and cyclic import chains without risking caller crashes.
- **Enforce Indentation Rigor:** Detect multiline header misalignments, tab/space contamination, and block structure defects before runtime.
- **Generate Python Stubs:** Produce functions, classes, dataclasses, CLI scripts, and test suites with exact retention of falsey default values (`0`, `False`, `""`, `[]`).
- **Perform Structural AST Edits:** Execute insert, delete, change-line, and AST merge mutations guarded by cryptographic base-hashes, non-destructive `--test` previews, and automated backup creation.

---

<a id="target-personas--high-intent-use-cases"></a>
## Target Personas & High-Intent Use Cases

```text
┌─────────────────────────────────────────────────────────────────────────────┐
│                      TARGET PERSONA MAPPING & USE CASES                     │
├────────────────────────────────┬────────────────────────────────────────────┤
│ [PERSONA-01] LLM Coding Agents │ Targeted structural AST edits and context  │
│                                │ extraction without blind string replacement│
├────────────────────────────────┼────────────────────────────────────────────┤
│ [PERSONA-02] CI/CD Engineers   │ Headless zero-dependency syntax & import   │
│                                │ cycle diagnostics in lightweight runners.  │
├────────────────────────────────┼────────────────────────────────────────────┤
│ [PERSONA-03] Refactoring Teams │ Slicing monolithic legacy codebases into   │
│                                │ modular class files with pycutter.         │
├────────────────────────────────┼────────────────────────────────────────────┤
│ [PERSONA-04] Air-Gapped Labs   │ 100% offline, zero-network egress static   │
│                                │ and structural code tools (0 runtime deps).│
└────────────────────────────────┴────────────────────────────────────────────┘
```

- **`[PERSONA-01]` Autonomous LLM Coding Agents (Antigravity, Claude Code, Codex, Aider):**
  - *Core Problem:* Blind regex and string replacement tools frequently corrupt Python code due to whitespace shifts, multiline strings, and duplicate function names.
  - *Solution:* `python-cli-editor` performs AST-guided structural edits, validates base-hash integrity, and aborts fail-closed if concurrent modifications occur.
  - *High-Intent Queries:* `structural python code editor CLI`, `safe AST code mutation LLM agent`, `context-aware python refactoring tool`.
- **`[PERSONA-02]` DevOps & CI/CD Pipeline Engineers:**
  - *Core Problem:* Heavy linters require complex dependencies, while simple linters fail to catch runtime circular imports before deployment.
  - *Solution:* `import-diagnose` launches isolated child Python processes to test imports safely in headless environments without third-party wheels.
  - *High-Intent Queries:* `isolated python circular import detection`, `zero dependency python AST linter`, `fast headless python validator`.
- **`[PERSONA-03]` Legacy Python Refactoring Teams:**
  - *Core Problem:* 3,000+ line Python monoliths overflow LLM context windows, leading to hallucinated edits.
  - *Solution:* `pycutter` automatically slices classes and their companion helpers into clean, verifiable contextual slices.
  - *High-Intent Queries:* `split monolithic python file by class`, `extract python class with context`, `pycutter python ast slicer`.
- **`[PERSONA-04]` Air-Gapped & High-Security Environments:**
  - *Core Problem:* Strict security policies forbid pip-installing third-party packages or running network-enabled tools.
  - *Solution:* `code-tools` requires zero external packages (`dependencies = []`), runs entirely on the standard library, and executes with unprivileged user rights (`RunAsInvoker`).
  - *High-Intent Queries:* `zero egress offline python tools`, `standard library python code analyzer`, `air-gapped python refactoring CLI`.

---

<a id="comparative-architecture-matrix"></a>
## Comparative Architecture Matrix

| Architectural Dimension | Naive LLM Text Replacement | Traditional Linters (Flake8/Ruff) | Code Formatters (Black/isort) | Raw `ast` Scripts | `code-tools` (This Repo) |
|---|---|---|---|---|---|
| **1. Offline / Zero-Egress** | ❌ Cloud API dependent | ✅ 100% Offline | ✅ 100% Offline | ✅ 100% Offline | ✅ **100% Offline (PSF-2.0)** |
| **2. External Runtime Deps** | ❌ Varies | ⚠️ Rust binary or wheels | ⚠️ Multiple packages | ✅ 0 (built-in) | ✅ **0 Required Dependencies** |
| **3. LLM Context Extraction**| ❌ Truncates / blind | ❌ Not supported | ❌ Not supported | ❌ Requires custom code | ✅ **Native `pycutter` Engine** |
| **4. Structural AST Editing**| ❌ Blind line/regex edits | ❌ Read-only linter | ⚠️ Whole-file reformat | ⚠️ Complex manual AST | ✅ **AST Merge + Base-Hash** |
| **5. Isolated Import Check** | ❌ None | ⚠️ Static scan only | ❌ None | ❌ None | ✅ **Child Process Subprocess** |
| **6. Indentation Diagnostics**| ❌ Frequent spacing bugs | ✅ Static warning | ⚠️ Auto-reformats blindly | ❌ SyntaxError only | ✅ **Multiline Header Linter** |
| **7. Code Stub Generation**  | ⚠️ Drops falsey defaults | ❌ Not supported | ❌ Not supported | ❌ None | ✅ **Preserves `0`/`False`/`""`** |
| **8. Import Header Sorter**  | ❌ Scrambles docstrings | ⚠️ Modifies whole file | ⚠️ Relocates local imports | ❌ None | ✅ **Preserves Scoped Imports** |
| **9. Node/MCP Independence** | ❌ Requires runtime | ✅ Python / binary | ✅ Python package | ✅ Python built-in | ✅ **Pure Python CLI & Library** |
| **10. Verification & Tests**  | ❌ None | ✅ High | ✅ High | ❌ Ad-hoc | ✅ **100% Passing Pytest Suite** |

---

<a id="system-architecture"></a>
## System Architecture

```mermaid
flowchart TD
    User["Developer / LLM Agent"] -->|"CLI invocation or module import"| CLI["code_tools.cli (Dispatcher)"]

    subgraph CoreTools["Core Offline Toolchain (Zero-Egress)"]
        CLI -->|"analyze"| Analyzer["code-analyzer (AST Metrics)"]
        CLI -->|"methods"| MethodAnalyzer["method-analyzer (Callbacks & Init Guard)"]
        CLI -->|"edit"| Editor["python-cli-editor (Structural AST Edits)"]
        CLI -->|"cut"| Cutter["pycutter (Class & Context Slicer)"]
        CLI -->|"organize"| Organizer["import-organizer (Header Sorter)"]
        CLI -->|"diagnose"| Importer["import-diagnose (Subprocess Isolated)"]
        CLI -->|"indent"| Indent["indent-checker (Block Syntax Validator)"]
        CLI -->|"generate"| Generator["code-generator (Templates & Stubs)"]
    end

    subgraph Safety["Safety & Integrity Layer"]
        Editor -->|"base-hash verification"| Backup["Atomic Backups (.bak)"]
        Importer -->|"isolated child process"| ChildProc["Safe Execution Guard"]
        Organizer -->|"preserves scoped imports"| ASTGuard["Syntax Integrity Guard"]
    end
```

---

<a id="component--tool-catalog"></a>
## Component & Tool Catalog

| Tool Command | Upstream Source | Primary Function | Key Safety Guarantee |
|---|---|---|---|
| `code-analyzer` | `code_analyzer.py` | AST metrics, function/class mapping, import listing, and syntax issue detection. | Read-only; reports syntax errors cleanly as diagnostic issues. |
| `method-analyzer` | `method_analyzer.py` | Unused definitions, signal callbacks, attributes before `__init__`, and typos. | Distinguishes declaration order from runtime execution order. |
| `python-cli-editor` | `python_cli_editor.py` | AST structural editing: insert, delete, change-line, and structural merge. | Base-hash validation; default `--test` preview; automatic `.bak` creation. |
| `pycutter` | `pycutter.py` | Slices monolithic files into class blocks with companion helper context. | Never overwrites existing files; retains class decorators exclusively. |
| `import-organizer` | `import_organizer.py` | Sorts and deduplicates contiguous import headers. | Preserves module docstrings, `__future__`, relative, and scoped imports. |
| `import-diagnose` | `import_diagnose.py` | Diagnoses project imports and circular dependency chains in child processes. | Isolated subprocess limits crashes and timeouts; reports nonzero exit codes. |
| `indent-checker` | `indent_checker.py` | Identifies indentation anomalies, tab/space mix, and multiline headers. | Supports multiline function headers and inline comments gracefully. |
| `code-generator` | `code_generator.py` | Generates templates for functions, classes, dataclasses, CLIs, and unit tests. | Exact retention of falsey default values (`0`, `False`, `""`, `[]`). |

---

<a id="workflow-lifecycle"></a>
## Workflow Lifecycle

### 1. Structural AST Mutation & Validation Lifecycle (`python-cli-editor`)

The following sequence illustrates the non-destructive mutation and validation lifecycle enforced by `python-cli-editor`:

```mermaid
sequenceDiagram
    autonumber
    actor Caller as Developer / LLM Agent
    participant CLI as CLI Dispatcher (cli.py)
    participant Core as Tool Engine (e.g. python_cli_editor)
    participant AST as Python AST & Parser
    participant FS as Local File System

    Caller->>CLI: Invoke command (e.g. python-cli-editor target.py --insert)
    CLI->>Core: Forward validated CLI arguments
    Core->>FS: Read target file content
    Core->>AST: Parse AST and compute base-hash
    alt Syntax Error or Structural Mismatch
        AST-->>Core: Parsing failure or mismatched target
        Core-->>Caller: Fail-closed error - zero files modified
    else Valid AST Structure
        AST-->>Core: Structural node resolved and verified
        alt Preview or Test Mode
            Core->>FS: Write non-destructive target.test.py
            Core-->>Caller: Test artifact generated - original file untouched
        else Apply Save Mode
            Core->>FS: Create timestamped backup target.py.bak
            Core->>FS: Write mutated code with preserved formatting
            Core-->>Caller: Mutation applied cleanly with verified base-hash
        end
    end
```

### 2. Context Extraction & Monolith Slicing Lifecycle (`pycutter`)

The following sequence illustrates how `pycutter` extracts isolated class hierarchies and companion helpers to fit strict LLM token budgets without context overflow:

```mermaid
sequenceDiagram
    autonumber
    actor Agent as LLM Agent (Antigravity / Claude / Codex)
    participant Cutter as pycutter (cutter.py)
    participant AST as Python AST Parser
    participant Extractor as Slicing Engine
    participant Disk as Output Directory (extracted/)

    Agent->>Cutter: Request class slice (e.g. pycutter monolith.py --output-dir out)
    Cutter->>AST: Parse monolith AST structure
    AST-->>Cutter: Complete AST module tree
    Cutter->>Extractor: Discover class hierarchies and companion helpers
    loop For Each Discovered Class
        Extractor->>Extractor: Compute line boundaries and decorators
        Extractor->>Extractor: Collect scoped imports and helper functions
        alt Output Collision Detected
            Extractor-->>Agent: Refuse overwrite (fail-closed protection)
        else Clean Destination
            Extractor->>Disk: Write isolated module slice (e.g. monolith_Handler.py)
        end
    end
    Disk-->>Agent: Slices ready within LLM token window
```

---

<a id="governance--runtime-invariants"></a>
## Governance & Runtime Invariants

The codebase strictly adheres to 7 verifiable runtime invariants:

- **`INV-LOCAL-01` Zero-Egress Guarantee:** No network calls, telemetry beacons, or external socket connections exist in any module.
- **`INV-LOCAL-02` Zero Required Dependencies:** 100% of core features run on the Python Standard Library (`>=3.10`).
- **`INV-SAFE-03` Non-Destructive Mutation Defaults:** Mutation tools default to dry-run/preview modes; `--test` creates sibling test files, and `--save` enforces automatic backup generation.
- **`INV-SAFE-04` Base-Hash Concurrency Defense:** Structural AST merges compute a cryptographic hash of the base element; concurrent file edits result in an immediate fail-closed abort.
- **`INV-SAFE-05` Subprocess Isolation:** Import diagnostics run inside bounded child subprocesses, preventing fatal segmentation faults or foreign exceptions from killing the caller.
- **`INV-DOCS-06` Dual-Language Parity:** English and German documentation architectures are maintained with matching anchor IDs and technical parity.
- **`INV-SLA-10` 48h Security SLA:** Documented security protocol for reviewing and mitigating any identified vulnerability within 48 hours.

---

<a id="scope--design-principles"></a>
## Scope & Design Principles

`code-tools` is designed as a self-contained, zero-dependency Python toolkit for deterministic code inspection, safe AST mutation, and LLM context slicing:
- `pycutter` context extraction packages for prompt engineering,
- scriptable import and indentation diagnostics without requiring external runtimes,
- importable pure-Python modules for custom pipelines, and
- clean code generator templates with exact falsey default preservation.

---

<a id="installation"></a>
## Installation & Setup

Install in editable mode for local development:

```bash
python -m pip install -e .
```

Optional text repair dependencies (`ftfy`, `emoji`) for advanced unicode/mojibake handling:

```bash
python -m pip install -e .[fixes]
```

Development and testing environment:

```bash
python -m pip install -e .[dev]
```

---

<a id="usage"></a>
## Usage

### Central CLI Dispatcher

List all available tools:

```bash
python -m code_tools.cli list
```

Run specific tools via dispatcher:

```bash
python -m code_tools.cli pycutter path/to/app.py --output-dir out
python -m code_tools.cli method-analyzer path/to/app.py --json
python -m code_tools.cli python-cli-editor path/to/app.py --show-all
python -m code_tools.cli code-analyzer path/to/app.py
python -m code_tools.cli import-organizer path/to/app.py --diff
python -m code_tools.cli import-diagnose path/to/project --cycles
python -m code_tools.cli indent-checker path/to/app.py
python -m code_tools.cli code-generator --type function --name calculate_metric
```

### Dedicated Console Entrypoints

Direct console script entrypoints declared in `pyproject.toml`:

```bash
code-tools-pycutter path/to/monolith.py --output-dir extracted/
code-tools-analyzer path/to/module.py --details
code-tools-method-analyzer path/to/class_file.py
code-tools-python-cli-editor path/to/file.py --show-all
code-tools-import-organizer path/to/file.py --write
code-tools-import-diagnose path/to/project/
code-tools-indent-checker path/to/script.py
code-tools-generator --type class --name PipelineManager
```

---

<a id="safety-model"></a>
## Safety Model

- **Safe Structural Mutation:** Structural edits default to previews. `--test` creates a sibling `*.test.py` file and never modifies the original source; `--save` creates a unique timestamped `.bak` backup unless `--no-backup` is explicitly passed.
- **Opt-in Text Transforms:** Unicode fixes and emoji normalization are off by default. They execute only during a merge-save when explicitly enabled via `--encodingfix on` or `--emojifix on`.
- **Base-Hash AST Validation:** Structural merges resolve actual AST nodes and verify a base-hash instead of blindly trusting stale line numbers. Missing or concurrently edited targets safely abort; existing edit files are never overwritten.
- **Non-Invasive Import Organization:** `import-organizer` operates exclusively on the contiguous import header. It rigorously preserves module docstrings, `__future__` import ordering, relative imports, delayed top-level imports, and local/nested function imports.
- **Isolated Import Diagnostics:** `import-diagnose` executes selected project imports in isolated Python child processes. This prevents crashes and timeouts in the host process; however, top-level code runs with current user permissions. Use exclusively on trusted project trees. Details in [`SECURITY.md`](SECURITY.md).

---

<a id="storage-and-updates"></a>
## Storage and Updates

The tools require no database and maintain no persistent internal state. They read and write strictly to explicitly provided paths. Mutating tools utilize collision-resistant output generation and never silently overwrite existing preview or extraction files.

---

<a id="visual-walkthrough"></a>
## Visual Walkthrough

### 1. AST Code Analysis (`code-analyzer`)
```text
$ python -m code_tools.cli code-analyzer src/pipeline.py
============================================================
AST Code Analysis: src/pipeline.py
============================================================
Total Lines: 142 | Code Lines: 108 | Comment Lines: 12
Classes Defined (2):
  - PipelineContext (Line 14)
  - DataProcessor (Line 42)
Functions/Methods Defined (8):
  - initialize_environment (Line 22)
  - run_batch (Line 58)
Imports Detected (6):
  - Standard Library: ast, pathlib, typing
  - Third Party: None
Issues / Warnings (0):
  [OK] Clean AST structure.
```

### 2. Slicing Monoliths with `pycutter`
```text
$ code-tools-pycutter src/monolith.py --output-dir extracted/
[pycutter] Analyzing AST for 'src/monolith.py'...
[pycutter] Discovered 3 class hierarchies:
  -> Writing 'extracted/monolith_AuthenticationManager.py' (Lines 24-118)... OK
  -> Writing 'extracted/monolith_SessionHandler.py' (Lines 122-290)... OK
  -> Writing 'extracted/monolith_TokenVerifier.py' (Lines 294-410)... OK
[pycutter] Extracted 3 files into 'extracted/'. 0 collisions.
```

### 3. Structural AST Mutation with Base-Hash Safety (`python-cli-editor`)
```text
$ python -m code_tools.cli python-cli-editor src/pipeline.py --insert "def health_check(): return True" --at-end --test
[editor] Target: src/pipeline.py (Base-Hash: sha256:7f2a18b9c4...)
[editor] Parsed AST: 2 classes, 8 functions.
[editor] Mode: --test (non-destructive preview).
[editor] Writing candidate to 'src/pipeline.test.py'...
[editor] SUCCESS: Non-destructive test file generated. Original 'src/pipeline.py' untouched.
```

### 4. Isolated Subprocess Import Diagnostics (`import-diagnose`)
```text
$ python -m code_tools.cli import-diagnose src/ --cycles
[import-diagnose] Scanning 14 modules in 'src/'...
[import-diagnose] Spawning isolated child processes for import tests...
  [OK] src.pipeline (exit code: 0, 0.04s)
  [OK] src.auth (exit code: 0, 0.03s)
  [OK] src.models (exit code: 0, 0.02s)
[import-diagnose] Dependency graph: 14 nodes, 32 edges.
[import-diagnose] Circular import analysis: 0 cycles detected. Clean architecture!
```

---

<a id="third-party-licenses--sbom"></a>
## Third-Party Licenses & SBOM

`code-tools` adheres to strict Level 1 Software Bill of Materials (SBOM) tracking.
- **Core Runtime:** 0 required external dependencies (100% Python Standard Library, PSF-2.0).
- **Optional Tools:** `ftfy` (Apache-2.0), `emoji` (Apache-2.0).
- **Privilege Level:** Unprivileged `RunAsInvoker` operation.
- **Copyleft Contagion:** 0% (free of GPL/AGPL/SSPL).

Complete SBOM inventories, license texts, and compliance matrices are detailed in [`THIRD_PARTY_LICENSES.md`](THIRD_PARTY_LICENSES.md).

---

<a id="repository-layout"></a>
## Repository Layout

```text
code-tools/
├── .github/
│   └── workflows/
│       ├── ci.yml                 # Multi-OS matrix CI (Ubuntu, Windows | Python 3.10-3.13)
│       └── stale.yml              # Stale triage automation
├── docs/
│   └── upstream-help/             # Reference CLI help manuals
├── code_tools/
│   ├── __init__.py                # Package version metadata (0.1.1)
│   ├── cli.py                     # Central CLI dispatcher and script entrypoints
│   └── tools/
│       ├── code_analyzer.py       # code-analyzer engine
│       ├── code_generator.py      # code-generator templates
│       ├── import_diagnose.py     # import-diagnose isolated subprocess runner
│       ├── import_organizer.py    # import-organizer deterministic header sorter
│       ├── indent_checker.py      # indent-checker block validator
│       ├── method_analyzer.py     # method-analyzer signal and callback auditor
│       ├── pycutter.py            # pycutter context extraction engine
│       └── python_cli_editor.py   # python-cli-editor AST structural editing engine
├── tests/
│   ├── test_analysis_tools.py     # AST and analyzer unit tests
│   ├── test_import_tools.py       # Import organizer, diagnostics, and pycutter tests
│   ├── test_metadata.py           # Documentation, SBOM, and asset tests
│   ├── test_python_cli_editor.py  # Structural AST editing and backup tests
│   ├── test_repository_hygiene.py # PEP 621, gitignore, paths, and metadata contract tests
│   └── test_smoke.py              # CLI dispatch smoke tests
├── CHANGELOG.md                   # Chronological version history
├── LICENSE                        # MIT License
├── llms.txt                       # Machine-readable AI agent index
├── MANIFEST.in                    # Source distribution packaging manifest
├── pyproject.toml                 # PEP 517/621 package build configuration
├── README.md                      # English documentation & quick navigation
├── README_de.md                   # German documentation & quick navigation
├── RELEASE_GATE.md                # Release verification and criteria
├── SECURITY.md                    # Security policy and trust boundaries
├── SKILL.md                       # LLM agent skill definition
└── THIRD_PARTY_LICENSES.md        # Level 1 SBOM & third-party licensing
```

---

<a id="security-policy"></a>
## Security Policy

Security guidelines and vulnerability boundaries are defined in [`SECURITY.md`](SECURITY.md).
- Pass explicit, narrow file or project paths.
- Inspect preview files (`*.test.py`) before applying mutations.
- Maintain automated `.bak` backups unless separate version control is verified.
- Do not run `import-diagnose` against untrusted code in secret-bearing environments.
- Report issues to the project owner with a guaranteed 48-hour response SLA.

---

<a id="provenance"></a>
## Provenance

- **Author:** Lukas Geiger (`13upto200`)
- **License:** MIT License (`LICENSE`)
- **Reference Documentation:** CLI reference manuals reside in `docs/upstream-help/`.

---

<a id="statutory-disclaimer--521-bgb--license"></a>
## Statutory Disclaimer (§ 521 BGB) & License

This software is provided free of charge under the MIT License as open-source software (Gefälligkeitsrecht gem. § 521 BGB under German civil law). Any liability for defects of quality or title is limited to intentional misconduct (*Vorsatz*) or gross negligence (*grobe Fahrlässigkeit*).

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
