# Phase 0 Report — Trajectory Ingestion & Negative Controls

- Gate 0: **PASS** (`gate0_pass=True`).
- Positive trajectory: shape [1001, 16], content SHA-256 `ef930fdd206436886e9321a332768142f5189771335187941d8cae89c27ef44c`.
- Splits (chronological): {'crystallization': [0, 600], 'regime_shift_stress': [850, 1000], 'shift_tick_global': 880, 'validation_shadowing': [600, 850]}.
- Negative controls: control_gaussian_iid, control_shuffled_time, control_nonautonomous_rank1_drift, control_quadratic_closure_obstruction; all hashed and verified.
- Manifest verification: {'bad': [], 'checked': 5, 'ok': True}.
- Evidence: `benchmarks/manifest.json`, `benchmarks/datasets/*.npy`, `validation/phase_0.json`.
