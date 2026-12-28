# Neural Research Kit Upgrade Layer

This directory upgrades the enclosing build location with the 12 supplied research kits
(Experiment 01-14 subset) as an additive layer. Nothing in the original build was modified.

## Contents

- `vendor/` - minimal self-contained offline Node.js kit runtimes, data models and READMEs,
  plus `vendor_manifest.json` recording original kit path, bytes and SHA-256 for every file.
- `apply_kits.js` - Node.js adapter: verifies vendored files, applies all 12 kits to
  build-derived deterministic inputs, checks exact kit invariants/teacher parity, prints JSON.
- `apply_kits.py` - Python orchestrator: verifies original build checksums and vendor hashes,
  runs `apply_kits.js`, runs a bit-exact affine-law performance benchmark, and writes reports.
- `kit_application.json` - full per-kit application output and witnesses.
- `upgrade_results.json` - stable correctness and integrity summary (no timings).
- `performance_report.json` / `PERFORMANCE_REPORT.md` - host-local timing measurements.
- `ABILITY_REPORT.md` - human-readable evidence summary for all 12 kits.
- `SHA256SUMS_UPGRADE.txt` - checksums for files in this directory.
- At the build root: `NEURAL_UPGRADE.md` and `SHA256SUMS_NEURAL_UPGRADE.txt`.

## Run

Requires Node.js 18+ and Python 3.10+ (standard library only; no npm/pip installs).

```sh
python apply_kits.py
```

For kit checks only:

```sh
node apply_kits.js
```

## Kit list

1. Formula-Neural (Experiment 02) - exact integer polynomial to neural arithmetic
2. Sentence-Network (Experiment 03) - phrase classification and committed transitions
3. Event-Memory (Experiment 05) - learned event circuits and gated firing
4. Neural-Memory-Discovery (Experiment 07) - compiled memory-question circuit
5. Neural-Memory-Research (Neural-Memory) - rank-limited recurrent association memory
6. Question-Circuit (Experiment 08) - question selection and calibrated reader network
7. Neural-Action (Experiment 09) - learned board action evaluation with teacher parity
8. Neural-Connection (Experiment 10) - compiled connection graph with scene-teacher parity
9. Neural-Memory-Growth (Experiment 11) - recurrent memory growth and shared transfer
10. Neural-Variable (Experiment 13) - induced-variable runtime across learned graphs
11. Active-Neural (Experiment 12) - active bounded-audit fitting and compiled circuit runs
12. Ownership-Neural (Experiment 14) - ownership language binding and owner inference

## Honest scope

All kit code is local, offline, deterministic JavaScript and mathematically bounded. The kits
do not provide general language or physics competence, and the active-learning result is
conditional on the kit's candidate family and bounded audit. The performance benchmark
measures a Python affine-law specialization/memoization on this host; no native or hardware
speedup is claimed. Original build gates, 0-satisfied-card status, source vaults and the
deliverables package are untouched, and PRODUCTION HOLD remains in force.
