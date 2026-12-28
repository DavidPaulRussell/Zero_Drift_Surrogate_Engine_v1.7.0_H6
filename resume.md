# B01 — Resume Guide

**Last completed step:** full reference pipeline executed; digest `02e5b2b56a97faac59e5f0eff641470d429214ce37603424fe8952cfed6040c7`; 16 tests pass; preflight PASS (17/18; c11 compiler informational fail); Gates 0-3 PASS; Gate 4 PARTIAL; Gate 5 OPEN.

## Reproduce from scratch (Windows x64, Python 3.15 + numpy)
```
cd execution/B01_Zero_Drift_Surrogate_Engine
python src/run_b01.py                 # full run (~75 s incl. benchmarks)
python src/qg1_replay.py              # 3 cold replays -> validation/qg1_replay.json
python src/hardening_b01.py           # Phase 5 crash tests + stress summary
python src/preflight_b01.py           # preflight/report.json
python -m pytest tests/test_b01.py -q # 16 tests
python src/write_reports.py           # regenerate this report set
```

## Resume after interruption
- QJournal: `plane3_kernel.kernel.QJournal(path).verify()`; if a torn tail exists, call `recover_truncated_tail()` (drops torn bytes) or restore the verified `.bak` copy; then resume append. Tested in `validation/phase_5.json`.
- Datasets/law are deterministic from `config.json`; delete `artifacts/`, `validation/` and rerun `src/run_b01.py` to regenerate identical digest (verified by 3 replay runs).
- Do NOT edit `fixtures/expected.jsonl`, thresholds in `config.json`, or recorded expectations after a run; if a threshold must change, record it in `decisions.md` and `failure-cards.md` and re-run all affected checks.

## Next entry point
Open `handoff.md` and `next-iteration-plan.md`. Do not start B02 until the user confirms B01 is acceptable; open items for B01 are listed in `next-iteration-plan.md`.
