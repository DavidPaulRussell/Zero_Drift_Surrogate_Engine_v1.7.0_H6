# B01 — Failure Cards (preserved failures, earliest unsupported assumption, fix, re-run scope)

All failures below occurred during this execution. Each is preserved per H3/RG6 with failing input/output, root cause, fix and the re-run scope.

### F-01 PNRG1 instruction size assertion
- **Failing output:** `AssertionError` on `PNRG1_INSTR_SIZE == 12` (format `<BBBBibx` is 10 B with explicit little-endian alignment).
- **Earliest unsupported assumption:** instruction size guess without computing struct layout.
- **Fix:** format changed to `<BBBBib3x` (12 B); header is 24 B; re-ran kernel/compiler tests.
- **Evidence:** `plane3_kernel/kernel.py`, `tests/test_b01.py::test_pnrg1_fixture_term_eval`.

### F-02 Latent dimension inflated by noise tail
- **Failing output:** energy threshold 0.999 on normalized observations selected d_r=5, closure leakage 0.20 and later a poor law; initial synthetic dynamics had weak excitation (x std 0.21/0.04/0.08) and small forcing amplitude.
- **Earliest unsupported assumption:** latent state was sufficiently excited in all 3 modes relative to sigma=1.5e-3 observation noise.
- **Fix:** redesigned fixture dynamics to a symmetric well-conditioned A0 with dyadic coefficients and strong dyadic forcing B0=[128,-80,104]/64; set SVD energy threshold to 0.995. Final fixture has d_r=3 with energy captured 0.99999 and holdout residual 0.008.
- **Evidence:** `benchmarks/datasets.py`, `config.json`, `validation/phase_1.json`.

### F-03 T4 fixture had no temporal relation
- **Failing output:** `fixture_T4_projection` rejected as T14 (r2=0.002, res=1.002).
- **Earliest unsupported assumption:** projecting i.i.d. rows once produced rows that were not linked by z_{t+1}=P z_t.
- **Fix:** fixture rebuilt as i.i.d. pairs (z_curr, z_next=P z_curr + 1e-6 noise); classifier now returns T4 with retraction_allowed True.
- **Evidence:** `rail_classifier/classifier.py::build_class_fixtures`, `validation/phase_1.json`.

### F-04 Ed25519 sign-bit byte position (intermittent signature failure)
- **Failing output:** ~1 in 5 signatures failed verification (`test4 False`, `checkpoint test False`), including RCP1 receipts (`all_sig_verified=False`) and WNT1.
- **Earliest unsupported assumption:** x-parity sign bit placed in byte 0 instead of the MSB of byte 31 of the little-endian y encoding (RFC 8032). RFC test vector 1 passed by coincidence (both sign bits zero).
- **Fix:** `_encodepoint` sets `b[31] |= 0x80`; multi-seed tests (12 seeds) and RFC vector pass; receipts and WNT1 verify True.
- **Evidence:** `abi/abi.py`, `tests/test_b01.py::test_ed25519_rfc_vector_and_multiple_seeds`, `validation/phase_3.json`.

### F-05 OVPP defect not monotone / greedy pruning removed true terms
- **Failing output:** backward min-coefficient pruning removed 6 of 8 columns and left a 2-term law with residual 19%; later forward-stage trace gave defect [0.0668, 0.0535, 0.0560] (not descending) with term_ratio weight 0.05.
- **Earliest unsupported assumption:** high sparsity weight and greedy backward removal would improve a composite defect.
- **Fix:** redefined OVPP schedule as three successive basis-refinement stages (linear-affine -> +input -> +bilinear) with weights {residual 0.85, closure 0.10, term 0.01}; final defect trace [0.04682, 0.02848, 0.01596] strictly descending; all 24 true terms retained (STLSQ gamma 0.002 prunes none).
- **Evidence:** `config.json`, `plane2_crystallizer/crystallizer.py`, `validation/phase_2.json`.

### F-06 ANOMALY_MELT false alarm on nominal validation data
- **Failing output:** with Delta_max=0.02, monitor fired at tick 725 (distance 0.0282) before the injected shift at tick 880.
- **Earliest unsupported assumption:** latent observation noise would stay below 0.02 infinity norm; projected noise peaked at 0.028.
- **Fix:** Delta_max set to 0.06 (margin above observed nominal max 0.028, far below post-shift divergence 40.1); re-run gives 0 pre-shift alarms and melt at tick 900, 20 ticks after the shift.
- **Evidence:** `config.json`, `validation/phase_3.json`.

### F-07 Non-autonomous drift control falsely admitted
- **Failing output:** `control_nonautonomous_rank1_drift` classified T1 admitted with holdout relative residual 0.0493.
- **Earliest unsupported assumption:** admission threshold 0.05 relative residual was tight enough.
- **Fix:** threshold set to 0.02; control rejected T14 E_closure (residual 0.0493) while positive fixture stays admitted (0.008).
- **Evidence:** `rail_classifier/classifier.py`, `config.json`, `validation/phase_1.json`.

### F-08 QJournal verify crashed on torn tail
- **Failing output:** `JSONDecodeError` in `QJournal.verify()` after a hard-killed child left a partial final line.
- **Earliest unsupported assumption:** every line in the journal parses as JSON.
- **Fix:** `verify()` catches invalid JSON and returns ok=False with line index (append still refuses corrupted journals; `recover_truncated_tail()` drops torn bytes). Crash suite passes all three cases.
- **Evidence:** `plane3_kernel/kernel.py`, `validation/phase_5.json`.

### F-09 Non-deterministic digest in QG1 replays
- **Failing output:** three replay digests differed; first diff was `stress_128/ticks_per_second`, second was `anomaly_monitor/journal` head/records (6 vs 12) because the monitor journal was appended across runs.
- **Earliest unsupported assumption:** wall-clock-derived throughput fields and reusable journal filenames were deterministic.
- **Fix:** throughput fields excluded from the deterministic digest; `projected_rollout` truncates an existing journal before writing. All three replays now produce digest `02e5b2b5...6040c7`, matching the final full run.
- **Evidence:** `src/run_b01.py`, `plane4_mf31rp/mf31rp.py`, `validation/qg1_replay.json`.

### F-10 Benchmark timing polluted by tracemalloc
- **Failing output:** single-thread benchmark reported 131.1 s / 1,000 ticks (131 ms/tick) because the timed run executed inside `tracemalloc`.
- **Earliest unsupported assumption:** tracemalloc overhead was negligible for Fraction-heavy code.
- **Fix:** timing and memory measurement separated; timed run without tracemalloc (9.08 s / 1,000 ticks), memory measured separately on a 2-epoch window (38,610 B traced peak). Final benchmark numbers are reported with scope.
- **Evidence:** `plane5_gates/gates.py`, `validation/phase_4.json`.

### F-11 T11 fixture lambda sign error and stochastic test non-invariance
- **Failing output:** KKT residual 3.68 on the "valid" T11 fixture (sign of lambda wrong); T10 fixture labelled T1/T4 due to raw matrix row-stochastic test not being invariant under latent rotation.
- **Fix:** lambda corrected to (A c - b)/(A A^T); T10 check uses affine simplex vertex images in original coordinates; T11 fixture passes KKT and is classified T11; bad-lambda fixture is denied T11.
- **Evidence:** `rail_classifier/classifier.py`, `tests/test_b01.py::test_kkt_fixture_expected_values`, `validation/phase_1.json`.
