# B01 — Limitations Register

1. **Synthetic benchmark only.** One authored 16D -> 3D system, one seed (20261115), T=1000 ticks, noise sigma=0.0015. No real PDE/ODE or quantitative market data was executed or verified; external validity is NOT established.
2. **Python reference implementation, not the C11 production engine.** The C11 header exists, but no C compiler is installed: C11 compile, `<10 us` IPC latency (SCA 73) and the C11 QExactPersist are BLOCKED.
3. **Windows-only execution.** QG1 3x replay is bit-exact on Windows x64; Linux x86-64 is NOT_EXECUTED, so the QG1 gate bit is 0 and Gate 4 remains PARTIAL.
4. **Taxonomy subset.** Only classes T1, T4, T10, T11, T14 are implemented/exercised; T2, T3, T5-T9, T12, T13 are not implemented or claimed (the attachment does not print the full class table).
5. **Declared wire formats.** The PNRG1 opcode table and ABI field layouts are declared by this build because the attachment fixes only limits and byte sizes. They are not yet reconciled with an authoritative PNRG1/ABI specification.
6. **Card compliance is not claimed.** All 1,082 bound portfolio cards are registered, but **0 of 1,082 are claimed as individually satisfied** in this pass: the 81 anchors are listed with a keyword pre-screen only, the 247 spine rows are applied at gate intent level, and the remaining Core/Context cards are not individually adjudicated. This is OPEN-3.
7. **Anchor pre-screen is heuristic.** Keyword hits are a triage aid, explicitly NOT evidence of compliance; manual/independent semantic adjudication of every card is required before any card-level compliance claim.
8. **No independent implementer/verifier.** Tests and exact witnesses are independent of the runtime implementation (direct-law comparison, exact Fraction algebra), but were written by the same implementer; RG6 remains PARTIAL.
9. **Model accuracy scope.** The crystallized law reproduces the synthetic fixture with readout R2=0.999995 and holdout one-step relative residual 0.00816; generalisation to other regimes/systems is untested.
10. **Thresholds are fixture-calibrated.** Admission residual 0.02, anomaly Delta_max 0.06, SVD energy 0.995, K ceiling 2048 bits are fixed for this fixture and must be re-derived per dataset.
11. **Stress fixture scope.** The 128-state 10^5-tick stress is a diagonal contraction fixture for bit-growth ceiling only; it does not replace the 3-state shadowing audit or a dense 128x128 law test.
12. **Hardware cache miss rate NOT measured**; benchmark timings are single-run on this machine (Python 3.15.2, Intel Core Ultra 7 255U, 14 logical CPUs) and may vary.
13. **Test signing key** is deterministically derived from a public string; not suitable for production key management.
14. **PRODUCTION HOLD remains.** Passing Phases 0-3 and QG2-QG4 does not clear the hold; Gates 4/5 and RG6/RG7 remain open/partial.
15. **Non-claims (Theorem 12.1, SCA 72/78).** Determinism and cryptography do not establish physical, legal, financial or safety authority; no universal lossless compression claim; no exact global linearization claim for chaotic systems.
16. **Archive-reported Finished Future data.** All 12 paired programmes were read with archive verdicts `complete`; those verdicts were not re-executed and are not used as evidence (see ff_triage.md).
