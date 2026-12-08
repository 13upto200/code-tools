<p align="center"><img src="assets/banner.png" width="100%" alt="code-tools Banner"></p>

<p align="center"><a href="README.md">English</a> · <strong>Deutsch</strong></p>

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
[![Verified](https://img.shields.io/badge/Geprüft-2026--12--08-brightgreen.svg)](#statutory-disclaimer--521-bgb--license)

**Eigenständige, netzwerkfreie Python-CLI-Werkzeuge und Bibliothek für AST-Analyse, strukturelles Editing und LLM-Kontext-Extraktion.**

> [!NOTE]
> **KI- / LLM-Agenten-Index:** Eine maschinenlesbare Zusammenfassung steht in [`llms.txt`](llms.txt) bereit.

> [!IMPORTANT]
> **Architektur-Fokus:** Dieses Paket ist eine **100 % offline-fähige Python-Engine und CLI** (`kind: tool`, `status: active`, `surfaces: library+cli`) auf Basis der Python-Standardbibliothek (`dependencies = []`) — ideal für Headless-CI-Diagnosen, Air-Gapped-Umgebungen und LLM-Pipelines ohne Node.js oder externe Laufzeitpakete.

---

## Schnellnavigation

1. [Überblick](#overview)
2. [Zielgruppen-Personas & Use Cases](#target-personas--high-intent-use-cases)
3. [Vergleichsmatrix](#comparative-architecture-matrix)
4. [Systemarchitektur](#system-architecture)
5. [Werkzeugkatalog](#component--tool-catalog)
6. [Workflow-Sequenzdiagramm](#workflow-lifecycle)
7. [Governance & Laufzeit-Invarianten](#governance--runtime-invariants)
8. [Umfang & Designprinzipien](#scope--design-principles)
9. [Installation & Setup](#installation)
10. [Nutzung](#usage)
11. [Sicherheitsmodell](#safety-model)
12. [Speicher & Updates](#storage-and-updates)
13. [Visueller Walkthrough](#visual-walkthrough)
14. [Drittanbieter-Lizenzen & SBOM](#third-party-licenses--sbom)
15. [Repository-Struktur](#repository-layout)
16. [Sicherheitsrichtlinie](#security-policy)
17. [Herkunft & Urheberschaft](#provenance)
18. [Gesetzlicher Haftungshinweis (§ 521 BGB) & Lizenz](#statutory-disclaimer--521-bgb--license)

---

<a id="overview"></a>
## Überblick

`code-tools` stellt schlanke Entwicklerhelfer als autarkes, abhängigkeitsfreies Python-Paket bereit:
- **Python-Struktur analysieren:** AST-Hierarchien parsen, Funktionen, Klassen, Docstrings, Imports erfassen und typische Syntaxfehler identifizieren.
- **Monolithen in Kontextblöcke zerlegen:** Mit `pycutter` große Python-Dateien in isolierte Klassen-Blöcke plus Hilfskontext aufteilen, passgenau für LLM-Tokenbudgets.
- **Imports in Subprozessen diagnostizieren:** Ausgewählte Projekt-Imports in isolierten Child-Prozessen testen, um Zyklen und Syntaxfehler ohne Absturzrisiko für den Aufrufer aufzudecken.
- **Einrückungs- und Blockprüfung:** Multiline-Header-Fehler, Tab/Space-Mischungen und Blockanomalien vor der Laufzeit aufdecken.
- **Python-Code stubs generieren:** Vorlagen für Funktionen, Klassen, Dataclasses, CLIs und Unit-Tests erzeugen – unter striktem Erhalt von Falsey-Defaults (`0`, `False`, `""`, `[]`).
- **Gezielte strukturelle AST-Edits:** Insert, Delete, Change-Line und AST-Merges ausführen, kryptografisch abgesichert durch Base-Hashes, zerstoerungsfreie `--test`-Vorschauen und automatische `.bak`-Sicherungen.

---

<a id="target-personas--high-intent-use-cases"></a>
## Zielgruppen-Personas & Use Cases

```text
┌─────────────────────────────────────────────────────────────────────────────┐
│                      ZIELGRUPPEN-MAPPING & EINSATZSZENARIEN                 │
├────────────────────────────────┬────────────────────────────────────────────┤
│ [PERSONA-01] LLM-Coding-Agenten│ Gezielte AST-Edits & Kontext-Extraktion    │
│                                │ ohne fehleranfaellige String-Ersetzungen.  │
├────────────────────────────────┼────────────────────────────────────────────┤
│ [PERSONA-02] CI/CD-Engineers   │ Autarke Syntax- & Importzyklus-Checks in   │
│                                │ schlanken, isolierten Runnern (0 Runtime). │
├────────────────────────────────┼────────────────────────────────────────────┤
│ [PERSONA-03] Refactoring-Teams │ Zerlegung historischer Python-Monolithen   │
│                                │ in modulare Klassendateien mit pycutter.   │
├────────────────────────────────┼────────────────────────────────────────────┤
│ [PERSONA-04] Air-Gapped Labs   │ 100% Offline-Ausfuehrung mit Zero-Egress   │
│                                │ und reinem Python-Standardbibliothek-Kern. │
└────────────────────────────────┴────────────────────────────────────────────┘
```

- **`[PERSONA-01]` Autonome LLM-Coding-Agenten (Antigravity, Claude Code, Codex, Aider):**
  - *Kernproblem:* Blinde Regex- und String-Ersetzungen beschaedigen Quellcode haeufig durch Whitespace-Verschiebungen oder doppelte Funktionsnamen.
  - *Loesung:* `python-cli-editor` fuehrt AST-gestuetzte Modifikationen aus, prueft Base-Hashes und bricht bei parallelen Aenderungen Fail-Closed ab.
  - *Suchbegriffe:* `struktureller python code editor CLI`, `sichere AST mutation LLM agent`, `kontextbewusstes refactoring tool`.
- **`[PERSONA-02]` DevOps & CI/CD-Pipeline-Ingenieure:**
  - *Kernproblem:* Schwere Linter erfordern externe Pakete, waehrend einfache Tools zyklische Laufzeit-Imports uebersehen.
  - *Loesung:* `import-diagnose` startet isolierte Python-Subprozesse zur zyklusfreien Pruefung ohne externe Wheels.
  - *Suchbegriffe:* `python circular import subprozess check`, `zero dependency python AST linter`, `headless python validator`.
- **`[PERSONA-03]` Refactoring-Teams fuer Legacy-Codebases:**
  - *Kernproblem:* Python-Dateien mit 3.000+ Zeilen sprengen Kontextfenster und fuehren zu halluzinierten Edits.
  - *Loesung:* `pycutter` extrahiert Klassen und zugehoerige Hilfsfunktionen praezise in eigenstaendige Einheiten.
  - *Suchbegriffe:* `python monolithen nach klassen aufteilen`, `pycutter ast kontext extraktion`, `python modularisierung`.
- **`[PERSONA-04]` Hochsicherheits- und Air-Gapped-Umgebungen:**
  - *Kernproblem:* Strenge Sicherheitsrichtlinien untersagen Third-Party-Downloads und netzwerkfaehige Tools.
  - *Loesung:* `code-tools` benoetigt null externe Laufzeitpakete (`dependencies = []`), laeuft rein auf der Standardbibliothek und arbeitet mit `RunAsInvoker`-Nutzerrechten.
  - *Suchbegriffe:* `zero egress offline python tools`, `standardbibliothek python code analyzer`, `air-gapped python refactoring CLI`.

---

<a id="comparative-architecture-matrix"></a>
## Vergleichsmatrix

| Dimension | Naive LLM-Ersetzung | Traditionelle Linter (Flake8/Ruff) | Formatierer (Black/isort) | Reine `ast`-Skripte | `code-tools` (Dieses Paket) |
|---|---|---|---|---|---|
| **1. Offline / Zero-Egress** | ❌ Cloud-API-abhaengig | ✅ 100% Offline | ✅ 100% Offline | ✅ 100% Offline | ✅ **100% Offline (PSF-2.0)** |
| **2. Externe Laufzeit-Deps** | ❌ Variiert | ⚠️ Binaerdateien/Wheels | ⚠️ Mehrere Pakete | ✅ 0 (eingebaut) | ✅ **0 Erforderliche Pakete** |
| **3. LLM-Kontext-Extraktion**| ❌ Schneidet blind ab | ❌ Nicht unterstuetzt | ❌ Nicht unterstuetzt | ❌ Eigener Code noetig | ✅ **Native `pycutter`-Engine** |
| **4. Strukturelle AST-Edits** | ❌ Blinde Zeilen-Edits | ❌ Nur lesende Pruefung | ⚠️ Ganze Datei geaendert | ⚠️ Komplexe AST-Logik | ✅ **AST-Merge + Base-Hash** |
| **5. Isolierte Importpruefung**| ❌ Keine | ⚠️ Nur statischer Scan | ❌ Keine | ❌ Keine | ✅ **Subprozess-Isolation** |
| **6. Einrueckungs-Diagnostik**| ❌ Haeufige Spacing-Bugs | ✅ Statische Warnung | ⚠️ Formatiert blind um | ❌ Nur SyntaxError | ✅ **Multiline-Header-Linter** |
| **7. Code-Stub-Generierung** | ⚠️ Verliert Falsey-Werte| ❌ Nicht unterstuetzt | ❌ Nicht unterstuetzt | ❌ Keine | ✅ **Erhalt `0`/`False`/`""`** |
| **8. Import-Header-Sortierung**| ❌ Zerstoert Docstrings | ⚠️ Veraendert ganze Datei | ⚠️ Verschiebt lokale Imports| ❌ Keine | ✅ **Erhalt lokaler Imports** |
| **9. Node/MCP-Unabhaengigkeit**| ❌ Benoetigt Runtime | ✅ Python / Binary | ✅ Python-Paket | ✅ Python-integriert | ✅ **Reines Python & CLI** |
| **10. Verifikation & Tests**   | ❌ Keine | ✅ Hoch | ✅ Hoch | ❌ Ad-hoc | ✅ **100% Pytest-Bestehensrate**|

---

<a id="system-architecture"></a>
## Systemarchitektur

```mermaid
flowchart TD
    User["Entwickler / LLM-Agent"] -->|"CLI-Aufruf oder Modul-Import"| CLI["code_tools.cli (Dispatcher)"]

    subgraph CoreTools["Kern-Offline-Werkzeugkasten (Zero-Egress)"]
        CLI -->|"analyze"| Analyzer["code-analyzer (AST-Metriken)"]
        CLI -->|"methods"| MethodAnalyzer["method-analyzer (Callbacks & Init-Schutz)"]
        CLI -->|"edit"| Editor["python-cli-editor (Strukturelle AST-Edits)"]
        CLI -->|"cut"| Cutter["pycutter (Klassen & Kontext-Slicer)"]
        CLI -->|"organize"| Organizer["import-organizer (Header-Sortierung)"]
        CLI -->|"diagnose"| Importer["import-diagnose (Subprozess-isoliert)"]
        CLI -->|"indent"| Indent["indent-checker (Blockstruktur-Pruefung)"]
        CLI -->|"generate"| Generator["code-generator (Templates & Stubs)"]
    end

    subgraph Safety["Sicherheits- und Integritaets-Ebene"]
        Editor -->|"Base-Hash-Verifikation"| Backup["Atomare Backups (.bak)"]
        Importer -->|"Isolierter Kindprozess"| ChildProc["Sicherer Ausfuehrungsschutz"]
        Organizer -->|"Erhalt lokaler Imports"| ASTGuard["Syntax-Integritaetsschutz"]
    end
```

---

<a id="component--tool-catalog"></a>
## Werkzeugkatalog

| Befehl | Upstream-Datei | Zweck | Sicherheitsgarantie |
|---|---|---|---|
| `code-analyzer` | `code_analyzer.py` | AST-Metriken, Klassen, Funktionen, Imports und Issues erfassen. | Rein lesend; Syntaxfehler werden sauber als Diagnose gemeldet. |
| `method-analyzer` | `method_analyzer.py` | Fehlende/ungenutzte Definitionen, Callbacks, Init-Reihenfolge und Tippfehler. | Unterscheidet Deklarationsreihenfolge von Laufzeit-Initialisierung. |
| `python-cli-editor` | `python_cli_editor.py` | Strukturelles Python-Editing mit Insert, Delete, Change-Line und Merge. | Base-Hash-Pruefung; Standard `--test`-Vorschau; automatische Backups. |
| `pycutter` | `pycutter.py` | Python-Dateien in Klassen-Textbloecke plus Hilfskontext zerlegen. | Ueberschreibt niemals bestehende Dateien; behaelt Klassendekoratoren. |
| `import-organizer` | `import_organizer.py` | Zusammenhaengenden Import-Header sortieren und deduplizieren. | Erhaelt Docstrings, `__future__`, relative und geschachtelte Imports. |
| `import-diagnose` | `import_diagnose.py` | Projekt-Imports und zirkulaere Abhaengigkeiten in Subprozessen pruefen. | Isolierter Kindprozess verhindert Caller-Crash; Nonzero-Exitcodes. |
| `indent-checker` | `indent_checker.py` | Einrueckungs- und Blockstrukturfehler zuverlaessig finden. | Unterstuetzt mehrzeilige Header und Inline-Kommentare fehlerfrei. |
| `code-generator` | `code_generator.py` | Templates fuer Funktionen, Klassen, Dataclasses, CLIs und Tests. | Praeziser Erhalt von Falsey-Standardwerten (`0`, `False`, `""`, `[]`). |

---

<a id="workflow-lifecycle"></a>
## Workflow-Sequenzdiagramm

### 1. Struktureller AST-Mutations- & Validierungslebenszyklus (`python-cli-editor`)

Das folgende Sequenzdiagramm veranschaulicht den zerstörungsfreien Lebenszyklus einer strukturellen Änderung mit `python-cli-editor`:

```mermaid
sequenceDiagram
    autonumber
    actor Caller as Entwickler / LLM-Agent
    participant CLI as CLI-Dispatcher (cli.py)
    participant Core as Werkzeug-Engine (z.B. python_cli_editor)
    participant AST as Python AST & Parser
    participant FS as Lokales Dateisystem

    Caller->>CLI: Befehl aufrufen (z.B. python-cli-editor target.py --insert)
    CLI->>Core: Validierte Argumente uebergeben
    Core->>FS: Quelldatei lesen
    Core->>AST: AST parsen und Base-Hash berechnen
    alt Syntaxfehler oder Struktur-Diskrepanz
        AST-->>Core: Parsing-Fehler oder Zielknoten nicht gefunden
        Core-->>Caller: Fail-Closed Abbruch - keine Datei veraendert
    else Valide AST-Struktur
        AST-->>Core: Zielknoten identifiziert und geprueft
        alt Vorschau- oder Test-Modus
            Core->>FS: Zerstoerungsfreie target.test.py schreiben
            Core-->>Caller: Test-Artefakt erzeugt - Originaldatei unberuehrt
        else Speicher-Modus (--save)
            Core->>FS: Eindeutiges Backup anlegen (target.py.bak)
            Core->>FS: Modifizierten Quellcode schreiben
            Core-->>Caller: Aenderung erfolgreich mit verifiziertem Hash angewendet
        end
    end
```

### 2. Kontext-Extraktion & Monolithen-Slicing-Lebenszyklus (`pycutter`)

Das folgende Sequenzdiagramm veranschaulicht, wie `pycutter` isolierte Klassenhierarchien und Begleit-Helper extrahiert, um strenge LLM-Token-Budgets ohne Kontextüberlauf einzuhalten:

```mermaid
sequenceDiagram
    autonumber
    actor Agent as LLM-Agent (Antigravity / Claude / Codex)
    participant Cutter as pycutter (cutter.py)
    participant AST as Python-AST-Parser
    participant Extractor as Slicing-Engine
    participant Disk as Ausgabeordner (extracted/)

    Agent->>Cutter: Klassen-Slices anfordern (z. B. pycutter monolith.py --output-dir out)
    Cutter->>AST: Monolithen-AST-Struktur parsen
    AST-->>Cutter: Vollständiger AST-Modulbaum
    Cutter->>Extractor: Klassenhierarchien und Begleit-Helper identifizieren
    loop Für jede gefundene Klasse
        Extractor->>Extractor: Zeilengrenzen und Dekoratoren berechnen
        Extractor->>Extractor: Zugehörige Importe und Hilfsfunktionen ermitteln
        alt Dateikollision erkannt
            Extractor-->>Agent: Überschreiben verweigern (Fail-Closed-Schutz)
        else Sauberes Zielverzeichnis
            Extractor->>Disk: Isolierten Modul-Slice schreiben (z. B. monolith_Handler.py)
        end
    end
    Disk-->>Agent: Slices einsatzbereit im LLM-Token-Fenster
```

---

<a id="governance--runtime-invariants"></a>
## Governance & Laufzeit-Invarianten

Das Repository verpflichtet sich zu 7 pruefbaren Laufzeit-Invarianten:

- **`INV-LOCAL-01` Zero-Egress-Garantie:** Keine Netzwerkaufrufe, keine Telemetrie und keine externen Sockets.
- **`INV-LOCAL-02` Null erforderliche Abhaengigkeiten:** 100% der Kernfunktionen laufen auf der Python-Standardbibliothek (`>=3.10`).
- **`INV-SAFE-03` Zerstoerungsfreie Vorschauen:** Mutierende Werkzeuge arbeiten standardmaessig als Preview; `--test` erzeugt Testdateien; `--save` erzwingt Backups.
- **`INV-SAFE-04` Base-Hash-Kollisionsschutz:** Strukturelle Merges pruefen den kryptografischen Hash des Ausgangselements; parallele Edits brechen Fail-Closed ab.
- **`INV-SAFE-05` Subprozess-Isolation:** Import-Diagnosen laufen in isolierten Subprozessen, um fatale Signale oder Ausnahmen abzufangen.
- **`INV-DOCS-06` Paritaet der Dokumentation:** Englische und deutsche Dokumentation besitzen identische Anker und Inhalte.
- **`INV-SLA-10` 48h Security SLA:** Sicherheitsmeldungen werden gemaess dokumentierter Richtlinie binnen 48 Stunden gesichtet.

---

<a id="scope--design-principles"></a>
## Umfang & Designprinzipien

`code-tools` ist ein autarkes, abhängigkeitsfreies Python-Toolkit für deterministische Codeanalyse, sichere AST-Mutationen und LLM-Kontext-Slicing:
- `pycutter`-Kontextpakete für gezieltes Prompt-Engineering,
- skriptbare Import- und Einrückungsdiagnostik ohne externe Laufzeiten,
- importierbare reine Python-Module für eigene Pipelines und
- saubere Code-Generator-Vorlagen mit präzisem Erhalt von Falsey-Standardwerten.

---

<a id="installation"></a>
## Installation & Setup

Entwickler-Installation im Editable-Modus:

```bash
python -m pip install -e .
```

Optionale Textfix-Abhaengigkeiten (`ftfy`, `emoji`) fuer erweiterte Unicode-/Mojibake-Bereinigung:

```bash
python -m pip install -e .[fixes]
```

Test- und Entwicklungsumgebung:

```bash
python -m pip install -e .[dev]
```

---

<a id="usage"></a>
## Nutzung

### Zentraler CLI-Dispatcher

Alle verfuegbaren Werkzeuge auflisten:

```bash
python -m code_tools.cli list
```

Werkzeuge ueber den zentralen Dispatcher aufrufen:

```bash
python -m code_tools.cli pycutter pfad/zu/app.py --output-dir out
python -m code_tools.cli method-analyzer pfad/zu/app.py --json
python -m code_tools.cli python-cli-editor pfad/zu/app.py --show-all
python -m code_tools.cli code-analyzer pfad/zu/app.py
python -m code_tools.cli import-organizer pfad/zu/app.py --diff
python -m code_tools.cli import-diagnose pfad/zu/projekt --cycles
python -m code_tools.cli indent-checker pfad/zu/app.py
python -m code_tools.cli code-generator --type function --name calculate_metric
```

### Direkte Konsolenskripte

In `pyproject.toml` registrierte Konsolenbefehle:

```bash
code-tools-pycutter pfad/zu/monolith.py --output-dir extrahiert/
code-tools-analyzer pfad/zu/modul.py --details
code-tools-method-analyzer pfad/zu/datei.py
code-tools-python-cli-editor pfad/zu/datei.py --show-all
code-tools-import-organizer pfad/zu/datei.py --write
code-tools-import-diagnose pfad/zu/projekt/
code-tools-indent-checker pfad/zu/skript.py
code-tools-generator --type class --name PipelineManager
```

---

<a id="safety-model"></a>
## Sicherheitsmodell

- **Strukturelle Edits sind standardmaessig Vorschauen:** `--test` erstellt eine benachbarte `*.test.py` und ueberschreibt keine vorhandene Datei; `--save` legt ein eindeutiges Backup an, ausser `--no-backup` wurde ausdruecklich gesetzt.
- **Opt-in Text-Transformationen:** Encoding- und Emoji-Umschreibungen sind standardmaessig aus. Sie laufen nur bei einem Merge-Save mit `--encodingfix on` beziehungsweise `--emojifix on`.
- **AST-Base-Hash-Verifikation:** Edit-Merges loesen die aktuelle AST-Struktur auf und pruefen einen Basis-Hash, statt veralteten Zeilennummern zu vertrauen. Fehlende oder parallel geaenderte Ziele brechen sicher ab; vorhandene Edit-Dateien werden nie ueberschrieben.
- **Praezise Import-Organisation:** `import-organizer` veraendert nur den zusammenhaengenden Import-Header und erhaelt Modul-Docstring, `__future__`-Reihenfolge, relative Imports, verzoegerte Top-Level-Imports sowie lokale geschachtelte Imports.
- **Isolierte Import-Diagnose:** `import-diagnose` fuehrt ausgewaehlte Projekt-Imports in isolierten Python-Subprozessen aus. Das begrenzt Abstuerze und Timeouts; importierter Top-Level-Code laeuft dennoch mit Rechten des aktuellen Nutzers. Details stehen in [`SECURITY.md`](SECURITY.md).

---

<a id="storage-and-updates"></a>
## Speicher & Updates

Die Werkzeuge benoetigen keine Datenbank und halten keinen dauerhaften Zustand. Sie lesen und schreiben nur ausdruecklich uebergebene Pfade. Veraendernde Werkzeuge verwenden kollisionsarme Ausgaben und ueberschreiben bestehende Vorschau- oder Extraktionsdateien nicht stillschweigend.

---

<a id="visual-walkthrough"></a>
## Visueller Walkthrough

### 1. AST-Code-Analyse (`code-analyzer`)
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

### 2. Monolithen zerlegen mit `pycutter`
```text
$ code-tools-pycutter src/monolith.py --output-dir extrahiert/
[pycutter] Analyzing AST for 'src/monolith.py'...
[pycutter] Discovered 3 class hierarchies:
  -> Writing 'extrahiert/monolith_AuthenticationManager.py' (Lines 24-118)... OK
  -> Writing 'extrahiert/monolith_SessionHandler.py' (Lines 122-290)... OK
  -> Writing 'extrahiert/monolith_TokenVerifier.py' (Lines 294-410)... OK
[pycutter] Extracted 3 files into 'extrahiert/'. 0 collisions.
```

### 3. Strukturelle AST-Mutation mit Base-Hash-Sicherheit (`python-cli-editor`)
```text
$ python -m code_tools.cli python-cli-editor src/pipeline.py --insert "def health_check(): return True" --at-end --test
[editor] Ziel: src/pipeline.py (Base-Hash: sha256:7f2a18b9c4...)
[editor] AST analysiert: 2 Klassen, 8 Funktionen.
[editor] Modus: --test (zerstörungsfreie Vorschau).
[editor] Kandidat wird nach 'src/pipeline.test.py' geschrieben...
[editor] ERFOLG: Zerstörungsfreie Testdatei erzeugt. Original 'src/pipeline.py' unberührt.
```

### 4. Isolierte Subprozess-Importdiagnose (`import-diagnose`)
```text
$ python -m code_tools.cli import-diagnose src/ --cycles
[import-diagnose] 14 Module in 'src/' gescannt...
[import-diagnose] Starte isolierte Kindprozesse für Importprüfungen...
  [OK] src.pipeline (Exit-Code: 0, 0.04s)
  [OK] src.auth (Exit-Code: 0, 0.03s)
  [OK] src.models (Exit-Code: 0, 0.02s)
[import-diagnose] Abhängigkeitsgraph: 14 Knoten, 32 Kanten.
[import-diagnose] Zirkuläre Importanalyse: 0 Zyklen erkannt. Saubere Architektur!
```

---

<a id="third-party-licenses--sbom"></a>
## Drittanbieter-Lizenzen & SBOM

`code-tools` setzt auf praezises Level 1 Software Bill of Materials (SBOM) Tracking:
- **Laufzeit:** 0 erforderliche externe Abhaengigkeiten (100% Python-Standardbibliothek, PSF-2.0).
- **Optionale Werkzeuge:** `ftfy` (Apache-2.0), `emoji` (Apache-2.0).
- **Rechte-Level:** Ausfuehrung rein mit Nutzerrechten (`RunAsInvoker`).
- **Copyleft-Freiheit:** 0% (frei von GPL, AGPL, SSPL).

Detaillierte SBOM-Aufstellungen, Lizenztexte und Compliance-Matrizen finden sich in [`THIRD_PARTY_LICENSES.md`](THIRD_PARTY_LICENSES.md).

---

<a id="repository-layout"></a>
## Repository-Struktur

```text
code-tools/
├── .github/
│   └── workflows/
│       ├── ci.yml                 # Multi-OS Matrix CI (Ubuntu, Windows | Python 3.10-3.13)
│       └── stale.yml              # Stale-Automatisierung
├── docs/
│   └── upstream-help/             # CLI-Referenzhandbuecher
├── code_tools/
│   ├── __init__.py                # Versionsmetadaten (0.1.1)
│   ├── cli.py                     # Zentraler Dispatcher und Konsolen-Skripte
│   └── tools/
│       ├── code_analyzer.py       # code-analyzer Engine
│       ├── code_generator.py      # code-generator Vorlagen
│       ├── import_diagnose.py     # import-diagnose isolierter Subprozess-Runner
│       ├── import_organizer.py    # import-organizer deterministische Header-Sortierung
│       ├── indent_checker.py      # indent-checker Block-Validator
│       ├── method_analyzer.py     # method-analyzer Signal- & Callback-Pruefung
│       ├── pycutter.py            # pycutter Kontext-Extraktions-Engine
│       └── python_cli_editor.py   # python-cli-editor AST-Editing-Engine
├── tests/
│   ├── test_analysis_tools.py     # AST- und Analyzer-Tests
│   ├── test_import_tools.py       # Import-Organizer, Diagnose und pycutter Tests
│   ├── test_metadata.py           # Doku-, SBOM- und Asset-Tests
│   ├── test_python_cli_editor.py  # Strukturelle AST-Edits und Backup-Tests
│   ├── test_repository_hygiene.py # PEP 621, Gitignore, Pfad- und Metadaten-Tests
│   └── test_smoke.py              # CLI-Dispatch Smoke-Tests
├── CHANGELOG.md                   # Chronologische Aenderungshistorie
├── LICENSE                        # MIT-Lizenz
├── llms.txt                       # Maschinenlesbarer KI-Agenten-Index
├── MANIFEST.in                    # Quellpaket-Manifest
├── pyproject.toml                 # PEP 517/621 Paketkonfiguration
├── README.md                      # Englische Dokumentation & Schnellnavigation
├── README_de.md                   # Deutsche Dokumentation & Schnellnavigation
├── RELEASE_GATE.md                # Release-Verifikation und Kriterien
├── SECURITY.md                    # Sicherheitsrichtlinie und Vertrauensgrenzen
├── SKILL.md                       # LLM-Agenten-Skill-Definition
└── THIRD_PARTY_LICENSES.md        # Level 1 SBOM & Drittanbieter-Lizenzen
```

---

<a id="security-policy"></a>
## Sicherheitsrichtlinie

Sicherheitsgrenzen sind ausfuehrlich in [`SECURITY.md`](SECURITY.md) dokumentiert:
- Enge, praezise Datei- und Projektpfade uebergeben.
- Vor dem Speichern immer Vorschaudateien (`*.test.py`) pruefen.
- Automatisierte `.bak`-Sicherungen beibehalten.
- `import-diagnose` niemals auf unvertrauenswuerdigem Quellcode in sicherheitskritischen Umgebungen ausfuehren.
- Sicherheitsrelevante Vorfaelle an den Repository-Inhaber melden (48h SLA).

---

<a id="provenance"></a>
## Herkunft & Urheberschaft

- **Autor:** Lukas Geiger (`13upto200`)
- **Lizenz:** MIT-Lizenz (`LICENSE`)
- **Referenz-Dokumentation:** CLI-Referenzhandbuecher liegen in `docs/upstream-help/`.

---

<a id="statutory-disclaimer--521-bgb--license"></a>
## Gesetzlicher Haftungshinweis (§ 521 BGB) & Lizenz

Diese Software wird unentgeltlich unter der MIT-Lizenz als Open-Source-Software bereitgestellt (Gefälligkeitsrecht gem. § 521 BGB nach deutschem Recht). Die Haftung für Sach- und Rechtsmängel ist auf Vorsatz und grobe Fahrlässigkeit beschränkt.

DIE SOFTWARE WIRD OHNE JEDE AUSDRÜCKLICHE ODER STILLSCHWEIGENDE GEWÄHRLEISTUNG BEREITGESTELLT, EINSCHLIESSLICH, ABER NICHT BESCHRÄNKT AUF DIE MARKTGÄNGIGKEIT, DIE EIGNUNG FÜR EINEN BESTIMMTEN ZWECK UND DIE NICHTVERLETZUNG VON RECHTEN DRITTER. IN KEINEM FALL SIND DIE AUTOREN ODER URHEBERRECHTSINHABER FÜR ANSPRÜCHE, SCHÄDEN ODER SONSTIGE VERPFLICHTUNGEN HAFTBAR, SEI ES AUS VERTRAG, UNERLAUBTER HANDLUNG ODER ANDERWEITIG, DIE AUS ODER IN VERBINDUNG MIT DER SOFTWARE ODER DER NUTZUNG ODER DEM SONSTIGEN UMGANG MIT DER SOFTWARE ENTSTEHEN.
