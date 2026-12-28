# B01 — Execution Results (UMF8S-B01, reference implementation v1.0.0)

**Digest:** `02e5b2b56a97faac59e5f0eff641470d429214ce37603424fe8952cfed6040c7` (also reproduced bit-exactly by all 3 QG1 replay runs)
**Status:** Prepared reference implementation EXECUTED on the synthetic fixture; **PRODUCTION HOLD remains**; Gate 4 PARTIAL; Gate 5 OPEN/BLOCKED.

| Gate | Status | Evidence / reason |
|---|---|---|
| Gate 0 | **PASS** | dataset hashes verified; 4 negative controls distinct and rejected |
| Gate 1 | **PASS** | T14 controls 4/4 rejected with E_closure; admitted candidate tagged T1 (bilinear input) with residual witness; fixtures T4/T10/T11/T14 as expected; bad-KKT denied T11 |
| Gate 2 | **PASS** | PNRG1 324 B <= 4096; compiler51 typing ok, 0 dynamic fallbacks; U-FORMAT valid; rho(A0)=0.8306 <= 1.01 |
| Gate 3 | **PASS** | K=50; measured exact-vs-projected divergence 4.602e-07 < ceiling 4.771e-07; 1,000-tick projected peak 1723 bits; SCA76 1e5-tick peak 521 bits; ANOMALY_MELT at tick 900 (20 ticks post-shift) |
| Gate 4 | **PARTIAL - NOT PASSED** | WNT1 emitted and signed with QG2/QG3/QG4 bits set; QG1 bit 0 because Linux target NOT_EXECUTED (Windows 3x replay PASS). Gate requires QG1-QG4 all set. |
| Gate 5 | **OPEN / BLOCKED** | QJournal crash suite PASS; SCA76 stress fixture PASS; C11 inner FMA port, `<10 us` IPC latency (SCA73), and Linux target BLOCKED/NOT_EXECUTED (no C compiler). |
| RG0 | PASS | spec-scope.md, decisions.md; inapplicable ops recorded; non-claims stated |
| RG1 | PASS (with flag) | registry/sources.jsonl, source-register.md; external URLs remain PRIMARY_SOURCE_UNVERIFIED |
| RG2 | PASS | contract/boundary.schema.json, contract/errors.json; invalid-input errors defined and tested (explicit zero rejected) |
| RG3 | PASS | fixtures/expected.jsonl (18 fixtures), preflight/report.json PASS 17/18 (only c11 compiler informational fail) |
| RG4 | PASS | mechanism-design.md, task-evidence.md, src/, config.json, deterministic digest |
| RG5 | PASS | 3x cold replay bit-exact on Windows; QJournal chain + Ed25519 verified; crash-kill recovery tested; resume.md |
| RG6 | **PARTIAL** | independent reference checks (exact Fraction Penrose/Woodbury, direct-law VM comparison, negative controls) pass; failures preserved in failure-cards.md; BUT no separate independent implementer/verifier and D-04 taxonomy subset + D-07 declared PNRG1 layout remain open |
| RG7 | **PARTIAL** | H1-H6, threat model, rollback register, limitations complete for tested scope; C11 port and Linux target open |
| RG8 | PASS | dossier/, handoff.md, next-iteration-plan.md, build-receipt.json with statuses and open owners |
| **PRODUCTION HOLD** | **REMAINS** | Gates 4/5 and RG6/RG7 are not fully cleared |


## Phase 0 — Datasets and negative controls

- Synthetic positive trajectory: 16D observations from a 3D exact-dyadic bilinear system (seed 20261115, T=1000, sigma=0.0015); chronological split 600 crystallization / 250 validation shadowing / 150 regime-shift stress; injected regime shift at global tick 880.
- Normalization affine metadata fitted on crystallization window only and recorded in `benchmarks/manifest.json`.
- 4 negative controls generated and hashed: `gaussian_iid`, `shuffled_time`, `nonautonomous_rank1_drift`, `quadratic_closure_obstruction`.
- Manifest verification: ok=True, checked=5.

## Phase 1 — Rail classification

Positive benchmark: **T1** (bilinear_input), admitted=True, retraction_allowed=False, typed_error='', eta_ind=6.7e-05, d_r=3.
Diagnostics: r2_train=0.99996, r2_holdout=0.99993, holdout_rel_residual=0.00816, spectral_radius_A0=0.8306, bilinear_norm=0.1557.
A residual witness is attached because T1 has bilinear input terms (Theorem J retraction applies only to T4 and pure-linear T1 with dim <= 3x3).

### Negative controls (all rejected as T14 with E_closure)

| Control | Label | Admitted | Typed error | R2 train | R2 holdout | Holdout rel residual | eta_ind |
|---|---|---|---:|---:|---:|---:|---:|
| control_gaussian_iid | T14 | False | E_closure | 0.0280 | -0.0341 | 1.0169 | 1.034123 |
| control_nonautonomous_rank1_drift | T14 | False | E_closure | 0.9974 | 0.9976 | 0.0493 | 0.00243 |
| control_quadratic_closure_obstruction | T14 | False | E_closure | 0.9855 | -0.2059 | 1.0981 | 1.20589 |
| control_shuffled_time | T14 | False | E_closure | 0.0060 | -0.0645 | 1.0318 | 1.064524 |

### Class fixtures (independent synthetic cases)

| Fixture | Label | Admitted | Retraction allowed | Expected | Expectation met |
|---|---|---|---:|---|---|
| fixture_T10_markov | T10 | True | False | T10 | True |
| fixture_T11_bad_kkt | T4 | True | True | T1_T11_claim_rejected | True |
| fixture_T11_optimisation | T11 | True | False | T11 | True |
| fixture_T14_quadratic | T14 | False | False | T14 | True |
| fixture_T4_projection | T4 | True | True | T4 | True |

## Phase 2 — Crystallization

- Latent: d_r=3, energy captured=0.99997756; readout R2=0.99999505.
- Krylov-SVD closure: [{'k': 0, 'rel_residual': 0.007007533, 'rho_k': 0.0, 'rows_P': 3, 'terminated': True}] (terminated at k=0 because P_0=orth(C) spans the 3D latent space; closure leakage 0).
- OVPP defect descent across successive basis refinements (weights: {'closure_leak': 0.1, 'residual': 0.85, 'term_ratio': 0.01}):
  strict_descent=True, trace=[0.046815549, 0.028484386, 0.015956403]; STLSQ gamma=0.002, pruned=False.

| alpha | stage | terms | defect | rel residual | closure leak | term ratio |
|---:|---|---:|---:|---:|---:|---:|
| 0 | S0_linear_affine | 4 | 0.046816 | 0.049195 | 0.0 | 0.5 |
| 1 | S1_add_input_terms | 5 | 0.028484 | 0.026158 | 0.0 | 0.625 |
| 2 | S2_add_bilinear_terms | 8 | 0.015956 | 0.007008 | 0.0 | 1.0 |

- Quantization (Q31 dyadic): 24 terms, max abs error 1.886e-05, b values [8, 11, 12, 13, 14, 15], max |p|=45881; reduced, nonzero coefficients only.
- Spectral radius A0 = 0.830632 <= 1 + 0.01 (spectral_ok=True).
- PNRG1: 324 B (limit 4096), 24 terms, 25 instructions; U-FORMAT valid=True; compiler29 dead rows removed=0; compiler51 typing ok=True, type classes=5, dynamic fallbacks=0.
- Law SHA-256: `de87597d3f10669ccb00fc1d1718daf841bf051523373fdd32d3f6ccfa1bd915`; PNRG1 SHA-256: `c4879f73ea7601ae6f3c8a1a8de0c75da585619ddbd8c65914df1970be3eb2e5`.

## Phase 3 — Exact execution and MF31-RP shadowing

- Epoch size selection (largest K with projected peak bit-width < 2048): chosen **K=50**.

| K | peak bit width | below 2048 | below 4096 | ticks exercised |
|---:|---:|---|---|---:|
| 10 | 368 | True | True | 250 |
| 25 | 876 | True | True | 250 |
| 50 | 1722 | True | True | 250 |
| 100 | 3418 | False | True | 200 |

- Projection Pi_2b0 with b0=20; delta_inf bound = 2^-21 = 4.768371582031e-07; epoch Lipschitz L_K=0.000521121 (<1); Proposition 5.1 ceiling = delta/(1-L_K) = 4.770858e-07; measured max exact-vs-projected divergence over 5 epochs = 4.601905e-07 -> strictly below ceiling = **True**.
- Operating peak bit-width (projected) = 1722 bits (< 2048 ceiling and < 4096 hard cap). Unprojected counterfactual over the same 250 ticks reaches 8507 bits, demonstrating why MF31-RP projection is required.
- 1,000-tick projected rollout (20 epochs): peak 1723 bits, receipts 20 x 96 B RCP1, all Ed25519 signatures verified=True, QJournal ok=True records=20, chain head `9e64db2b3d33b5343d5a1e86...`.
- ANOMALY_MELT monitor (Delta_max=0.06, injected shift at tick 880): pre-shift false alarms = 0; **melt at global tick 900** (epoch 6), 20 ticks after the shift <= 2 epochs (100 ticks) = **True**; distance_inf=40.1050.

| Epoch | Global tick | Distance inf | Exceeded Delta_max |
|---:|---:|---:|---|
| 1 | 650 | 0.009567 | False |
| 2 | 700 | 0.010726 | False |
| 3 | 750 | 0.006640 | False |
| 4 | 800 | 0.005936 | False |
| 5 | 850 | 0.006835 | False |
| 6 | 900 | 40.104981 | True |

## Phase 4 — Quality gates, benchmarks, warrant

### QG2 — negative controls (100% rejection required)

| Control | Label | Admitted | Typed error | R2 train | R2 holdout |
|---|---|---|---:|---:|---:|
| gaussian_iid | T14 | False | E_closure | 0.0280 | -0.0341 |
| nonautonomous_rank1_drift | T14 | False | E_closure | 0.9974 | 0.9976 |
| quadratic_closure_obstruction | T14 | False | E_closure | 0.9855 | -0.2059 |
| shuffled_time | T14 | False | E_closure | 0.0060 | -0.0645 |

T14 fixture rejected=True; false promotions=[]; **QG2 PASS=True**.

### QG3 — shadowing audit

Ceiling=4.770858e-07; measured=4.601905e-07; delta=4.768372e-07; L_K=0.000521121; **QG3 PASS=True**.

### QG4 — exact rational witnesses

- Penrose (T4 rational projection, exact Fraction Gauss-Jordan): all_pass=True (idempotent, symmetric, 4 Moore-Penrose axioms, trace=rank=2, I-P projection).
- Woodbury identity exact: all_pass=True (identity exact=True, product residual identity=True).

### QG1 — replay

Three cold Windows x64 subprocess replays (fresh output dirs):

| Run | Exit | Digest SHA-256 |
|---:|---:|---|
| 1 | 0 | `02e5b2b56a97faac59e5f0eff641470d429214ce37603424fe8952cfed6040c7` |
| 2 | 0 | `02e5b2b56a97faac59e5f0eff641470d429214ce37603424fe8952cfed6040c7` |
| 3 | 0 | `02e5b2b56a97faac59e5f0eff641470d429214ce37603424fe8952cfed6040c7` |

all_equal=True (bit-exact on Windows); **linux_target=NOT_EXECUTED**; qg1 gate bit=False. **QG1 status: PARTIAL**.

### WNT1 warrant

- Size 96 B; qg_bits_int=14; map={'QG1': False, 'QG2': True, 'QG3': True, 'QG4': True}; flags=0 (cross-OS bit NOT set); Ed25519 signature verified=True; WNT1 SHA-256 `f01a087ad10cb0ec44f7e9d501b76f0704d0b583f4432fefd30614e612403f3d`.
- **Gate 4 result: PARTIAL: QG2,QG3,QG4 pass; QG1 Windows replay pending and Linux target unexecuted** (gate4_pass=False).

### Benchmarks (same compiled 3-state law, 1,000 ticks, 20 epochs, Intel Core Ultra 7 255U / 14 logical CPUs, Python 3.15.2)

| Measurement | Value |
|---|---:|
| Exact-rational kernel single-thread | 9.191 s / 1000 ticks = 9,190,644 ns/tick |
| Float64 baseline of same law | 0.013480 s / 1000 ticks = 13,480 ns/tick |
| Exact/float64 relative cost | 0.001x (ratio float/exact; exact kernel is slower, as expected for arbitrary-precision rationals) |
| 14-process pool (14 workers x 1,000 ticks) | wall 23.30 s for 14,000 ticks = 1,664,354 ns/tick aggregate; all chains identical=True |
| Peak Python-traced RAM | 38,730 B (tracemalloc peak over a 100-tick (2-epoch) projected rollout; memory run excluded from timing) |
| Hardware cache-miss rate | NOT MEASURED (hardware cache-miss counters unavailable via stdlib on Windows; NOT measured, not claimed) |

### SCA 76 scale-out stress fixture

n=128 states, coefficient 1023/1024, spectral radius 0.999023, K=50, L_K=0.952322 (target 0.95 +/- 0.01 -> True); ticks=100,000; peak rational bit-width **521** (< 4096); completed in 1.95 s.

## Phase 5 — Production-hold closure

| Item | Status |
|---|---|
| ABI header + Python layout (PRP1 80, WNT1 96, RCP1 96) | PARTIAL - header written with _Static_assert, layouts verified in Python; **C11 compile BLOCKED (no compiler: {'cl': None, 'clang': None, 'clang-cl': None, 'g++': None, 'gcc': None})** |
| C11 inner FMA port + <10 us IPC latency (SCA 73) | **BLOCKED** - not measured on Windows or Linux |
| QJournal crash injection (SCA 74 simulation) | **PASS** - torn-tail recovery (dropped 1, 5 intact), child hard-kill exit 17 then recovery (3 records intact), tamper detection + backup rollback |
| MF31-RP stress n=128, 1e5 ticks (SCA 76) | **PASS** (fixture scope; peak 521 bits, L_K=0.9523) |
| Windows/Linux target | PARTIAL - Windows x64 executed; Linux NOT_EXECUTED |

**Gate 5: OPEN/BLOCKED.** Gate 5 requires C11 SCA73 IPC latency on Windows/Linux and SCA76 scale-out; SCA74 Python crash tests and SCA76 fixture pass, while C11 port/IPC and Linux target remain OPEN/BLOCKED

## Claim calibration

This is a **reference implementation on an authored synthetic fixture**. It demonstrates the B01 mechanism end-to-end and local gate behaviour (Phases 0-3 pass; QG2-QG4 pass; QG1 partial). It does NOT clear PRODUCTION HOLD, does NOT establish external validity on real PDE/ODE or market data, does NOT certify the C11 ABI or cross-OS determinism, and does NOT constitute physical, legal, financial or safety authority.
