# B01 — Task Evidence & Card Traceability (RG4)

**Portfolio cards bound to B01:** 1082 total (938 Prompt Vault + 144 Finished Future) from 27 paired locations (15 PV + 12 FF).
**Anchors:** 81 · **Spine:** 247 · **Core:** 542 · **Context:** 212.

## Phase execution evidence

| Phase | Gate result | Evidence files | Key observed metrics |
|---:|---|---|---|
| 0 | PASS | validation/phase_0.json, benchmarks/manifest.json | 5 dataset hashes verified (1 positive + 4 controls); chronological 600/250/150 |
| 1 | PASS | validation/phase_1.json | positive=T1 admitted=True retraction_allowed=False; 4/4 controls E_closure; fixtures 5/5 expected |
| 2 | PASS | validation/phase_2.json, artifacts/law_umf.json, artifacts/law.pnrg1 | d_r=3, readout R2=0.999995, PNRG1=324 B, OVPP strict=True, rho=0.8306 |
| 3 | PASS | validation/phase_3.json, artifacts/qjournal_*.jsonl | K=50; divergence 4.602e-07 < ceiling 4.771e-07; melt tick 900 (20 ticks post-shift) |
| 4 | PARTIAL | validation/phase_4.json, artifacts/WNT1.bin/.sig/.pub | QG2/QG3/QG4 pass; QG1 Windows 3x replay pass, Linux NOT_EXECUTED -> bit 0 |
| 5 | PARTIAL/OPEN | validation/phase_5.json | QJournal crash suite pass; SCA76 stress pass (peak 521 bits); C11 compile BLOCKED |

## Card compliance status (honest accounting)

- **0 of 1082 bound cards are claimed as individually satisfied in this execution pass.** The build validates the attachment's Phase 0-5 pipeline mechanics on a synthetic fixture; it does not claim that the paired portfolio cards' domain-specific acceptance checks were executed.
- **All 81 anchor cards** were read at portfolio-build time and are listed below with the phase, stage and RG gate they bind. A keyword pre-screen found a generic engineering-control keyword in 80 of them and no keyword in 1; **this pre-screen is a triage aid only, not compliance evidence**. All 81 anchors remain **OPEN - not individually adjudicated** (handoff OPEN-3).
- **Spine rows (247)**: 240 rows are the Prompt-Vault universal SHEP controls repeated across 8 SHEP locations (30 unique controls) and 7 rows are the Finished Future lifecycle controls from the top-ranked paired programme. Their gate-level intent is reflected in RG0-RG8, but individual card compliance is likewise **OPEN**.
- **Core/Context cards (754)** remain registered in the v2.0 `registry/cards.csv` and are **not** individually adjudicated.

Keyword pre-screen summary by phase (triage aid only):

| Phase | Anchors | Generic-control keyword hit (not compliance) | No keyword hit |
|---:|---:|---:|---:|
| 0 | 13 | 13 | 0 |
| 1 | 19 | 19 | 0 |
| 2 | 9 | 9 | 0 |
| 3 | 14 | 14 | 0 |
| 4 | 19 | 19 | 0 |
| 5 | 7 | 6 | 1 |

### Anchor disposition appendix (all OPEN - not individually adjudicated)

| Card | Src | Programme/Location | Title | Phase | Stage / RG | Status | Pre-screen signal |
|---|---|---|---|---:|---|---|---|
| `SHEP:00623/C016` | PV | P01021 Behavioral trace anomaly detection | Authentication mechanism | 1 | S5 / RG4 | OPEN | keyword pre-screen hit: 'bound' (NOT compliance evidence) |
| `SHEP:00623/C020` | PV | P01021 Behavioral trace anomaly detection | Credential isolation boundary | 1 | S5 / RG4 | OPEN | keyword pre-screen hit: 'bound' (NOT compliance evidence) |
| `SHEP:00623/C039` | PV | P01021 Behavioral trace anomaly detection | Emergency shutdown path | 1 | S5 / RG4 | OPEN | keyword pre-screen hit: 'bound' (NOT compliance evidence) |
| `SHEP:02867/C016` | PV | P05132 jepa-intuitive-physics | Audio-video alignment | 1 | S5 / RG4 | OPEN | keyword pre-screen hit: 'bound' (NOT compliance evidence) |
| `SHEP:02867/C030` | PV | P05132 jepa-intuitive-physics | Frame consistency controller | 3 | S7 / RG5 | OPEN | keyword pre-screen hit: 'bound' (NOT compliance evidence) |
| `SHEP:02867/C064` | PV | P05132 jepa-intuitive-physics | Clip overlap controller | 3 | S7 / RG5 | OPEN | keyword pre-screen hit: 'bound' (NOT compliance evidence) |
| `SHEP:06170/C023` | PV | P10840 Structured State Spaces (S4) | Output projection layer | 2 | S6 / RG4 | OPEN | keyword pre-screen hit: 'verif' (NOT compliance evidence) |
| `SHEP:06170/C028` | PV | P10840 Structured State Spaces (S4) | Expert routing option | 1 | S5 / RG4 | OPEN | keyword pre-screen hit: 'bound' (NOT compliance evidence) |
| `SHEP:06170/C033` | PV | P10840 Structured State Spaces (S4) | Attention cache interface | 3 | S7 / RG5 | OPEN | keyword pre-screen hit: 'verif' (NOT compliance evidence) |
| `SHEP:01061/C031` | PV | P01813 Compute-dependent AI time-horizon  | Microbenchmark runner | 4 | S8 / RG6 | OPEN | keyword pre-screen hit: 'reject' (NOT compliance evidence) |
| `SHEP:01061/C034` | PV | P01813 Compute-dependent AI time-horizon  | Repetition scheduler | 3 | S7 / RG5 | OPEN | keyword pre-screen hit: 'reject' (NOT compliance evidence) |
| `SHEP:01061/C060` | PV | P01813 Compute-dependent AI time-horizon  | Independent benchmark reproduction | 4 | S8 / RG6 | OPEN | keyword pre-screen hit: 'reproduc' (NOT compliance evidence) |
| `SHEP:04800/C020` | PV | P08118 Physics simulators | Rollout collector | 1 | S5 / RG4 | OPEN | keyword pre-screen hit: 'verif' (NOT compliance evidence) |
| `SHEP:04800/C033` | PV | P08118 Physics simulators | Rollout branching option | 1 | S5 / RG4 | OPEN | keyword pre-screen hit: 'bound' (NOT compliance evidence) |
| `SHEP:04800/C040` | PV | P08118 Physics simulators | Actor–learner synchronization | 2 | S6 / RG4 | OPEN | keyword pre-screen hit: 'verif' (NOT compliance evidence) |
| `SHEP:01497/C031` | PV | P02607 Diffusion inference-time scaling | Microbenchmark runner | 4 | S8 / RG6 | OPEN | keyword pre-screen hit: 'reject' (NOT compliance evidence) |
| `SHEP:01497/C032` | PV | P02607 Diffusion inference-time scaling | End-to-end benchmark runner | 4 | S8 / RG6 | OPEN | keyword pre-screen hit: 'reject' (NOT compliance evidence) |
| `SHEP:01497/C060` | PV | P02607 Diffusion inference-time scaling | Independent benchmark reproduction | 4 | S8 / RG6 | OPEN | keyword pre-screen hit: 'reproduc' (NOT compliance evidence) |
| `SHEP:06540/C026` | PV | P11513 Trajectory compression mode | Bayesian surrogate option | 1 | S5 / RG4 | OPEN | keyword pre-screen hit: 'bound' (NOT compliance evidence) |
| `SHEP:06540/C034` | PV | P11513 Trajectory compression mode | Partial evaluation runner | 4 | S8 / RG6 | OPEN | keyword pre-screen hit: 'bound' (NOT compliance evidence) |
| `SHEP:06540/C046` | PV | P11513 Trajectory compression mode | Surrogate calibration metric | 4 | S8 / RG6 | OPEN | keyword pre-screen hit: 'bound' (NOT compliance evidence) |
| `SHEP:04256/C031` | PV | P07084 Neural language-model scaling laws | Microbenchmark runner | 4 | S8 / RG6 | OPEN | keyword pre-screen hit: 'reject' (NOT compliance evidence) |
| `SHEP:04256/C033` | PV | P07084 Neural language-model scaling laws | Load generation controller | 3 | S7 / RG5 | OPEN | keyword pre-screen hit: 'reject' (NOT compliance evidence) |
| `SHEP:04256/C035` | PV | P07084 Neural language-model scaling laws | Random seed controller | 3 | S7 / RG5 | OPEN | keyword pre-screen hit: 'reject' (NOT compliance evidence) |
| `TOPIC:T37-C048-S04` | PV | P08119 Physics-inconsistent trajectory | Carry out the topic-specific work | 2 | S6 / RG4 | OPEN | keyword pre-screen hit: 'residual' (NOT compliance evidence) |
| `TOPIC:T37-C048-S06` | PV | P08119 Physics-inconsistent trajectory | Specify targets or frozen inference | 1 | S5 / RG4 | OPEN | keyword pre-screen hit: 'checkpoint' (NOT compliance evidence) |
| `TOPIC:T37-C048-S11` | PV | P08119 Physics-inconsistent trajectory | Challenge the result | 5 | S9 / RG7 | OPEN | keyword pre-screen hit: 'bound' (NOT compliance evidence) |
| `TOPIC:T23-C079-S04` | PV | P02269 Cyclic trajectory | Carry out the topic-specific work | 2 | S6 / RG4 | OPEN | keyword pre-screen hit: 'bound' (NOT compliance evidence) |
| `TOPIC:T23-C079-S05` | PV | P02269 Cyclic trajectory | State the proposition | 0 | S3 / RG2 | OPEN | keyword pre-screen hit: 'bound' (NOT compliance evidence) |
| `TOPIC:T23-C079-S07` | PV | P02269 Cyclic trajectory | Construct informative cases | 4 | S8 / RG6 | OPEN | keyword pre-screen hit: 'bound' (NOT compliance evidence) |
| `TOPIC:T23-C073-S04` | PV | P11515 Trajectory continuity | Carry out the topic-specific work | 2 | S6 / RG4 | OPEN | keyword pre-screen hit: 'bound' (NOT compliance evidence) |
| `TOPIC:T23-C073-S05` | PV | P11515 Trajectory continuity | State the proposition | 0 | S3 / RG2 | OPEN | keyword pre-screen hit: 'bound' (NOT compliance evidence) |
| `TOPIC:T23-C073-S07` | PV | P11515 Trajectory continuity | Construct informative cases | 4 | S8 / RG6 | OPEN | keyword pre-screen hit: 'bound' (NOT compliance evidence) |
| `TOPIC:T41-C078-S01` | PV | P09231 Regime-shift sensitivity | Confirm the exact meaning | 0 | S1 / RG0 | OPEN | keyword pre-screen hit: 'budget' (NOT compliance evidence) |
| `TOPIC:T41-C078-S02` | PV | P09231 Regime-shift sensitivity | Prepare the prerequisite case | 0 | S4 / RG3 | OPEN | keyword pre-screen hit: 'budget' (NOT compliance evidence) |
| `TOPIC:T41-C078-S11` | PV | P09231 Regime-shift sensitivity | Challenge the result | 5 | S9 / RG7 | OPEN | keyword pre-screen hit: 'bound' (NOT compliance evidence) |
| `COMP:P0572-01` | PV | P06334 Meta-Dynamical State Space Models  | Neural recordings across animals | 1 | S5 / RG4 | OPEN | keyword pre-screen hit: 'reproduc' (NOT compliance evidence) |
| `COMP:P0572-02` | PV | P06334 Meta-Dynamical State Space Models  | Family of dynamical systems | 1 | S5 / RG4 | OPEN | keyword pre-screen hit: 'verif' (NOT compliance evidence) |
| `COMP:P0572-04` | PV | P06334 Meta-Dynamical State Space Models  | Adaptation of latent dynamics | 1 | S5 / RG4 | OPEN | keyword pre-screen hit: 'test' (NOT compliance evidence) |
| `COMP:P0372-01` | PV | P03817 Flow Matching with Gaussian Proces | Gaussian-process priors | 1 | S5 / RG4 | OPEN | keyword pre-screen hit: 'calibrat' (NOT compliance evidence) |
| `COMP:P0372-03` | PV | P03817 Flow Matching with Gaussian Proces | Data-dependent prior distributions | 1 | S5 / RG4 | OPEN | keyword pre-screen hit: 'calibrat' (NOT compliance evidence) |
| `COMP:P0372-04` | PV | P03817 Flow Matching with Gaussian Proces | Conditional prior sampling | 1 | S5 / RG4 | OPEN | keyword pre-screen hit: 'bound' (NOT compliance evidence) |
| `PORT:C1405.001.T04` | PV | P11522 Trajectory supervision | Connect the component to its consumer | 3 | S7 / RG5 | OPEN | keyword pre-screen hit: 'reject' (NOT compliance evidence) |
| `PORT:C1405.003.T04` | PV | P11522 Trajectory supervision | Connect the component to its consumer | 3 | S7 / RG5 | OPEN | keyword pre-screen hit: 'reject' (NOT compliance evidence) |
| `PORT:C1405.004.T04` | PV | P11522 Trajectory supervision | Connect the component to its consumer | 3 | S7 / RG5 | OPEN | keyword pre-screen hit: 'reject' (NOT compliance evidence) |
| `D00197/C004` | FF | D00197 Sub-bit compression in omni-modal  | Quality-preservation contract | 1 | S5 / RG4 | OPEN | keyword pre-screen hit: 'tolerance' (NOT compliance evidence) |
| `D00197/C009` | FF | D00197 Sub-bit compression in omni-modal  | Degenerate-regime detection | 3 | S7 / RG5 | OPEN | keyword pre-screen hit: 'reproduc' (NOT compliance evidence) |
| `D00197/C011` | FF | D00197 Sub-bit compression in omni-modal  | Operating-point recommendation | 4 | S8 / RG6 | OPEN | keyword pre-screen hit: 'reject' (NOT compliance evidence) |
| `D00433/C001` | FF | D00433 Million-step persistence in alignm | Envelope question and operating-point definition | 0 | S1 / RG0 | OPEN | keyword pre-screen hit: 'reproduc' (NOT compliance evidence) |
| `D00433/C009` | FF | D00433 Million-step persistence in alignm | Degenerate-regime detection | 3 | S7 / RG5 | OPEN | keyword pre-screen hit: 'reproduc' (NOT compliance evidence) |
| `D00433/C011` | FF | D00433 Million-step persistence in alignm | Operating-point recommendation | 4 | S8 / RG6 | OPEN | keyword pre-screen hit: 'reject' (NOT compliance evidence) |
| `D00333/C002` | FF | D00333 Million-step persistence in proof- | Attack surface enumeration for Decision Information  | 0 | S2 / RG1 | OPEN | keyword pre-screen hit: 'test' (NOT compliance evidence) |
| `D00333/C007` | FF | D00333 Million-step persistence in proof- | Attack success and defence coverage metrics | 2 | S6 / RG4 | OPEN | keyword pre-screen hit: 'budget' (NOT compliance evidence) |
| `D00333/C012` | FF | D00333 Million-step persistence in proof- | Residual risk register and sign-off | 5 | S10 / RG8 | OPEN | keyword pre-screen hit: 'test' (NOT compliance evidence) |
| `D00097/C002` | FF | D00097 Sub-bit compression in serving run | Attack surface enumeration for BitBLAS | 0 | S2 / RG1 | OPEN | keyword pre-screen hit: 'test' (NOT compliance evidence) |
| `D00097/C007` | FF | D00097 Sub-bit compression in serving run | Attack success and defence coverage metrics | 2 | S6 / RG4 | OPEN | keyword pre-screen hit: 'budget' (NOT compliance evidence) |
| `D00097/C012` | FF | D00097 Sub-bit compression in serving run | Residual risk register and sign-off | 5 | S10 / RG8 | OPEN | keyword pre-screen hit: 'test' (NOT compliance evidence) |
| `D00324/C005` | FF | D00324 Carbon-sovereign operation in proo | Rung 3: evaluation and feedback loop | 0 | S4 / RG3 | OPEN | keyword pre-screen hit: 'failure' (NOT compliance evidence) |
| `D00324/C008` | FF | D00324 Carbon-sovereign operation in proo | Throughput, latency, and cost ladder | 5 | S9 / RG7 | OPEN | no generic-control keyword pre-screen hit |
| `D00324/C010` | FF | D00324 Carbon-sovereign operation in proo | Drift detection between rungs | 4 | S8 / RG6 | OPEN | keyword pre-screen hit: 'bound' (NOT compliance evidence) |
| `D00257/C002` | FF | D00257 Sub-bit compression in embodied ro | Attack surface enumeration for AI for software engin | 0 | S2 / RG1 | OPEN | keyword pre-screen hit: 'test' (NOT compliance evidence) |
| `D00257/C007` | FF | D00257 Sub-bit compression in embodied ro | Attack success and defence coverage metrics | 2 | S6 / RG4 | OPEN | keyword pre-screen hit: 'budget' (NOT compliance evidence) |
| `D00257/C012` | FF | D00257 Sub-bit compression in embodied ro | Residual risk register and sign-off | 5 | S10 / RG8 | OPEN | keyword pre-screen hit: 'test' (NOT compliance evidence) |
| `D00076/C002` | FF | D00076 Regulatory-grade auditability in g | Attack surface enumeration for 1.58-bit FLUX | 0 | S2 / RG1 | OPEN | keyword pre-screen hit: 'test' (NOT compliance evidence) |
| `D00076/C007` | FF | D00076 Regulatory-grade auditability in g | Attack success and defence coverage metrics | 2 | S6 / RG4 | OPEN | keyword pre-screen hit: 'budget' (NOT compliance evidence) |
| `D00076/C012` | FF | D00076 Regulatory-grade auditability in g | Residual risk register and sign-off | 5 | S10 / RG8 | OPEN | keyword pre-screen hit: 'test' (NOT compliance evidence) |
| `D00357/C001` | FF | D00357 Sub-bit compression in trading str | Envelope question and operating-point definition | 0 | S1 / RG0 | OPEN | keyword pre-screen hit: 'reproduc' (NOT compliance evidence) |
| `D00357/C009` | FF | D00357 Sub-bit compression in trading str | Degenerate-regime detection | 3 | S7 / RG5 | OPEN | keyword pre-screen hit: 'reproduc' (NOT compliance evidence) |
| `D00357/C011` | FF | D00357 Sub-bit compression in trading str | Operating-point recommendation | 4 | S8 / RG6 | OPEN | keyword pre-screen hit: 'reject' (NOT compliance evidence) |
| `D00328/C001` | FF | D00328 Interpretability-native design in  | Envelope question and operating-point definition | 0 | S1 / RG0 | OPEN | keyword pre-screen hit: 'reproduc' (NOT compliance evidence) |
| `D00328/C009` | FF | D00328 Interpretability-native design in  | Degenerate-regime detection | 3 | S7 / RG5 | OPEN | keyword pre-screen hit: 'reproduc' (NOT compliance evidence) |
| `D00328/C011` | FF | D00328 Interpretability-native design in  | Operating-point recommendation | 4 | S8 / RG6 | OPEN | keyword pre-screen hit: 'reject' (NOT compliance evidence) |
| `D00084/C001` | FF | D00084 Carbon-sovereign operation in serv | Envelope question and operating-point definition | 0 | S1 / RG0 | OPEN | keyword pre-screen hit: 'reproduc' (NOT compliance evidence) |
| `D00084/C004` | FF | D00084 Carbon-sovereign operation in serv | Quality-preservation contract | 1 | S5 / RG4 | OPEN | keyword pre-screen hit: 'tolerance' (NOT compliance evidence) |
| `D00084/C009` | FF | D00084 Carbon-sovereign operation in serv | Degenerate-regime detection | 3 | S7 / RG5 | OPEN | keyword pre-screen hit: 'reproduc' (NOT compliance evidence) |
| `D00337/C006` | FF | D00337 Sub-bit compression in proof-searc | Control-flow and scheduling semantics | 1 | S5 / RG4 | OPEN | keyword pre-screen hit: 'bound' (NOT compliance evidence) |
| `D00337/C010` | FF | D00337 Sub-bit compression in proof-searc | Composition equivalence and differential testing | 4 | S8 / RG6 | OPEN | keyword pre-screen hit: 'test' (NOT compliance evidence) |
| `D00337/C011` | FF | D00337 Sub-bit compression in proof-searc | Ablation of composition points | 4 | S8 / RG6 | OPEN | keyword pre-screen hit: 'seed' (NOT compliance evidence) |
| `D00093/C006` | FF | D00093 Million-step persistence in servin | Control-flow and scheduling semantics | 1 | S5 / RG4 | OPEN | keyword pre-screen hit: 'bound' (NOT compliance evidence) |
| `D00093/C010` | FF | D00093 Million-step persistence in servin | Composition equivalence and differential testing | 4 | S8 / RG6 | OPEN | keyword pre-screen hit: 'test' (NOT compliance evidence) |
| `D00093/C011` | FF | D00093 Million-step persistence in servin | Ablation of composition points | 4 | S8 / RG6 | OPEN | keyword pre-screen hit: 'seed' (NOT compliance evidence) |
