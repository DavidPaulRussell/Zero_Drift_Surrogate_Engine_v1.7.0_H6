# Phase 3 Report — Exact Execution & MF31-RP Rolling Shadowing

- Gate 3: **PASS** (`gate3_pass=True`).
- Epoch selection: [(10, 368), (25, 876), (50, 1722), (100, 3418)] -> chosen K=50.
- Lipschitz L_K=0.000521121 < 1; delta=4.768372e-07; ceiling=4.770858e-07; measured divergence=4.601905e-07; strictly below=True.
- Peak bit-width projected=1722 (< 2048 selection ceiling, < 4096 hard cap); 1000-tick rollout peak=1723; all Ed25519 signatures verified=True; QJournal ok=True.
- ANOMALY_MELT: pre-shift false alarms=0; melt global tick=900, 20 ticks after shift (<=2 epochs=True).
- Evidence: `validation/phase_3.json`, `artifacts/qjournal_1k.jsonl`, `artifacts/qjournal_monitor.jsonl`.
