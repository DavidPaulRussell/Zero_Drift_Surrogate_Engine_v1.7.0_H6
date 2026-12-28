# B01_Zero_Drift_Surrogate_Engine — Release README (v1.7.0 / H6)

**Copyright (C) 2026 RUSSELL PHILIP SMITHSON**  
**License:** GNU General Public License v3.0 (`GPL-3.0-or-later`) — see `LICENSE`, `COPYRIGHT`, and `NOTICE`.  
**Package Version:** `1.7.0` (`v1.7.0-neural-kits-hardened`, hardening revision `H6`, audit schema `neural-kit-audit/v7`)  
**Governance:** `PRODUCTION HOLD` remains in effect (original locked `README.md`, `SHA256SUMS.txt`, and build evidence are preserved untouched).

## Overview

`B01_Zero_Drift_Surrogate_Engine` combines:

1. **Core UMF8S-B01 Zero-Drift Surrogate Engine** (`abi/`, `benchmarks/`, `rail_classifier/`, `plane2_crystallizer/`, `plane3_kernel/`, `plane4_mf31rp/`, `plane5_gates/`, `src/`, `tests/test_b01.py`) — deterministic synthetic-fixture reference implementation and evidence pack.
2. **Neural Research Kits Sidecar** (`upgrades/neural_research_kits/`) — 12 vendored deterministic neural-circuit kits (`12/12 PASS`) with verified manifests and witness artifacts.
3. **Hardened Python Integration & Audit Layer** (`neural_research_kits/`, `tests/test_neural_kits.py`) — read-only CLI, zero-`exec` compiled/memoized Q31 affine evaluator (`CompiledAffineLaw`), strict manifest verification, AST-based security scanning, and full file-accounting audits.

## Quick Start

Requirements: Python 3.10+ (`numpy`, `pytest`, `pyyaml` for full test and YAML checks) and Node.js 18+ for the JavaScript kit adapter and JS syntax audit.

```sh
# Integration package CLI
python -m neural_research_kits version
python -m neural_research_kits verify
python -m neural_research_kits apply --quiet --check-stored
python -m neural_research_kits audit --summary
python -m neural_research_kits benchmark

# Test suites
python -m pytest -q tests/test_neural_kits.py
python -m pytest -q tests/test_b01.py
```

## Key Files

- `README.md` — Original locked B01 execution README (covered by `SHA256SUMS.txt`)
- `README_RELEASE.md` — Release-level overview, licensing, and usage guide (this file)
- `LICENSE` — Full GNU General Public License v3.0 text
- `COPYRIGHT` — Copyright `(C) 2026 RUSSELL PHILIP SMITHSON` and GPL-3.0 grant
- `NOTICE` — Attribution, integrity, and third-party vendored kit provenance notice
- `CHANGELOG.md` — Release history (`1.1.0` through `1.7.0` / `H6`)
- `HARDENED_LOCATION_AUDIT.md` & `hardened_location_audit.json` — Per-file SHA-256 and line-by-line audit artifacts
- `SHA256SUMS.txt`, `SHA256SUMS_NEURAL_UPGRADE.txt`, `SHA256SUMS_REPO_INTEGRATION.txt` — Integrity manifests

## License & Copyright

Copyright (C) 2026 RUSSELL PHILIP SMITHSON

This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public License as published by the Free Software Foundation, either version 3 of the License, or (at your option) any later version. See `LICENSE`, `COPYRIGHT`, and `NOTICE` for full terms and vendored-kit provenance notes.
