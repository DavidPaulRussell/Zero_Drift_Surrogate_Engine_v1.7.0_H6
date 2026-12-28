# B01 — Rollback Register

| State-changing step | Checkpoint / backup | Rollback path | Verified? |
|---|---|---|---|
| Synthetic dataset generation | deterministic from config seed; `benchmarks/manifest.json` content hashes | delete `benchmarks/datasets/*` and rerun `src/run_b01.py`; hashes reproduce bit-exactly | Yes (3 replay runs) |
| Crystallized law / PNRG1 artifacts | `artifacts/law_umf.json`, `artifacts/law.pnrg1`, hashes in provenance/digest | regenerate from config + datasets; previous law remains in digest history | Yes (same digest) |
| QJournal epoch receipts | append-only JSONL with hash chain; per-run journal truncated at rollout start; backup copy used in tamper test | recover torn tail via `recover_truncated_tail()` or restore `.bak` verified copy | Yes (`validation/phase_5.json`) |
| ANOMALY_MELT halt | monitor stops Tier A mutation on threshold exceedance; law frozen | rollback to last verified epoch state from QJournal receipt chain; re-chart Plane 2 | Trigger verified; full state rollback procedure manual, not exercised end-to-end |
| WNT1 warrant | `artifacts/WNT1.bin/.sig/.pub` + digest | re-emit only from actual gate bits; never hand-edit | Yes (deterministic across replays) |
| Source vaults (Prompt Vault, Finished Future, v2.0 package) | read-only | no writes performed; no rollback needed | Yes (execution outputs live only under `execution/B01_*`) |
