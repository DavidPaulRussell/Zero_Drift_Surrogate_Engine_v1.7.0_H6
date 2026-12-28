# B01 — Handoff

## Status at handoff
- Build: `UMF8S-B01` Zero-Drift Scientific & Quantitative Surrogate Engine (v2.0 dual-source portfolio package).
- Execution: Python reference implementation exercised end-to-end on an authored synthetic 16D->3D benchmark; **PRODUCTION HOLD remains**.
- Phase results: Phase 0 PASS, Phase 1 PASS, Phase 2 PASS, Phase 3 PASS, Phase 4 PARTIAL, Phase 5 OPEN/BLOCKED.
- QGs: QG2 PASS, QG3 PASS, QG4 PASS, QG1 PARTIAL (Windows 3x bit-exact replay PASS; Linux NOT_EXECUTED; gate bit 0).
- WNT1: valid 96-byte warrant signed with Ed25519, qg_bits=14 (QG2|QG3|QG4), flags=0, SHA-256 `f01a087ad10cb0ec44f7e9d501b76f0704d0b583f4432fefd30614e612403f3d`.
- Digest: `02e5b2b56a97faac59e5f0eff641470d429214ce37603424fe8952cfed6040c7` (3 replays + final run identical).
- Tests: 16/16 pytest pass; preflight PASS (17/18; only c11 compiler informational fail).

## What a fresh executor needs
1. Read `spec-scope.md`, `decisions.md`, `results.md` (numbers), `limitations.md` (truthful scope), `failure-cards.md` (preserved failures).
2. Read `mechanism-design.md` for architecture and `task-evidence.md` for card/anchor triage.
3. Reproduce with the commands in `resume.md`.
4. Check open items in `next-iteration-plan.md` before claiming anything beyond the tested envelope.

## Open items (owner: next executor / operator)
| ID | Item | Status |
|---|---|---|
| OPEN-1 | Execute QG1 on Linux x86-64 and compare digest with Windows digest; only then set WNT1 QG1 bit | NOT_STARTED (blocked: no Linux host) |
| OPEN-2 | Install C11 compiler; compile `abi/umf_abi.h`, port inner FMA loop, run `<10 us` IPC latency test (SCA 73), C QExactPersist crash test (SCA 74) | BLOCKED (no compiler) |
| OPEN-3 | Manual card compliance adjudication for all 1,082 bound cards (81 anchors pre-screened only; 0 cards claimed satisfied) | NOT_STARTED |
| OPEN-4 | Reconcile PNRG1 opcode layout and ABI field layout with authoritative specs | NOT_STARTED |
| OPEN-5 | Implement remaining Atlas T-classes T2,T3,T5-T9,T12,T13 and their tests | NOT_STARTED |
| OPEN-6 | Independent verifier (separate implementer) review for RG6 | NOT_STARTED |
| OPEN-7 | Broaden benchmark to real/dense 128-state systems and multiple seeds | NOT_STARTED |
| OPEN-8 | Do not start B02 until B01 scope accepted by the user | WAITING_USER |

## Claim boundary
Everything in this folder is evidence about a synthetic fixture and a Python reference implementation on Windows x64. It is not evidence of production readiness, external validity, C11 performance, or cross-OS determinism. Determinism is not authority.
