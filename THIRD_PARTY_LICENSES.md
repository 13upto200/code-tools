# Third-Party Licenses & Software Bill of Materials (SBOM)

**Project:** `code-tools` (`13upto200/code-tools`)  
**Status:** Certified Open Source (MIT)  
**Audit Date:** 2026-09-19  
**Specification Level:** Level 1 Compliant (Strict Invariant Tracking)

---

## 1. Overview & Licensing Policy

`code-tools` is released under the permissive **MIT License**. The project enforces strict software bill of materials (SBOM) and data governance standards:
- **Zero Required External Runtime Dependencies:** The core application and all 8 analysis/editing tools depend exclusively on the Python Standard Library (`ast`, `argparse`, `tokenize`, `difflib`, `subprocess`, `re`, `pathlib`, `hashlib`, `json`).
- **Zero-Copyleft Contagion Guarantee:** The toolchain does not link against, vendor, or dynamically depend on any copyleft (GPL, AGPL, SSPL) libraries.
- **Unprivileged Execution (`RunAsInvoker`):** Operates entirely within standard unprivileged user space; no root/administrator elevation required.
- **100% Local Boundaries (Zero-Egress):** All code analyses, structural edits, import checks, and snippet generations occur strictly on the local host with zero network sockets and zero telemetry.

---

## 2. Direct Runtime Dependencies

| Package | Version Range | License (SPDX) | Primary Use Case | Project Home / Repository |
|---|---|---|---|---|
| **Python Standard Library** | `>=3.10` | `PSF-2.0` | Core language runtime, AST engine, tokenization & CLI parsing | https://www.python.org/ |

*Core runtime dependency count: **0 external packages**.*

---

## 3. Optional Dependencies (`[fixes]`)

These packages are strictly optional and only loaded when explicitly invoked via `--encodingfix on` or `--emojifix on`:

| Package | Version Range | License (SPDX) | Purpose | Project Home / Repository |
|---|---|---|---|---|
| **`ftfy`** | `>=6.2.0` | `Apache-2.0` | Unicode / mojibake encoding text recovery | https://github.com/rspeer/python-ftfy |
| **`emoji`** | `>=2.10.0` | `Apache-2.0` | Emoji normalization & scan support | https://github.com/carpedm20/emoji |

---

## 4. Development, Build & Test Toolchain

These dependencies are utilized strictly for development, automated contract testing, formatting, and packaging. They are **not** shipped as runtime requirements for end users.

| Package | Version Range | License (SPDX) | Purpose |
|---|---|---|---|
| **`setuptools`** | `>=77.0` | `MIT` | PEP 517 / PEP 621 build backend |
| **`wheel`** | `>=0.40.0` | `MIT` | PEP 427 wheel distribution packaging |
| **`pytest`** | `>=7.4.0` | `MIT` | Automated unit, metadata, and contract test runner |
| **`ruff`** | `>=0.4.0` | `MIT` / `Apache-2.0` | Python linter and code quality validator |

---

## 5. Governance & Invariant Compliance Matrix

| Invariant ID | Requirement | Compliance Status | Technical Verification |
|---|---|---|---|
| **`INV-LOCAL-01`** | Zero-Copyleft Contagion | **VERIFIED** | 100% MIT / Apache-2.0 / PSF-2.0 dependencies. |
| **`INV-LOCAL-02`** | Non-Elevation (`RunAsInvoker`) | **VERIFIED** | Pure user-space Python CLI and file operations. |
| **`INV-LOCAL-03`** | Zero-Egress / Local-First | **VERIFIED** | Zero outbound network calls; 100% local AST operations. |
| **`INV-LOCAL-04`** | Non-Destructive Mutation Defaults | **VERIFIED** | `--test` writes sibling files; `--save` generates unique backups. |
| **`INV-LOCAL-05`** | Statutory Disclaimer | **VERIFIED** | § 521 BGB gratuitous open-source notice in documentation. |

---

## 6. License Texts Summary

### MIT License (`code-tools`)
All internal project code and documentation are released under the MIT License (see [`LICENSE`](LICENSE)).

### Python Software Foundation License Version 2 (`Python Standard Library`)
Copyright (c) 2001-2026 Python Software Foundation. All rights reserved. Licensed under the PSF License Agreement.

### Apache License 2.0 (`ftfy`, `emoji`, `ruff`)
Licensed under the Apache License, Version 2.0 (the "License"); you may not use this file except in compliance with the License. You may obtain a copy of the License at http://www.apache.org/licenses/LICENSE-2.0.
