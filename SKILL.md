---
name: code-tools
version: 0.1.1
type: skill
author: Lukas Geiger
created: 2026-06-19
updated: 2026-12-08
anthropic_compatible: true
dependencies:
  tools:
    - python
  services: []
  protocols: []
description: >
  Use the standalone zero-dependency Python coding tools for structural Python
  editing, LLM context extraction, import diagnostics, and offline code analysis.
---

# code-tools

Use this module when you need a plain Python CLI or importable offline implementation for code analysis and structural editing:

- `python_cli_editor.py` structural editing with backups and edit/merge flow
- `pycutter.py` class/function context extraction for LLM review
- offline import diagnosis or indentation checks
- importable pure-Python analyzers without Node.js or external runtime dependencies

## Startup

1. Read `README.md` or `README_de.md`.
2. List tools:

```bash
python -m code_tools.cli list
```

## Safe Use

- Treat file-modifying commands as explicit operator actions.
- Use preview, dry-run or test modes where available before `--save`.
- `import-diagnose` imports target-project modules in isolated subprocesses;
  imported top-level code can still access the current environment and cause side effects.
- Do not run broad recursive checks over user directories unless the target path is explicit.
