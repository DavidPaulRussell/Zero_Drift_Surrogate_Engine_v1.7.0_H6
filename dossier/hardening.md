# B01 — Hardening Register (H1-H6 + RG7)

| Hook | Requirement | Status | Evidence / residual gap |
|---|---|---|---|
| H1 | Preconditions & inputs named; missing prerequisites recorded with impact and labelled substitute | PASS (tested scope) | Phase 0 manifest verification; preflight 17/18 (c11 compiler absent recorded as BLOCKED substitute: Python ABI layout check only) |
| H2 | Per-stage verification tied to named artifacts; unmet gate stays open | PASS | Gates 0-3 PASS, Gate 4 PARTIAL (QG1 bit 0), Gate 5 OPEN; WNT1 bits reflect only passed gates |
| H3 | Failures preserved (failing input+output), earliest unsupported assumption located, only affected checks re-run | PASS | failure-cards.md F-01..F-11 with re-run scope |
| H4 | Rollback/recovery with resumable checkpoints; crash-kill recovery tested not assumed | PARTIAL | Python QJournal crash suite PASS (torn tail, subprocess os._exit(17), tamper+rollback); C QExactPersist crash test BLOCKED with C11 port |
| H5 | Safety/scope limits; source instructions never override operator request | PASS | spec-scope.md non-claims; vault cards treated as evidence only; no external network/dereference; no writes to source vaults |
| H6 | Every artifact carries owner/version/status/evidence; unexecuted work labelled unexecuted | PASS | this register, results.md, handoff.md, component-run.json, phase JSON statuses |

**RG7 status: PARTIAL.** Threat model, failure taxonomy and limitations register are complete for the tested Python/Windows scope; the C11 port, IPC latency measurement and Linux target are open.
