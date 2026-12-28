# B01 — Scope, Route and Non-Claims Charter (RG0)

**Build:** `UMF8S-B01` — Zero-Drift Scientific & Quantitative Surrogate Engine ("Zero-Drift Solver")
**Source spec:** `MPW-UMF-8S-001` (`01_Modular_Master_Prompts_001_041/01_Zero_Drift_Surrogate_Engine_Master_Prompt_Workflow.md`, 15064 B, SHA-256 `577a87bc6e6f68c5645995979741390001e39cf45edb001212c5bb4849c83087`)
**Portfolio package consumed:** `deliverables/UMF8S_SI_Vault_Build_Portfolio_v2.0/02_Builds/B01 - Zero_Drift_Surrogate_Engine`
**Execution edition:** v1.0 reference implementation (Python 3.15 + numpy), execution id `B01-refimpl-python-1.0.0`
**Governance:** `PRODUCTION HOLD` remains in force.

## 1. Route

This execution takes the **build + reproduce + simulate** route on a controlled synthetic fixture:

- **Build** a working reference implementation of the full B01 pipeline described by the attachment master prompt and workflow:
  Plane 1 rail classifier, Plane 2 crystallizer (Krylov-SVD closure, STLSQ/OVPP, Q31 dyadic quantization, PNRG1 compiler, compiler51 typing), Plane 3 exact rational kernel (U-FORMAT / PNRG1 VM, QJournal), Plane 4 MF31-RP rolling epoch projection with RCP1 receipts and ANOMALY_MELT, Plane 5 QG1-QG4 gate harness, and ABI layout declarations (PRP1 80 B, WNT1 96 B, RCP1 96 B).
- **Reproduce** the attachment's Phase 0-5 workflow on an authored 16D -> 3D benchmark over 1,000 ticks with the normative noise envelope (sigma = 1.5e-3) and the four required negative controls.
- **Simulate** only synthetic PDE/ODE-style trajectories and a synthetic 128-state contractive stress fixture. No external market data, reactor data or named third-party datasets were used or executed.

## 2. Deliverable

Executable reference pipeline and evidence under `execution/B01_Zero_Drift_Surrogate_Engine/`, with:

- source modules (`abi/`, `rail_classifier/`, `plane2_crystallizer/`, `plane3_kernel/`, `plane4_mf31rp/`, `plane5_gates/`, `benchmarks/`, `src/`),
- machine-readable configuration (`config.json`), contract (`contract/`), fixtures (`fixtures/expected.jsonl`), preflight report (`preflight/report.json`),
- phase evidence (`validation/phase_0..5.json`, `qg1_replay.json`), deterministic digest (`artifacts_digest.json`), receipt (`build-receipt.json`),
- governance documents (this file, `decisions.md`, `mechanism-design.md`, `task-evidence.md`, `results.md`, `failure-cards.md`, `hardening.md`, `threat-model.md`, `rollback-register.md`, `limitations.md`, `ff_triage.md`, `dossier/`, `handoff.md`, `next-iteration-plan.md`).

## 3. Inapplicable generic operations (recorded with reasons)

| Generic operation | Status | Reason |
|---|---|---|
| C11 production port + `<10 us` IPC latency benchmark (`SCA 73`) | NOT APPLIED | No C compiler (gcc/clang/cl) exists in the execution environment. The C11 header `abi/umf_abi.h` is written and its byte layouts are verified against the Python ABI; compilation and latency measurement are BLOCKED, not claimed. |
| Windows/Linux dual-target replay (`QG1`) | PARTIAL | Only Windows x64 is available. Three cold Windows replays are bit-exact; Linux x86-64 is NOT_EXECUTED, so the QG1 warrant bit is 0. |
| External physical/quantitative datasets (reactor, plasma, market order flow) | NOT APPLIED | No such datasets were supplied or authorised for this run. An authored synthetic fixture with exact dyadic ground truth is used and labelled as such. |
| Power-loss test of a C `QExactPersist` store (`SCA 74`) | PARTIAL | Crash injection executed against the Python `QJournal` (torn tail, hard-kill subprocess, tamper + rollback). The C11 store does not exist yet. |
| Per-card manual execution of all 1,082 bound portfolio cards | PARTIAL | Registry binds all cards; anchor cards (81) are triaged in `task-evidence.md`; remaining Core/Context/Spine cards are referenced to phase/RG controls and are NOT individually adjudicated in this pass (listed as open in `limitations.md`). |
| Domain-specific ML/quant cards from the paired vault locations | CONTEXT ONLY | Most paired cards are ML/quant/systems recipes; they inform checklists but are outside the synthetic benchmark's claims and were not executed as external claims. |

## 4. Explicit non-claims (SCA 72 / SCA 78 / Theorem 12.1)

- Numerical or cryptographic determinism (including Ed25519 signatures and SHA-256 digests) does **not** establish physical, legal, financial, acquisition or safety authority.
- No claim of universal lossless compression of unstructured data (Counting Bound, Prop. 3.4).
- No claim of exact global linearization of chaotic or non-linearizable systems. The x^2 control is correctly rejected as T14, not linearized.
- No production readiness: `PRODUCTION HOLD` remains. Gate 4 is PARTIAL (QG1 Linux unexecuted); Gate 5 is OPEN (C11/IPC blocked).
- No certification, deployment, benchmark leadership or external validity is claimed. Results apply only to the tested synthetic envelope (16D -> 3D, 1,000 ticks, one seed, Python reference).
- Archive-reported Finished Future programme verdicts were NOT used as evidence for this build.
