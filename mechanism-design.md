# B01 — Mechanism Design (RG4)

## Pipeline execution graph

```
synthetic 16D trajectory + 4 controls (Phase 0)
   -> SVD latent discovery (d_r=3) -> 8S rail classifier / T14 rejection (Phase 1)
   -> Krylov-SVD eps-closure -> STLSQ/OVPP defect descent -> dyadic Q31 quantization
      -> compiler29 dead-row prune -> PNRG1 compile (324 B) -> compiler51 typing (Phase 2)
   -> exact Fraction PNRG1 VM + MF31-RP epoch scheduling (K=50, Pi_2b0 b0=20)
      -> Ed25519-signed RCP1 receipts in hash-chained QJournal -> ANOMALY_MELT monitor (Phase 3)
   -> QG2 negative controls, QG3 shadowing audit, QG4 exact Penrose/Woodbury witnesses,
      OVPP descent, benchmarks, WNT1 warrant (Phase 4)
   -> QJournal crash injection, SCA76 128-state 1e5-tick stress, ABI check (Phase 5)
```

## Component map

| File | Role | Key result |
|---|---|---|
| `benchmarks/datasets.py` | Phase 0 ingestion, normalization, chronological splits, controls, manifest | 6 datasets hashed; manifest verified |
| `rail_classifier/classifier.py` | Phase 1 classification + KKT pre-check + T4/T10/T11/T14 fixtures | T1 admitted (witness emitted); 4 controls + quadratic rejected E_closure |
| `plane2_crystallizer/crystallizer.py` | Phase 2 latent SVD, readout, Krylov closure, OVPP descent, Q31, compiler29/51, PNRG1 | d_r=3, readout R2=0.999995, 24 terms, PNRG1 324 B, OVPP strict descent |
| `plane3_kernel/kernel.py` | Plane 3 exact evaluator, PNRG1 codec, compiler51 typing, U-FORMAT validation, QJournal | bit-exact VM vs direct law; journal chain verified |
| `plane4_mf31rp/mf31rp.py` | Plane 4 epoch selection, Pi_2b0/Pi_CF/Pi_I, Lipschitz, shadowing audit, RCP1 chain, ANOMALY_MELT | K=50, divergence 4.602e-07 < ceiling 4.771e-07 |
| `plane5_gates/gates.py` | Plane 5 QG2/QG4 witnesses, benchmarks, WNT1 | QG2/QG3/QG4 pass; WNT1 96 B signed; QG1 bit 0 (Linux missing) |
| `abi/abi.py`, `abi/umf_abi.h` | ABI structs, Ed25519, checkpoint digest domain | sizes 80/96/96; RFC 8032 vector verified |
| `src/run_b01.py` | orchestrator + deterministic digest | digest `02e5b2b56a97faac59e5f0eff641470d429214ce37603424fe8952cfed6040c7` |
| `src/hardening_b01.py` | crash injection + stress + ABI checks | crash suite pass; C11 compile BLOCKED |
| `src/qg1_replay.py` | 3 cold replays | all_equal=True; linux NOT_EXECUTED |

## Consequential design choices

All choices D-01..D-16 are in `decisions.md` with rationale, alternatives and evidence. The main numerical chain:

1. **Latent discovery**: SVD cumulative energy >= 0.995 on crystallized training window gives d_r=3 and signal energy captured 3 dimensions; readout R2=0.999995.
2. **Crystallization**: Krylov closure terminates at k=0 with rho_k=0 (readout basis spans the 3D latent); OVPP defect descends strictly across basis stages [0.046815549, 0.028484386, 0.015956403].
3. **Exact law**: 24 terms, quantization max abs error 1.886e-05, spectral radius 0.830632 <= 1+eta, PNRG1 324 B (limit 4096), 5 monomorphic type classes, 0 dynamic fallbacks.
4. **Shadowing**: K=50 from measured peaks [(10, 368), (25, 876), (50, 1722), (100, 3418)]; L_K=0.000521121; ceiling 4.771e-07; measured max divergence 4.602e-07.
5. **Anomaly**: threshold 0.06; pre-shift max tracking residual 0.0107; melt at tick 900 (20 ticks after injected shift at 880, K=50).
