#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Copyright (c) 2026 BACH Contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""

"""
Tool: c_import_organizer
Version: 1.0.0
Author: BACH Team
Created: 2026-02-04
Updated: 2026-02-04
Anthropic-Compatible: True

VERSIONS-HINWEIS: Prüfe auf neuere Versionen mit: bach tools version c_import_organizer

Description:
    [Beschreibung hinzufügen]

Usage:
    python c_import_organizer.py [args]
"""

__version__ = "1.0.0"
__author__ = "BACH Team"

# coding: utf-8
"""
c_import_organizer.py - Organisiert Python-Imports nach PEP8

Funktionen:
  - Sammelt alle import/from-Statements
  - Entfernt Duplikate
  - Sortiert alphabetisch (erst import, dann from)
  - Platziert alle Imports am Dateianfang
  - Bereinigt mehrfache Leerzeilen

Extrahiert aus: A1 ProFiler/PythonBox.py (ImportOptimizer)

Usage:
    python c_import_organizer.py <datei.py>
    python c_import_organizer.py <datei.py> --dry-run
    python c_import_organizer.py <datei.py> --json
    python c_import_organizer.py --stdin < code.py

Autor: Claude (adaptiert)
Abhaengigkeiten: keine (nur stdlib)
"""

import ast
import sys
import json
import os
import uuid
from datetime import datetime
from pathlib import Path


def organize_imports(code: str) -> tuple:
    """
    Scannt Code nach Imports, entfernt sie aus dem Body,
    entfernt Duplikate, sortiert sie und packt sie nach oben.
    
    Args:
        code: Python-Quellcode als String
        
    Returns:
        tuple: (optimierter_code, nachricht) oder (None, fehlermeldung)
    """
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return None, f"Syntax Fehler: {e}"

    source_lines = code.splitlines()
    if "\r\n" in code:
        newline = "\r\n"
    elif "\r" in code and "\n" not in code:
        newline = "\r"
    else:
        newline = "\n"
    body = list(tree.body)
    index = 0
    if body and isinstance(body[0], ast.Expr):
        value = body[0].value
        if isinstance(value, ast.Constant) and isinstance(value.value, str):
            index = 1

    header_imports = []
    while index < len(body) and isinstance(body[index], (ast.Import, ast.ImportFrom)):
        header_imports.append(body[index])
        index += 1

    if not header_imports:
        return code, {
            'imports_found': 0,
            'import_statements': 0,
            'from_statements': 0,
            'duplicates_removed': 0,
        }

    import_linenos = set()
    seen = set()
    duplicates_removed = 0
    future_imports = []
    imports = []
    from_imports = []

    for node in header_imports:
        end_lineno = node.end_lineno or node.lineno
        import_linenos.update(range(node.lineno - 1, end_lineno))
        statement = "\n".join(source_lines[node.lineno - 1:end_lineno])
        identity = ast.dump(node, include_attributes=False)
        if identity in seen:
            duplicates_removed += 1
            continue
        seen.add(identity)

        if isinstance(node, ast.ImportFrom) and node.module == "__future__" and node.level == 0:
            future_imports.append(statement)
        elif isinstance(node, ast.Import):
            imports.append(statement)
        else:
            from_imports.append(statement)

    def key(statement: str) -> str:
        return statement.casefold()
    header = (
        sorted(future_imports, key=key)
        + sorted(imports, key=key)
        + sorted(from_imports, key=key)
    )
    insertion_index = min(node.lineno for node in header_imports) - 1
    last_import_index = max((node.end_lineno or node.lineno) for node in header_imports)
    separator_linenos = set()
    while last_import_index < len(source_lines) and not source_lines[last_import_index].strip():
        separator_linenos.add(last_import_index)
        last_import_index += 1
    has_body_after_header = last_import_index < len(source_lines)

    rebuilt = []
    for index, line in enumerate(source_lines):
        if index == insertion_index:
            rebuilt.extend(header)
            if has_body_after_header:
                rebuilt.append("")
        if index not in import_linenos and index not in separator_linenos:
            rebuilt.append(line)

    final_code = newline.join(rebuilt)
    if code.endswith(("\n", "\r")):
        final_code += newline

    try:
        compile(final_code, "<organized-imports>", "exec")
    except SyntaxError as exc:
        return None, f"Syntax Fehler nach Organisation: {exc}"

    stats = {
        'imports_found': len(header_imports),
        'import_statements': len(imports),
        'from_statements': len(future_imports) + len(from_imports),
        'duplicates_removed': duplicates_removed,
    }

    return final_code, stats


def _write_organized_file(path: Path, original: str, optimized: str) -> Path:
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    backup_path = path.with_name(f"{path.name}.backup_{timestamp}.bak")
    with backup_path.open("x", encoding="utf-8", newline="") as handle:
        handle.write(original)

    temp_path = path.with_name(f".{path.name}.{uuid.uuid4().hex}.tmp")
    try:
        with temp_path.open("w", encoding="utf-8", newline="") as handle:
            handle.write(optimized)
        os.chmod(temp_path, path.stat().st_mode)
        os.replace(temp_path, path)
    finally:
        if temp_path.exists():
            temp_path.unlink()
    return backup_path


def analyze_imports(code: str) -> dict:
    """
    Analysiert Imports ohne Aenderungen vorzunehmen.
    
    Returns:
        dict mit Import-Statistiken
    """
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return {'error': str(e)}

    imports = []
    from_imports = []

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append({
                    'module': alias.name,
                    'alias': alias.asname,
                    'line': node.lineno
                })
        elif isinstance(node, ast.ImportFrom):
            module = node.module if node.module else ""
            for alias in node.names:
                from_imports.append({
                    'module': module,
                    'name': alias.name,
                    'alias': alias.asname,
                    'line': node.lineno
                })

    # Duplikate finden
    all_imports = [f"import {i['module']}" for i in imports]
    all_from = [f"from {i['module']} import {i['name']}" for i in from_imports]

    duplicates = []
    seen = set()
    for imp in all_imports + all_from:
        if imp in seen:
            duplicates.append(imp)
        seen.add(imp)

    return {
        'total_imports': len(imports) + len(from_imports),
        'import_statements': len(imports),
        'from_statements': len(from_imports),
        'duplicates': duplicates,
        'imports': imports,
        'from_imports': from_imports
    }


def main():
    # Optionen parsen
    argv = sys.argv[1:]
    dry_run = '--dry-run' in argv
    json_output = '--json' in argv
    analyze_only = '--analyze' in argv
    explicit_stdin = '--stdin' in argv
    positional = [argument for argument in argv if not argument.startswith('-')]
    from_stdin = explicit_stdin or (not positional and not sys.stdin.isatty())

    if not from_stdin and not positional:
        print(__doc__)
        sys.exit(1)

    # Code laden
    if from_stdin:
        code = sys.stdin.read()
        filepath = None
    else:
        filepath = positional[0]
        path = Path(filepath)
        if not path.exists():
            print(f"[FEHLER] Datei nicht gefunden: {filepath}")
            sys.exit(1)
        with path.open('r', encoding='utf-8', newline='') as handle:
            code = handle.read()

    # Nur Analyse?
    if analyze_only:
        result = analyze_imports(code)
        if 'error' in result:
            if json_output:
                print(json.dumps(result, ensure_ascii=False))
            else:
                print(f"[FEHLER] {result['error']}")
            sys.exit(1)
        if json_output:
            print(json.dumps(result, indent=2, ensure_ascii=False))
        else:
            print(f"Imports gesamt: {result['total_imports']}")
            print(f"  import-Statements: {result['import_statements']}")
            print(f"  from-Statements: {result['from_statements']}")
            if result['duplicates']:
                print("\nDuplikate gefunden:")
                for dup in result['duplicates']:
                    print(f"  - {dup}")
        sys.exit(0)

    # Imports organisieren
    optimized, stats = organize_imports(code)

    if optimized is None:
        if json_output:
            print(json.dumps({'error': stats}, ensure_ascii=False))
        else:
            print(f"[FEHLER] {stats}")
        sys.exit(1)

    if json_output:
        output = {
            'success': True,
            'stats': stats,
            'file': filepath
        }
        if dry_run or from_stdin:
            output['optimized_code'] = optimized
        print(json.dumps(output, indent=2, ensure_ascii=False))
    else:
        if dry_run:
            print(f"[DRY-RUN] Wuerde {stats['imports_found']} Imports organisieren")
            print("-" * 40)
            print(optimized)
        elif from_stdin:
            print(optimized)
        else:
            backup_path = _write_organized_file(Path(filepath), code, optimized)

            print(f"[OK] {stats['imports_found']} Imports organisiert")
            print(f"     Backup: {backup_path}")


if __name__ == "__main__":
    main()
