# Neural Research Kits (Repository Integration Package)

Package version: **1.7.0** – release line **`v1.7.0-neural-kits-hardened`** (hardening revision H6).

This package exposes the additive neural research-kit upgrade as a normal Python
library for this repository. The canonical kit runtime, vendored data, witnesses
and reports remain untouched under:

`upgrades/neural_research_kits/`

No original build file, digest, gate label, or `SHA256SUMS.txt` entry was modified.

## Requirements

- Python 3.10+ (standard library for this package; `pytest` for tests; `numpy` for original `tests/test_b01.py`)
- Node.js 18+ for running the JavaScript kit adapter and JS syntax audit
- No npm/pip packages are needed by the kit runtimes themselves

Node is resolved from `NEURAL_KITS_NODE` first, then `PATH`.

## Quick start

```python
from neural_research_kits import (
    apply_all, stable_digest, CompiledAffineLaw, GenericAffineLaw,
    build_context, integration_matrix, audit_repository,
    verify_vendor, verify_original_manifest,
)

assert verify_vendor()["ok"]
assert verify_original_manifest()["ok"]
assert audit_repository()["ok"]

app = apply_all()                     # runs the read-only 12-kit Node adapter
print(app["kits_passed"], app["kits_failed"], stable_digest(app))

law = CompiledAffineLaw()             # optional drop-in affine evaluator
generic = GenericAffineLaw()
assert law.evaluate((123, -456), 789) == generic.evaluate((123, -456), 789)
```

## CLI

```sh
python -m neural_research_kits version
python -m neural_research_kits verify
python -m neural_research_kits apply --quiet --check-stored
python -m neural_research_kits audit --summary
python -m neural_research_kits audit --files > audit_files.json
python -m neural_research_kits matrix
python -m neural_research_kits context
python -m neural_research_kits benchmark
```

`verify`, `apply`, and `audit` are read-only and do not rewrite tracked sidecar
reports. To regenerate sidecar reports manually (timing values will change), run
the canonical scripts in `upgrades/neural_research_kits/` from that directory:

```sh
python apply_kits.py
node apply_kits.js
```

## Original build test suite in a standalone repository

`tests/test_neural_kits.py` is standalone and needs only Python + Node. For B01,
`tests/test_b01.py` is also self-contained (requiring `numpy` and `pytest`) and
runs directly in CI alongside `tests/test_neural_kits.py`.

## Files

- `runner.py` - package API around the sidecar adapter, strict manifest checks and stable digests
- `affine.py` - zero-`exec` compiled/memoized affine evaluator with strict validation, parity and benchmark helpers
- `audit.py` - end-to-end static parser/integrity audit (`neural-kit-audit/v7`) and Markdown report renderer
- `bindings.py` - build profile, per-kit integration matrix and capability hooks
- `__main__.py` - read-only CLI
- `PROVENANCE.md` - source kit provenance, hashes and redistribution note
- `INTEGRATION_MATRIX.md` - per-build mapping matrix for all 12 kits + affine evaluator
- `../HARDENED_LOCATION_AUDIT.md`, `../hardened_location_audit.json` - generated per-location end-to-end line-by-line audit report and file records
- `../CHANGELOG.md` - repository integration change record

## Optional integration policy

All hooks in this package are optional and opt-in. The original build path remains
the default and reproducible reference path. The affine evaluator is a drop-in
candidate for the B01/B02 reference law interface; other kits expose bounded
domain hooks documented in `INTEGRATION_MATRIX.md` and must be validated per
build before enabling in a runtime path.

## Hardened revision notes (1.7.0 / H6 + prior H5/H4/H3/H2/H1)

- **H6 (`1.7.0`, schema `neural-kit-audit/v7`)**:
  - Opt-in `ignore_missing_pycache` handling in `verify_sha_manifest()` for the
    locked original `SHA256SUMS.txt` so clean checkouts verify cleanly across
    Python versions while transparently recording absent `__pycache__/*.py[co]`
    entries and still hash-checking all 198 real files and any present `.py[co]`.
  - Eliminated dynamic `exec()` in `CompiledAffineLaw` in favor of a pre-folded
    pure-Python closure; added strict integer/2-element validation on
    `evaluate()` / `evaluate_uncached()` and zero-division guards in `benchmark()`.
  - Replaced substring Python security scanning with AST-based call/keyword
    inspection (eliminating false positives while reporting exact line numbers)
    and added comment-aware JS scanning.
  - Added cross-document version/revision consistency checks and unified strict
    JSON loading (`NaN`/`Infinity` and duplicate-key rejection) across all
    integration modules.
- **H5 (`1.6.0`, schema `neural-kit-audit/v6`)**: Added duplicate-content
  detection, security pattern scanning, empty-file detection, line-ending
  consistency, all-Markdown link checks, cross-manifest sidecar consistency,
  and long-line detection.
- **H4 (`1.5.0`, schema `neural-kit-audit/v5`)**: Complete file-accounting
  coverage across all four SHA-256 manifests (`accounted_by`), strict JSONL
  blank-line rejection and strict CSV parsing (`strict=True`).
- **H3 (`1.4.0`, schema `neural-kit-audit/v4`)**: Per-file SHA-256 digests and
  line metrics, UTF-16-BOM log line-auditing, strict Python byte-compile,
  unique-key YAML loader, and strict manifest collision/control-char checks.
- **H1–H2 (`1.2.0–1.3.0`)**: End-to-end static audit, per-location audit
  reports, strict manifest/vendor/adapter validation, and hardened CI workflow.

## Honest scope

The kits are bounded deterministic offline neural-circuit experiments. They do
not establish general intelligence, general language or physics competence, or
unqualified research claims. Active-learning results are conditional on the
kit's candidate family and bounded audit. The affine layer is a Python
specialization/memoization; no native or hardware acceleration is claimed.

Original gate statuses, 0-satisfied-card status and PRODUCTION HOLD remain
unchanged. See `PROVENANCE.md` before redistributing any vendored kit code —
the supplied kit folders contain no `LICENSE` file.

## License & Copyright

Copyright (C) 2026 RUSSELL PHILIP SMITHSON

Licensed under the GNU General Public License v3.0 (`GPL-3.0-or-later`).
See `../LICENSE`, `../COPYRIGHT`, `../NOTICE`, and `../README_RELEASE.md` for full terms.
