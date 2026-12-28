# Phase 1 Report — 8S Four-Rail Classification

- Gate 1: **PASS** (`gate1_pass=True`).
- Positive benchmark: class T1 (bilinear_input), admitted=True, retraction_allowed=False, residual witness present=True; r2_train=0.99996, r2_holdout=0.99993, residual=0.00816.
- Negative controls: 4/4 rejected T14 with typed error E_closure, zero false promotions.
- Fixtures: T4 projection, T10 Markov, T11 optimisation (KKT valid), T14 quadratic all as expected; bad-KKT T11 claim rejected (kkt_claim_rejected=True).
- Evidence: `validation/phase_1.json`.
