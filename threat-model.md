# B01 — Threat Model (tested scope)

| Threat | Vector | Control implemented | Residual risk / status |
|---|---|---|---|
| Unstructured/noise promotion | i.i.d. Gaussian, shuffled time, drift, quadratic obstruction | Phase 1 rail classifier + QG2: all 4 controls rejected T14 E_closure; T14 fixture rejected | Tested on 4 prescribed controls + 1 fixture; other adversarial families untested |
| Non-autonomous / time-varying dynamics | rank-1 sinusoidal drift control | holdout residual threshold 0.02; control rejected (residual 0.0493) | Threshold is fixture-calibrated; re-derive per dataset |
| Non-contractive fitted law | spectral radius > 1+eta | Phase 2 spectral gate rho=0.8306 <= 1.01 | Float eigenvalue estimate in Phase 2; exact spectral certificate not implemented |
| Bit-width runaway in epoch | rational denominator/numerator growth | K selection measured; projected peak 1722 (<2048 ceiling, <4096 cap); 128-state 1e5-tick peak 521 | Hard cap for other laws depends on K_safe selection; exact 4096-bit overflow exception not simulated on a law designed to exceed it |
| Regime shift mid-rollout | injected shift at tick 880 | ANOMALY_MELT monitor at epoch boundaries; fires tick 900 (20 ticks after shift, <=2 epochs); halt state mutation | Detects only at epoch boundaries; drift below Delta_max until boundary untested |
| Checkpoint/receipt forgery or tampering | altered journal payload, forged signature | Ed25519 signs checkpoint message; RCP1 96 B chain; QJournal hash chain; tamper detection + rollback tested | Signing key is derived deterministically from a public seed (test key, not a protected secret); production key management open |
| Journal corruption / power loss | torn final line, hard-kill mid-write | recover_truncated_tail drops torn bytes; verify detects tamper; rollback from backup | Python journal only; fsync semantics of C port untested |
| Source/instruction injection via vault cards (H5) | cards contain instructions or URLs | cards treated as evidence only; no card instruction executed; external locators flagged PRIMARY_SOURCE_UNVERIFIED and not dereferenced | Manual review of all 1,082 bound cards not performed |
| Overclaiming from archive-reported evidence | Finished Future verdicts all `complete` | ff_triage.md: 12/12 programmes marked not transferred; archive claims not used as evidence | None for tested scope |
| Cryptographic determinism mistaken for authority | digest/signature reuse | spec-scope.md non-claims; WNT1 flags cross-OS clear; Gate 4 PARTIAL | None for tested scope |
