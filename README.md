# B01 Execution Folder — UMF8S-B01 Zero-Drift Surrogate Engine

**Status:** reference implementation executed on synthetic fixture; **PRODUCTION HOLD remains**.
**Digest:** `02e5b2b56a97faac59e5f0eff641470d429214ce37603424fe8952cfed6040c7` · **WNT1 bits:** {'QG1': False, 'QG2': True, 'QG3': True, 'QG4': True} · **Gates:** 0-3 PASS, 4 PARTIAL, 5 OPEN/BLOCKED · **Tests:** 16 passed · **Preflight:** PASS (17/18).

## Read first
1. `handoff.md` — status, open items, next executor checklist
2. `results.md` — all numbers and claim calibration
3. `spec-scope.md` — scope, inapplicable operations, non-claims
4. `limitations.md` — what is not claimed
5. `decisions.md` — implementation choices and rejected alternatives
6. `task-evidence.md` — phase evidence + anchor card triage
7. `dossier/` — flattened evidence pack

## Run it
```
python src/run_b01.py            # pipeline + benchmarks
python src/qg1_replay.py         # 3 cold replays (bit-exact Windows)
python src/hardening_b01.py      # Phase 5 crash tests + stress summary
python src/preflight_b01.py      # preflight
python -m pytest tests/test_b01.py -q
python src/write_reports.py      # regenerate reports
```

## Layout
- `abi/` — ABI header (PRP1 80 B, WNT1 96 B, RCP1 96 B) + pure-Python ABI/Ed25519
- `benchmarks/` — dataset generator, manifest, datasets
- `rail_classifier/` — 8S rail classifier (T1, T4, T10, T11, T14 subset)
- `plane2_crystallizer/` — SVD/Krylov closure, STLSQ/OVPP, Q31, compiler29/51, PNRG1
- `plane3_kernel/` — U-FORMAT/PNRG1 exact evaluator, QJournal
- `plane4_mf31rp/` — epoch selection, projections, shadowing, RCP1 chain, ANOMALY_MELT
- `plane5_gates/` — QG2, QG4 witnesses, benchmarks, WNT1
- `artifacts/` — law_umf.json, law.pnrg1, WNT1, QJournals
- `validation/` — phase JSON + reports, qg1 replay
- `verification/` — replay run dirs, crash injection, logs
- `registry/`, `contract/`, `fixtures/`, `preflight/` — RG1-RG3 artifacts
- `dossier/` — flattened evidence copies
