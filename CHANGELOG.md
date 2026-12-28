# Changelog - B01_Zero_Drift_Surrogate_Engine

## [1.7.0-neural-kits-hardened] - Clean-checkout manifest hardening, zero-exec affine & AST security audit (H6)

### Added

- Opt-in `ignore_missing_pycache` parameter on `verify_sha_manifest()` (enabled
  by default only in `verify_original_manifest()` and for `SHA256SUMS.txt` in
  `audit_repository()`), transparently recording absent ephemeral
  `__pycache__/*.py[co]` bytecode entries in `ephemeral_skipped` while strictly
  verifying all 198 real original build files and any present `.py[co]` file
  without modifying the locked `SHA256SUMS.txt`.
- AST-based Python security scanner (`_scan_python_security`) in
  `neural_research_kits/audit.py` detecting actual calls to `eval`, `exec`,
  `__import__`, `os.system`, unsafe `pickle`/`yaml.load`, and
  `subprocess.*(..., shell=True)` with line numbers, plus comment-aware
  JavaScript scanning.
- Cross-document version/revision consistency check (`version_consistency_ok`)
  verifying `CHANGELOG.md`, `neural_research_kits/README.md`,
  `neural_research_kits/PROVENANCE.md`, and
  `neural_research_kits/INTEGRATION_MATRIX.md` stay synchronized with
  `PACKAGE_VERSION` and `HARDENING_REVISION`.
- Deterministic `render_location_audit_markdown()` helper exported from
  `neural_research_kits`.
- Expanded `tests/test_neural_kits.py` to 17 tests covering H6 pycache manifest
  strictness, zero-`exec` compiled affine evaluation, strict integer/length
  evaluation input validation, AST security precision, and version consistency.

### Changed

- Package version bumped to `1.7.0`; release line `v1.7.0-neural-kits-hardened`
  (hardening revision `H6`; audit schema `neural-kit-audit/v7`).
- Replaced dynamic `exec()` in `CompiledAffineLaw` with a pre-folded
  pure-Python closure (`_make_fast_eval`), keeping `compile_source()` for
  deterministic source inspection and adding strict integer/2-element input
  validation plus zero-division guards in `benchmark()`.
- Unified strict JSON loading (`_json_loads_strict`, rejecting duplicate keys
  and `NaN`/`Infinity`) across `runner.py`, `affine.py`, `bindings.py`, and
  `audit.py`, and reused `verify_sha_manifest()` for integration manifest checks.
- Normalized line endings across integration package/test/doc files to LF and
  updated `.github/workflows/ci.yml` to run self-contained `tests/test_b01.py`
  alongside `tests/test_neural_kits.py` across Python 3.10, 3.11, and 3.12.
- Sidecar (12/12 kits) and original build files/evidence remain untouched.

## [1.6.0-neural-kits-hardened] - Security, duplicate-content & cross-manifest audit (H5)

### Added

- Duplicate-content detection, security pattern scanning, empty-file detection,
  line-ending consistency checks, all-Markdown local link checks,
  cross-manifest sidecar consistency checks, and long-line detection (`>1000`
  chars) in `neural_research_kits/audit.py`.
- Audit schema bumped to `neural-kit-audit/v6` and package version to `1.6.0`
  (hardening revision `H5`); 14th repository test added for H5 audit fields.

### Changed

- Package version bumped to `1.6.0`; release line `v1.6.0-neural-kits-hardened`
  (hardening revision `H5`).
- Sidecar (12/12 kits) and original build evidence remain untouched.

## [1.5.0-neural-kits-hardened] - Full file-accounting coverage audit (H4)

### Added

- Full file-accounting check: every audited file must be covered by one of the
  four SHA-256 manifests (original build, sidecar-root, sidecar-inner,
  integration) or be a declared manifest root/generated audit artifact; any
  unaccounted file is a blocking issue.
- Per-file `accounted_by` provenance record in `hardened_location_audit.json`
  and a "Covered by" column in `HARDENED_LOCATION_AUDIT.md`.
- `file_accounting` report section with accounted/unaccounted counts and
  coverage-by-manifest totals; audit schema bumped to `neural-kit-audit/v5`.
- Strict JSONL blank-line rejection and strict CSV reader (`strict=True`).
- New 13th repository test verifies file-accounting coverage, manifest path
  lists and all four manifest coverage sources.

### Changed

- Package version bumped to `1.5.0`; release line `v1.5.0-neural-kits-hardened`
  (hardening revision `H4`).
- `verify_sha_manifest()` now exposes its validated `paths` list for reuse.
- Sidecar (12/12 kits) and original build evidence remain untouched.

## [1.4.0-neural-kits-hardened] - Per-file digest + line-metric audit hardening (H3)

### Added

- Every per-file audit record now carries a full SHA-256 digest and line-level
  metrics: encoding (`utf-8`, `utf-8-bom`, `utf-16-le`, `utf-16-be`, `binary`),
  trailing-whitespace lines, non-ASCII lines, zero-width-character lines and
  maximum line length.
- UTF-16-BOM `.log` files that decode cleanly are now line-audited instead of
  being skipped; undecodable/binary files are explicitly marked `binary-skipped`
  with their SHA-256 digest.
- Strict Python byte-compile check (`compile(..., dont_inherit=True)`) added on
  top of AST parsing, and unique-key YAML loading rejects duplicate YAML keys.
- Strict SHA-256 manifest parsing now also rejects blank lines, control
  characters, path components ending in dot/space, and case-insensitive path
  collisions; the integration manifest check uses the same strict parser.
- Per-location Markdown audit table adds encoding, line metrics and full
  SHA-256 digest columns; new 12th repository test verifies every file record's
  byte count and SHA-256 digest against disk and checks manifest strictness.

### Changed

- Package version bumped to `1.4.0`; release line `v1.4.0-neural-kits-hardened`
  (hardening revision `H3`).
- Audit schema bumped to `neural-kit-audit/v4`.
- Sidecar (12/12 kits) and original build evidence remain untouched.

## [1.3.0-neural-kits-hardened] - Per-location hardened audit revision (H2)

### Added

- Per-location end-to-end line-by-line audit artifacts:
  `HARDENED_LOCATION_AUDIT.md` and `hardened_location_audit.json`, covering every
  file with type, bytes, line count, line-ending style, per-line NUL/control/tab
  checks, parse/check status and warnings.
- `python -m neural_research_kits audit --files` and per-file line totals by kind.
- Integration manifest coverage for the generated per-location audit reports.
- Repository test suite expanded to 11 tests per build (audit artifact validation).

### Changed

- Package version bumped to `1.3.0`; release line `v1.3.0-neural-kits-hardened`
  (hardening revision `H2`).
- Hardened vendor manifest `bytes`/`sha256` field type validation.
- Sidecar (12/12 kits) and original build evidence remain untouched.

## [1.2.0-neural-kits-hardened] - Hardened audit revision (H1)

### Added

- `neural_research_kits/audit.py` and `python -m neural_research_kits audit`
  end-to-end static audit (JSON/JSONL duplicate-key and non-standard constant
  rejection, Python AST, JS syntax, YAML workflow checks, Markdown fences/links,
  CSV shape, all SHA manifests, sidecar evidence consistency).
- Strict SHA-256 manifest parser (`verify_sha_manifest`) rejecting malformed lines,
  duplicate paths, absolute/traversal paths, missing files and hash mismatches.
- Strict affine term/cache/input validation and bounded-cache tests.
- Hardened CI template: quoted YAML `"on"` key for YAML 1.1 safe parsing,
  read-only permissions, concurrency/timeout limits and audit step.
- Expanded repository test suite to 10 tests per build.

### Changed

- Package version bumped to `1.2.0`; release line `v1.2.0-neural-kits-hardened`
  (hardening revision `H1`).
- Sidecar (12/12 kits) and original build evidence remain untouched.

## [1.1.0-neural-kits] - Repository integration baseline

### Added

- Additive neural research-kit sidecar at `upgrades/neural_research_kits/` with all 12
  supplied kits applied (12/12 PASS), full witnesses, vendored provenance and integrity manifests.
- First-class Python integration package `neural_research_kits/` exposing:
  - `apply_all()`, manifest verification, evidence consistency checks and stable output digests;
  - optional `CompiledAffineLaw` drop-in evaluator and parity/benchmark helpers;
  - build profile, integration matrix and optional hook bindings;
  - read-only CLI `python -m neural_research_kits`.
- Repository integration tests at `tests/test_neural_kits.py`.
- Cross-platform CI template at `.github/workflows/ci.yml` (Python 3.10+/Node 18+).
- Integration matrix `neural_research_kits/INTEGRATION_MATRIX.md`, provenance
  `neural_research_kits/PROVENANCE.md`, and checksum manifest
  `SHA256SUMS_REPO_INTEGRATION.txt`.

### Unchanged

- All original build files, original `SHA256SUMS.txt`, original gate statuses, honest
  PARTIAL/BLOCKED/OPEN labels, 0-satisfied-card status and PRODUCTION HOLD.
- No native/hardware acceleration or unrestricted capability claims are added.

### Optional dependency

- Node.js 18+ is required only to execute the vendored JavaScript kit adapter.
  Python package verification/tests skip Node adapter tests with an explicit reason
  when Node is unavailable.

### Standalone repository note

- `tests/test_neural_kits.py` is standalone. The original build tests for
  B03-B41/MSA-MSE import the shared `_framework` package and read workspace assets
  (`work/specs.json`, `attachment_extracted/`, deliverables package). The CI
  template runs the original full suite conditionally when those assets are
  restored (or `UMF8S_WORKSPACE` is set); B01/B02 original tests are self-contained.
