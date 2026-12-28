# B01 — Next Iteration Plan

Priority order:
1. **Linux QG1** (OPEN-1): run `src/qg1_replay.py` on Linux x86-64; compare `artifacts_digest.json` digest to `02e5b2b56a97faac59e5f0eff641470d429214ce37603424fe8952cfed6040c7`; if equal, update WNT1 emitter to set QG1 bit only after both-OS confirmation and re-emit warrant.
2. **C11 port** (OPEN-2): compile `abi/umf_abi.h` with gcc/clang (`-std=c11 -Wall -Wextra -Werror`), implement packed PRP1/PNRG1/WNT1/RCP1 layouts, inner FMA exact kernel, IPC latency harness; record measured latency; then C QExactPersist crash tests.
3. **Card compliance** (OPEN-3): adjudicate all 1,082 bound cards (starting with the 81 anchors); replace keyword pre-screen with semantic review; update task-evidence.md; close RG6/RG7 gaps.
4. **Spec reconciliation** (OPEN-4): obtain authoritative PNRG1 opcode table, U-FORMAT field definitions and ABI layouts; diff against D-07/D-08; adjust code/header/tests.
5. **Taxonomy completion** (OPEN-5): implement remaining classes with fixtures; extend QG2 adversarial suite.
6. **Independent verification** (OPEN-6): hand package to a separate verifier/implementer; record their report; do not self-certify.
7. **Scale and realism** (OPEN-7): dense 128x128 stress, multiple seeds, real PDE/ODE traces if authorised; recalibrate thresholds (D-03, D-05, D-13) before running.
8. **B01 closure review**: update G00 statuses, dossier, build-receipt; request user approval before beginning B02.
