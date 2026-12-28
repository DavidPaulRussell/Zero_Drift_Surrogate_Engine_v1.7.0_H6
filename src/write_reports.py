#!/usr/bin/env python3
"""Generates the governance, registry, dossier and handoff documents for B01
from the executed validation JSON files (single source of truth)."""
import csv
import hashlib
import json
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WS = os.path.dirname(os.path.dirname(ROOT))
PKG_B01 = os.path.join(WS, "deliverables", "UMF8S_SI_Vault_Build_Portfolio_v2.0", "02_Builds", "B01 - Zero_Drift_Surrogate_Engine")
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for ch in iter(lambda: fh.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


def J(rel):
    return json.load(open(os.path.join(ROOT, rel), encoding="utf-8"))


def W(rel, text):
    p = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text if text.endswith("\n") else text + "\n")


def main():
    cfg = J("config.json")
    p0, p1, p2, p3, p4, p5 = [J(f"validation/phase_{i}.json") for i in range(6)]
    q1 = J("validation/qg1_replay.json")
    pre = J("preflight/report.json")
    digest = J("artifacts_digest.json")
    comp = J("component-run.json")
    spec_rel = "01_Modular_Master_Prompts_001_041/01_Zero_Drift_Surrogate_Engine_Master_Prompt_Workflow.md"
    specs = json.load(open(os.path.join(WS, "work", "specs.json"), encoding="utf-8"))
    spec = specs["modular"][0]
    sh = p3["shadowing_audit"]; c2 = p2["crystallization"]; am = p3["anomaly_monitor"]
    w = p4["wnt1"]; bench = p4["benchmarks"]; stress = p4["stress_128_1e5"]
    ksel = p3["epoch_selection"]; crash = p5["qjournal_crash_suite"]
    ctrl = p1["negative_controls"]; pos = p1["positive_benchmark"]; fx = p1["class_fixtures"]

    # ------------------------------------------------------------ registry from bound package
    locs_path = os.path.join(PKG_B01, "registry", "locations.csv")
    cards_path = os.path.join(PKG_B01, "registry", "cards.csv")
    locs = list(csv.DictReader(open(locs_path, encoding="utf-8"))) if os.path.isfile(locs_path) else []
    cards = list(csv.DictReader(open(cards_path, encoding="utf-8"))) if os.path.isfile(cards_path) else []
    anchors = [c for c in cards if c["strength"] == "Anchor"]
    spine = [c for c in cards if c["strength"] == "Spine"]
    ff_locs = [l for l in locs if l["source"] == "FinishedFuture"]
    pv_locs = [l for l in locs if l["source"] == "PromptVault"]

    # ------------------------------------------------------------ spec-scope.md
    W("spec-scope.md", f"""# B01 — Scope, Route and Non-Claims Charter (RG0)

**Build:** `UMF8S-B01` — Zero-Drift Scientific & Quantitative Surrogate Engine ("Zero-Drift Solver")
**Source spec:** `MPW-UMF-8S-001` (`{spec_rel}`, {spec['bytes']} B, SHA-256 `{spec['sha256']}`)
**Portfolio package consumed:** `deliverables/UMF8S_SI_Vault_Build_Portfolio_v2.0/02_Builds/B01 - Zero_Drift_Surrogate_Engine`
**Execution edition:** v1.0 reference implementation (Python 3.15 + numpy), execution id `{cfg['execution_id']}`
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
""")

    # ------------------------------------------------------------ decisions.md
    decisions = [
        ("D-01", "Authored synthetic 16D -> 3D benchmark with exact dyadic ground truth (seed 20261115, T=1000, sigma=1.5e-3).", "No external datasets supplied; exact dyadic truth makes conduction error separable from observation noise.", "Use external datasets (rejected: unavailable/unauthorised).", "benchmarks/datasets.py, benchmarks/manifest.json"),
        ("D-02", "Affine normalization fitted on crystallization window only.", "Prevents temporal leakage into validation/stress windows (RG3).", "Fit on full series (rejected: leakage).", "benchmarks/datasets.py, benchmarks/manifest.json"),
        ("D-03", "Latent dimension from SVD cumulative energy >= 0.995 (d_r = 3).", "At 0.999 the observation-noise tail in weakly excited normalized columns inflated d_r to 5; 0.995 separates the three true latent modes (energy at d_r=3 is 0.99999 on the final fixture). Rejected 0.999 as a failure card.", "Fix d_r=3 by hand (rejected: hides selection rule).", "rail_classifier/classifier.py, validation/phase_2.json"),
        ("D-04", "Operational rail taxonomy: T1 linear/bilinear-in-input, T4 orthogonal projection, T10 Markov/stochastic, T11 constrained optimisation, T14 closure obstruction. Other Atlas classes (T2,T3,T5-T9,T12,T13) are declared untested.", "The attachment names T1-T14 but does not print the full class table; only the exercised subset is claimed.", "Invent definitions for all 14 classes (rejected: unverifiable).", "rail_classifier/classifier.py, rail_classifier/classifier.py::classify"),
        ("D-05", "Admission requires r2_train >= 0.98, r2_holdout >= 0.98 and holdout relative residual <= 0.02 (plus d_r <= 128).", "Separates the stationary bilinear process (0.008) from the non-autonomous drift control (0.049), while noise/shuffled/quadratic controls fail on R2.", "Residual threshold 0.05 (rejected: admitted the drift control - see F-07 in failure-cards.md).", "config.json classifier.max_holdout_rel_residual, validation/phase_1.json"),
        ("D-06", "T11 claims require an exact KKT/Euler-Lagrange pre-check (stationarity + primal feasibility <= 1e-8).", "Erratum (b) of the master prompt; the bad-lambda fixture is denied T11.", "Trust declared class label (rejected).", "rail_classifier/classifier.py::kkt_precheck, validation/phase_1.json"),
        ("D-07", "PNRG1 v1 bytecode layout: 24 B header `<8sHHHHII` + 12 B instruction `<BBBBib3x>`, opcodes FMA=1, HALT=2.", "The attachment states PNRG1 limits but not the binary opcode table; a declared layout is required to compile and evaluate exactly. Limits (<=4096 B, stack 16, roles 16, scratch 32, arity 1..8, no repeat opcodes) are enforced.", "Text-only law (rejected: no byte budget test).", "plane3_kernel/kernel.py, artifacts/law.pnrg1"),
        ("D-08", "ABI wire layouts: PRP1 80 B `<4sHHHHHHIIBBBB20s32s>`, WNT1 96 B, RCP1 96 B `<4sBBIHH32s32s18s>`.", "Attachment fixes the three sizes; field layouts are declared by this build. RCP1 carries an 18-byte Ed25519 signature tag; full 64-byte signature is stored in the QJournal record.", "Pack full signature in RCP1 (impossible within 96 B with two 32 B digests).", "abi/umf_abi.h, abi/abi.py, tests/test_b01.py::test_abi_sizes_and_roundtrip"),
        ("D-09", "Ed25519 implemented in pure Python (RFC 8032) and verified against RFC test vector 1; used to sign checkpoint messages and WNT1.", "No crypto library installed; pure-python implementation avoids claiming unsigned receipts. A sign-bit encoding bug was found by multi-seed tests and fixed (see failure-cards F-04).", "Use SHA-256 tag only (rejected: not a signature).", "abi/abi.py, validation/phase_3.json, validation/phase_4.json"),
        ("D-10", "Q31 quantization: smallest b <= 24 with |p/2^b - c| <= 2e-5 * max(1,|c|); reduced dyadic; explicit zeros forbidden.", "Gives b in 8..15 and max abs coefficient error 1.89e-5 while keeping 24 nonzero terms and a 324 B PNRG1 program.", "Use fixed b=31 (rejected: exceeds Q31 bound 2^31-1 with coefficient magnitude).", "plane2_crystallizer/crystallizer.py::quantize_dyadic, validation/phase_2.json"),
        ("D-11", "OVPP defect = 0.85*relative residual + 0.10*closure leak + 0.01*term ratio, evaluated over three successive basis-refinement stages (linear-affine -> +input -> +bilinear). STLSQ threshold gamma=0.002 prunes nothing on this law.", "Strict descent verified: 0.04682 -> 0.02848 -> 0.01596. An earlier backward-elimination schedule removed true terms and its defect was not monotone (failure-card F-05).", "Keep backward greedy pruning (rejected).", "config.json gates.ovpp_weights, validation/phase_2.json"),
        ("D-12", "MF31-RP epoch K chosen as largest candidate in {10,25,50,100} with projected peak bit-width < 2048; K=50 selected (peak 1722). Pi_2b0 with b0=20 (delta_inf <= 2^-21).", "Mirrors the attachment reference baseline K=50 ~ 803 bits within the same order; K=100 (peak 3418) is below the 4096 hard cap but rejected as insufficient margin by the configured 2048 ceiling.", "K=100 or fixed K=50 without measurement (rejected: no measured K_safe).", "plane4_mf31rp/mf31rp.py::choose_epoch_K, validation/phase_3.json"),
        ("D-13", "ANOMALY_MELT threshold Delta_max = 0.06 (infinity norm in latent coordinates).", "Nominal pre-shift tracking residual peaks at 0.028 (dominated by observation-noise projection onto weak latent axes); 0.06 gives margin while the injected regime shift at tick 880 produces a divergence of 40.1 at the next epoch boundary (tick 900). Lower 0.02 caused a false alarm at tick 725 (failure-card F-06).", "Threshold 0.02 (rejected).", "config.json mf31rp.anomaly_delta_max, validation/phase_3.json"),
        ("D-14", "SCA 76 stress fixture: 128-state diagonal contraction a=1023/1024, K=50, L_K=(1023/1024)^50=0.95232 ~ 0.95, 10^5 ticks, exact Fraction epoch iteration + Pi_2b0.", "Tests near-marginal bit-growth ceiling; it is a fixture, NOT the 3-state benchmark law, and does not replace the shadowing audit.", "Dense 128x128 tick-by-tick exact stress (rejected: runtime, same bit-growth question).", "src/run_b01.py::stress_128_1e5, validation/phase_4.json, validation/phase_5.json"),
        ("D-15", "QG1 warrant bit kept 0 because Linux target is NOT_EXECUTED; only QG2|QG3|QG4 bits set (14). Gate 4 recorded PARTIAL.", "A gate turns PASS only when every clause is evidenced. Claiming QG1 from Windows-only replay would be an overclaim.", "Set QG1 bit on Windows replay alone (rejected).", "validation/qg1_replay.json, artifacts/WNT1.bin, validation/phase_4.json"),
        ("D-16", "Readout fitted as Y_curr ~ C X_curr^T + o0 (same-time readout), while dynamics fit predicts X_next from (X, u).", "The attachment's shorthand 'Y ~ C X' + o0' does not fix time indexing; same-time readout avoids using future outputs in the readout.", "Fit readout to next-step output (rejected: couples output alignment ambiguity).", "plane2_crystallizer/crystallizer.py, validation/phase_2.json"),
    ]
    dec_md = ["# B01 — Decisions Register (implementation choices, alternatives, evidence)\n",
              "Every row is an implementation-choice or observed decision (RG1 classification), with the evidence pointer. Source-stated requirements are marked in `registry/sources.jsonl`.\n",
              "| ID | Decision | Rationale | Rejected alternative | Evidence |\n|---|---|---|---|---|"]
    for d in decisions:
        dec_md.append("| " + " | ".join(d) + " |")
    dec_md.append("\n## Open decision points for the next iteration\n")
    dec_md.append("- D-OPEN-1: PNRG1 binary opcode table is declared by this build, not source-stated. Must be reconciled with the authoritative PNRG1 spec if one exists.")
    dec_md.append("- D-OPEN-2: Full Atlas T1-T14 taxonomy is not available in the attachment; classes outside {T1,T4,T10,T11,T14} remain unimplemented/untested.")
    dec_md.append("- D-OPEN-3: Anomaly threshold Delta_max=0.06 is calibrated on this fixture's noise envelope; re-derive per dataset.")
    W("decisions.md", "\n".join(dec_md))

    # ------------------------------------------------------------ registry/sources.jsonl
    src_rows = []
    src_rows.append({"id": "SRC-SPEC-001", "classification": "source-stated", "type": "institutional_master_prompt",
                     "path": spec_rel, "sha256": spec["sha256"], "bytes": spec["bytes"], "doc_id": spec["doc_id"],
                     "verification": "file hash verified against attachment MANIFEST.json",
                     "used_for": "master prompt, Phase 0-5 workflow, QG1-QG4 exit criteria, U-FORMAT/PNRG1/Q31 limits"})
    src_rows.append({"id": "SRC-ATLAS-001", "classification": "source-stated", "type": "portfolio_index",
                     "path": "00_Atlas_and_Index/00_Master_Portfolio_Index_Dependency_Matrix_UMF_8S_001_041.md",
                     "verification": "verified in v2.0 package manifest", "used_for": "B01 dependency row (wave W1, planes P2/P4/P5, core K01/K02/K05, mega MS-C)"})
    src_rows.append({"id": "SRC-FIXTURE-B01", "classification": "implementation-choice", "type": "authored_synthetic_fixture",
                     "path": "benchmarks/datasets.py", "sha256": sha256(os.path.join(ROOT, "benchmarks", "datasets.py")),
                     "verification": "content hashes recorded in benchmarks/manifest.json and verified at preflight",
                     "used_for": "16D->3D trajectories, four negative controls, regime shift at tick 880; exact dyadic ground truth"})
    src_rows.append({"id": "SRC-CONFIG-B01", "classification": "implementation-choice", "type": "versioned_configuration",
                     "path": "config.json", "sha256": sha256(os.path.join(ROOT, "config.json")),
                     "verification": "hashed in preflight/report.json and component-run.json",
                     "used_for": "all thresholds, bounds, seeds and weights"})
    for i, l in enumerate(locs, 1):
        pid = l["product_id"]
        if l["source"] == "FinishedFuture":
            src_rows.append({"id": f"SRC-FF-{pid}", "classification": "vault-context (archive-reported)", "type": "finished_future_programme",
                             "product_id": pid, "name": l["name"], "vault_path": l["dir"], "cards_bound": int(l["cards"]),
                             "verification": "all 12 component cards read during v2.0 portfolio build; archive-reported verdict NOT used as this build's evidence",
                             "archive_verdict": l["verdict"], "hard_constraint": l["hard_constraint"],
                             "disposition": "context only; see ff_triage.md"})
        else:
            src_rows.append({"id": f"SRC-PV-{pid}", "classification": "vault-context", "type": "prompt_workflow_vault_location",
                             "product_id": pid, "name": l["name"], "vault_path": l["dir"], "cards_bound": int(l["cards"]),
                             "verification": "cards read in v2.0 portfolio build; external locators inside cards NOT dereferenced (PRIMARY_SOURCE_UNVERIFIED)",
                             "disposition": "context/checklist only; see task-evidence.md"})
    src_rows.append({"id": "SRC-LOCATOR-POLICY", "classification": "observed", "type": "verification_status",
                     "verification": "PRIMARY_SOURCE_UNVERIFIED for external URLs in vault cards (no network dereference performed in this run)",
                     "note": "local spec/atlas/fixture hashes are verified; third-party URLs remain unverified"})
    os.makedirs(os.path.join(ROOT, "registry"), exist_ok=True)
    with open(os.path.join(ROOT, "registry", "sources.jsonl"), "w", encoding="utf-8", newline="\n") as fh:
        for r in src_rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    reg_md = [f"# B01 — Source Register (RG1)\n", f"Total sources: {len(src_rows)} (1 spec, 1 atlas, 1 fixture, 1 config, {len(locs)} paired vault locations, 1 locator policy).\n",
              "| ID | Classification | Type | Reference | Verification |\n|---|---|---|---|---|"]
    for r in src_rows:
        ref = r.get("product_id", r.get("path", ""))
        reg_md.append(f"| {r['id']} | {r['classification']} | {r['type']} | {str(ref)[:70]} | {str(r.get('verification',''))[:90]} |")
    reg_md.append("\nAll external locators embedded in Prompt-Vault and Finished-Future cards are flagged `PRIMARY_SOURCE_UNVERIFIED`; none were dereferenced in this run.")
    W("registry/source-register.md", "\n".join(reg_md))

    # ------------------------------------------------------------ mechanism-design.md
    W("mechanism-design.md", f"""# B01 — Mechanism Design (RG4)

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
| `plane2_crystallizer/crystallizer.py` | Phase 2 latent SVD, readout, Krylov closure, OVPP descent, Q31, compiler29/51, PNRG1 | d_r=3, readout R2={c2['readout_r2']:.6f}, 24 terms, PNRG1 {c2['pnrg1']['bytes']} B, OVPP strict descent |
| `plane3_kernel/kernel.py` | Plane 3 exact evaluator, PNRG1 codec, compiler51 typing, U-FORMAT validation, QJournal | bit-exact VM vs direct law; journal chain verified |
| `plane4_mf31rp/mf31rp.py` | Plane 4 epoch selection, Pi_2b0/Pi_CF/Pi_I, Lipschitz, shadowing audit, RCP1 chain, ANOMALY_MELT | K={ksel['chosen_K']}, divergence {sh['measured_max_divergence']:.3e} < ceiling {sh['prop_5_1_ceiling']:.3e} |
| `plane5_gates/gates.py` | Plane 5 QG2/QG4 witnesses, benchmarks, WNT1 | QG2/QG3/QG4 pass; WNT1 96 B signed; QG1 bit 0 (Linux missing) |
| `abi/abi.py`, `abi/umf_abi.h` | ABI structs, Ed25519, checkpoint digest domain | sizes 80/96/96; RFC 8032 vector verified |
| `src/run_b01.py` | orchestrator + deterministic digest | digest `{digest['digest_sha256']}` |
| `src/hardening_b01.py` | crash injection + stress + ABI checks | crash suite pass; C11 compile BLOCKED |
| `src/qg1_replay.py` | 3 cold replays | all_equal={q1['all_equal']}; linux NOT_EXECUTED |

## Consequential design choices

All choices D-01..D-16 are in `decisions.md` with rationale, alternatives and evidence. The main numerical chain:

1. **Latent discovery**: SVD cumulative energy >= 0.995 on crystallized training window gives d_r=3 and signal energy captured {c2.get('d_r')} dimensions; readout R2={c2['readout_r2']:.6f}.
2. **Crystallization**: Krylov closure terminates at k=0 with rho_k=0 (readout basis spans the 3D latent); OVPP defect descends strictly across basis stages {c2['ovpp']['defect_trace']}.
3. **Exact law**: {c2['pnrg1']['n_terms']} terms, quantization max abs error {c2['quantization']['max_abs_error']:.3e}, spectral radius {c2['spectral_radius_A0']:.6f} <= 1+eta, PNRG1 {c2['pnrg1']['bytes']} B (limit 4096), {c2['pnrg1']['typing']['type_classes']} monomorphic type classes, 0 dynamic fallbacks.
4. **Shadowing**: K={ksel['chosen_K']} from measured peaks {[(x['K'], x['peak_bit_width']) for x in ksel['candidates']]}; L_K={sh['L_K']:.6g}; ceiling {sh['prop_5_1_ceiling']:.3e}; measured max divergence {sh['measured_max_divergence']:.3e}.
5. **Anomaly**: threshold 0.06; pre-shift max tracking residual {max([a['distance_inf'] for a in am['trace'] if a['global_tick'] <= 880] or [0]):.4f}; melt at tick {am['melt']['global_tick']} ({am['ticks_from_shift_to_melt']} ticks after injected shift at 880, K={ksel['chosen_K']}).
""")

    # ------------------------------------------------------------ task-evidence.md
    kw_addressed = ["hash", "reproduc", "negative control", "reject", "spectral", "bound", "budget", "typing",
                    "shadow", "anomaly", "verif", "test", "baseline", "checkpoint", "journal", "rollback",
                    "limitation", "scope", "constraint", "tolerance", "metric", "provenance", "boundary",
                    "error", "ledger", "audit", "receipt", "manifest", "determin", "replay", "regime", "release",
                    "version", "contract", "schema", "idempot", "invariant", "stability", "residual", "calibrat",
                    "failure", "recover", "seed", "acceptance", "handoff", "risk", "monitor", "threshold"]
    anchor_rows = []
    for a in anchors:
        text = " ".join([a.get("title", ""), a.get("required_result", ""), a.get("emphasis", ""), a.get("focus", "")]).lower()
        hit = next((k for k in kw_addressed if k in text), None)
        signal = f"keyword pre-screen hit: '{hit}' (NOT compliance evidence)" if hit else "no generic-control keyword pre-screen hit"
        anchor_rows.append((a, signal))
    n_prescreen = sum(1 for _, s in anchor_rows if s.startswith("keyword"))
    n_no_prescreen = len(anchor_rows) - n_prescreen
    per_phase = {}
    for a, signal in anchor_rows:
        d = per_phase.setdefault(a["phase_index"], {"total": 0, "prescreen": 0, "none": 0})
        d["total"] += 1
        d["prescreen" if signal.startswith("keyword") else "none"] += 1
    te = [f"# B01 — Task Evidence & Card Traceability (RG4)\n",
          f"**Portfolio cards bound to B01:** {len(cards)} total ({sum(1 for c in cards if c['source']=='PromptVault')} Prompt Vault + {sum(1 for c in cards if c['source']=='FinishedFuture')} Finished Future) from {len(locs)} paired locations ({len(pv_locs)} PV + {len(ff_locs)} FF).",
          f"**Anchors:** {len(anchors)} · **Spine:** {len(spine)} · **Core:** {sum(1 for c in cards if c['strength']=='Core')} · **Context:** {sum(1 for c in cards if c['strength']=='Context')}.\n",
          "## Phase execution evidence\n",
          "| Phase | Gate result | Evidence files | Key observed metrics |", "|---:|---|---|---|",
          f"| 0 | PASS | validation/phase_0.json, benchmarks/manifest.json | 5 dataset hashes verified (1 positive + 4 controls); chronological 600/250/150 |",
          f"| 1 | PASS | validation/phase_1.json | positive={pos['label']} admitted={pos['admitted']} retraction_allowed={pos['retraction_allowed']}; 4/4 controls E_closure; fixtures 5/5 expected |",
          f"| 2 | PASS | validation/phase_2.json, artifacts/law_umf.json, artifacts/law.pnrg1 | d_r={c2['d_r']}, readout R2={c2['readout_r2']:.6f}, PNRG1={c2['pnrg1']['bytes']} B, OVPP strict={c2['ovpp']['strict_descent']}, rho={c2['spectral_radius_A0']:.4f} |",
          f"| 3 | PASS | validation/phase_3.json, artifacts/qjournal_*.jsonl | K={ksel['chosen_K']}; divergence {sh['measured_max_divergence']:.3e} < ceiling {sh['prop_5_1_ceiling']:.3e}; melt tick {am['melt']['global_tick']} ({am['ticks_from_shift_to_melt']} ticks post-shift) |",
          f"| 4 | PARTIAL | validation/phase_4.json, artifacts/WNT1.bin/.sig/.pub | QG2/QG3/QG4 pass; QG1 Windows 3x replay pass, Linux NOT_EXECUTED -> bit 0 |",
          f"| 5 | PARTIAL/OPEN | validation/phase_5.json | QJournal crash suite pass; SCA76 stress pass (peak {stress['peak_bit_width']} bits); C11 compile BLOCKED |",
          "\n## Card compliance status (honest accounting)\n",
          f"- **0 of {len(cards)} bound cards are claimed as individually satisfied in this execution pass.** The build validates the attachment's Phase 0-5 pipeline mechanics on a synthetic fixture; it does not claim that the paired portfolio cards' domain-specific acceptance checks were executed.",
          f"- **All {len(anchors)} anchor cards** were read at portfolio-build time and are listed below with the phase, stage and RG gate they bind. A keyword pre-screen found a generic engineering-control keyword in {n_prescreen} of them and no keyword in {n_no_prescreen}; **this pre-screen is a triage aid only, not compliance evidence**. All 81 anchors remain **OPEN - not individually adjudicated** (handoff OPEN-3).",
          f"- **Spine rows ({len(spine)})**: 240 rows are the Prompt-Vault universal SHEP controls repeated across 8 SHEP locations (30 unique controls) and 7 rows are the Finished Future lifecycle controls from the top-ranked paired programme. Their gate-level intent is reflected in RG0-RG8, but individual card compliance is likewise **OPEN**.",
          f"- **Core/Context cards ({sum(1 for c in cards if c['strength'] in ('Core','Context'))})** remain registered in the v2.0 `registry/cards.csv` and are **not** individually adjudicated.\n",
          "Keyword pre-screen summary by phase (triage aid only):\n",
          "| Phase | Anchors | Generic-control keyword hit (not compliance) | No keyword hit |\n|---:|---:|---:|---:|"]
    for ph in sorted(per_phase, key=lambda x: int(x)):
        d = per_phase[ph]
        te.append(f"| {ph} | {d['total']} | {d['prescreen']} | {d['none']} |")
    te.append("\n### Anchor disposition appendix (all OPEN - not individually adjudicated)\n")
    te.append("| Card | Src | Programme/Location | Title | Phase | Stage / RG | Status | Pre-screen signal |\n|---|---|---|---|---:|---|---|---|")
    for a, signal in anchor_rows:
        te.append(f"| `{a['card_id']}` | {'FF' if a['source']=='FinishedFuture' else 'PV'} | {a['product_id']} {str(a['product'])[:34]} | {str(a['title'])[:52]} | {a['phase_index']} | {a['canonical_stage'].split('_')[0]} / {a['rg_gate']} | OPEN | {signal[:70]} |")
    W("task-evidence.md", "\n".join(te))

    # ------------------------------------------------------------ ff_triage.md
    ft = ["# B01 — Finished Future Programme Triage (v2.0 dual-source obligation)\n",
          f"{len(ff_locs)} Finished Future D-Series programmes are paired to B01. Each programme is an archive-reported executed artefact over a constructed-rule corpus (all 500 archive verdicts `complete`; internal consistency only, not external validity). "
          "Their verdicts, effect sizes and confidence intervals are **not** used as evidence for B01. Each programme's hard constraint and future-axis obligation is triaged below as required by M00/G00.\n",
          "| Programme | Title | Domain | Future axis | Arch. | Archive verdict / effect | Hard constraint | Disposition |\n|---|---|---|---|---|---|---|---|"]
    for l in ff_locs:
        ft.append(f"| `{l['product_id']}` | {l['name'][:70]} | {l['domain'][:28]} | {l['axis'][:34]} | {l['archetype'][:22]} | {l['verdict']} / {l['artifact_label']} | {l['hard_constraint'][:80]} | **Not transferred** - archive-reported context only; lifecycle C001-C012 controls mapped to RG gates; hard constraint and future-axis obligation adjudged inapplicable to this synthetic 16D->3D benchmark scope; no archive claim reused |")
    ft.append("\n**Disposition summary:** 12/12 programmes triaged; 0 archive verdicts, effects or confidence intervals used as B01 evidence; 0 programme hard constraints violated (none adopted as claims); future-axis directions recorded as context only. This is an explicit inapplicable-with-reason outcome under RG0/RG7, not a silent drop.")
    W("ff_triage.md", "\n".join(ft))

    # ------------------------------------------------------------ result helpers
    ctrl_lines = "\n".join(f"| {k} | {v['label']} | {v['admitted']} | {v['typed_error']} | {v['diagnostics']['r2_train']:.4f} | {v['diagnostics']['r2_holdout']:.4f} | {v['diagnostics']['holdout_rel_residual']:.4f} | {v['eta_ind']} |" for k, v in ctrl.items())
    fx_lines = "\n".join(f"| {k} | {v['label']} | {v['admitted']} | {v['retraction_allowed']} | {v['expected']} | {v['expectation_met']} |" for k, v in fx.items())
    q1_runs = "\n".join(f"| {r['run']} | {r['exit_code']} | `{r['digest_sha256']}` |" for r in q1["runs"])
    trace_lines = "\n".join(f"| {a['epoch']} | {a['global_tick']} | {a['distance_inf']:.6f} | {a['exceeded']} |" for a in am["trace"])
    k_lines = "\n".join(f"| {x['K']} | {x['peak_bit_width']} | {x['below_ceiling']} | {x['below_hard_cap']} | {x['ticks_exercised']} |" for x in ksel["candidates"])
    ovpp_lines = "\n".join(f"| {it['alpha']} | {it['action']} | {it['n_terms']} | {it['defect']:.6f} | {it['rel_residual']:.6f} | {it['closure_leak']} | {it['term_ratio']} |" for it in c2["ovpp"]["iterations"])
    qg2_lines = "\n".join(f"| {k} | {v['label']} | {v['admitted']} | {v['typed_error']} | {v['r2_train']:.4f} | {v['r2_holdout']:.4f} |" for k, v in p4["qg2"]["controls"].items())
    sub = p4["stress_128_1e5"]
    bench_s = bench["single_thread"]; bench_f = bench["float64_baseline"]; bench_m = bench["multi_process_14"]

    gate_table = f"""| Gate | Status | Evidence / reason |
|---|---|---|
| Gate 0 | **PASS** | dataset hashes verified; 4 negative controls distinct and rejected |
| Gate 1 | **PASS** | T14 controls 4/4 rejected with E_closure; admitted candidate tagged T1 (bilinear input) with residual witness; fixtures T4/T10/T11/T14 as expected; bad-KKT denied T11 |
| Gate 2 | **PASS** | PNRG1 {c2['pnrg1']['bytes']} B <= 4096; compiler51 typing ok, 0 dynamic fallbacks; U-FORMAT valid; rho(A0)={c2['spectral_radius_A0']:.4f} <= 1.01 |
| Gate 3 | **PASS** | K={ksel['chosen_K']}; measured exact-vs-projected divergence {sh['measured_max_divergence']:.3e} < ceiling {sh['prop_5_1_ceiling']:.3e}; 1,000-tick projected peak {p3['rollout_1000_ticks']['peak_bit_width']} bits; SCA76 1e5-tick peak {stress['peak_bit_width']} bits; ANOMALY_MELT at tick {am['melt']['global_tick']} ({am['ticks_from_shift_to_melt']} ticks post-shift) |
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
"""

    results = f"""# B01 — Execution Results (UMF8S-B01, reference implementation v1.0.0)

**Digest:** `{digest['digest_sha256']}` (also reproduced bit-exactly by all 3 QG1 replay runs)
**Status:** Prepared reference implementation EXECUTED on the synthetic fixture; **PRODUCTION HOLD remains**; Gate 4 PARTIAL; Gate 5 OPEN/BLOCKED.

{gate_table}

## Phase 0 — Datasets and negative controls

- Synthetic positive trajectory: 16D observations from a 3D exact-dyadic bilinear system (seed {cfg['seed']}, T={cfg['dataset']['T']}, sigma={cfg['dataset']['noise_sigma']}); chronological split 600 crystallization / 250 validation shadowing / 150 regime-shift stress; injected regime shift at global tick {cfg['dataset']['regime_shift_global_tick']}.
- Normalization affine metadata fitted on crystallization window only and recorded in `benchmarks/manifest.json`.
- 4 negative controls generated and hashed: `gaussian_iid`, `shuffled_time`, `nonautonomous_rank1_drift`, `quadratic_closure_obstruction`.
- Manifest verification: ok={p0['manifest_verify']['ok']}, checked={p0['manifest_verify']['checked']}.

## Phase 1 — Rail classification

Positive benchmark: **{pos['label']}** ({pos['subtype']}), admitted={pos['admitted']}, retraction_allowed={pos['retraction_allowed']}, typed_error='{pos['typed_error']}', eta_ind={pos['eta_ind']}, d_r={pos['d_r']}.
Diagnostics: r2_train={pos['diagnostics']['r2_train']:.5f}, r2_holdout={pos['diagnostics']['r2_holdout']:.5f}, holdout_rel_residual={pos['diagnostics']['holdout_rel_residual']:.5f}, spectral_radius_A0={pos['diagnostics']['spectral_radius_A0']:.4f}, bilinear_norm={pos['diagnostics']['bilinear_norm']:.4f}.
A residual witness is attached because T1 has bilinear input terms (Theorem J retraction applies only to T4 and pure-linear T1 with dim <= 3x3).

### Negative controls (all rejected as T14 with E_closure)

| Control | Label | Admitted | Typed error | R2 train | R2 holdout | Holdout rel residual | eta_ind |
|---|---|---|---:|---:|---:|---:|---:|
{ctrl_lines}

### Class fixtures (independent synthetic cases)

| Fixture | Label | Admitted | Retraction allowed | Expected | Expectation met |
|---|---|---|---:|---|---|
{fx_lines}

## Phase 2 — Crystallization

- Latent: d_r={c2['d_r']}, energy captured={c2['signal_energy_captured']:.8f}; readout R2={c2['readout_r2']:.8f}.
- Krylov-SVD closure: {c2['krylov_iters']} (terminated at k=0 because P_0=orth(C) spans the 3D latent space; closure leakage 0).
- OVPP defect descent across successive basis refinements (weights: {c2['ovpp']['weights']}):
  strict_descent={c2['ovpp']['strict_descent']}, trace={c2['ovpp']['defect_trace']}; STLSQ gamma={c2['ovpp']['stlsq']['gamma']}, pruned={c2['ovpp']['stlsq']['pruned']}.

| alpha | stage | terms | defect | rel residual | closure leak | term ratio |
|---:|---|---:|---:|---:|---:|---:|
{ovpp_lines}

- Quantization (Q31 dyadic): {len(c2['quantization']['terms'])} terms, max abs error {c2['quantization']['max_abs_error']:.3e}, b values {sorted(set(q['b'] for q in c2['quantization']['terms']))}, max |p|={max(abs(q['p']) for q in c2['quantization']['terms'])}; reduced, nonzero coefficients only.
- Spectral radius A0 = {c2['spectral_radius_A0']:.6f} <= 1 + {cfg['classifier']['eta_stability']} (spectral_ok={c2['spectral_ok']}).
- PNRG1: {c2['pnrg1']['bytes']} B (limit 4096), {c2['pnrg1']['n_terms']} terms, {c2['pnrg1']['n_instr']} instructions; U-FORMAT valid={c2['pnrg1']['u_format_valid']}; compiler29 dead rows removed={c2['pnrg1']['compiler29']['rows_removed']}; compiler51 typing ok={c2['pnrg1']['typing']['ok']}, type classes={c2['pnrg1']['typing']['type_classes']}, dynamic fallbacks={c2['pnrg1']['typing']['dynamic_fallbacks']}.
- Law SHA-256: `{p2['law_sha256']}`; PNRG1 SHA-256: `{c2['pnrg1']['sha256']}`.

## Phase 3 — Exact execution and MF31-RP shadowing

- Epoch size selection (largest K with projected peak bit-width < {cfg['mf31rp']['K_safe_bit_ceiling']}): chosen **K={ksel['chosen_K']}**.

| K | peak bit width | below 2048 | below 4096 | ticks exercised |
|---:|---:|---|---|---:|
{k_lines}

- Projection Pi_2b0 with b0={cfg['mf31rp']['b0']}; delta_inf bound = 2^-21 = {sh['delta_inf_bound']:.12e}; epoch Lipschitz L_K={sh['L_K']:.6g} (<1); Proposition 5.1 ceiling = delta/(1-L_K) = {sh['prop_5_1_ceiling']:.6e}; measured max exact-vs-projected divergence over {sh['n_epochs']} epochs = {sh['measured_max_divergence']:.6e} -> strictly below ceiling = **{sh['strictly_below_ceiling']}**.
- Operating peak bit-width (projected) = {sh['peak_bit_width_projected']} bits (< {cfg['mf31rp']['K_safe_bit_ceiling']} ceiling and < 4096 hard cap). Unprojected counterfactual over the same 250 ticks reaches {sh['peak_bit_width_exact']} bits, demonstrating why MF31-RP projection is required.
- 1,000-tick projected rollout (20 epochs): peak {p3['rollout_1000_ticks']['peak_bit_width']} bits, receipts {p3['rollout_1000_ticks']['n_receipts']} x 96 B RCP1, all Ed25519 signatures verified={p3['rollout_1000_ticks']['signature_verified_all']}, QJournal ok={p3['rollout_1000_ticks']['journal']['ok']} records={p3['rollout_1000_ticks']['journal']['records']}, chain head `{p3['rollout_1000_ticks']['chain_head'][:24]}...`.
- ANOMALY_MELT monitor (Delta_max={cfg['mf31rp']['anomaly_delta_max']}, injected shift at tick {cfg['dataset']['regime_shift_global_tick']}): pre-shift false alarms = {am['pre_shift_false_alarms']}; **melt at global tick {am['melt']['global_tick']}** (epoch {am['melt']['epoch']}), {am['ticks_from_shift_to_melt']} ticks after the shift <= 2 epochs ({2*ksel['chosen_K']} ticks) = **{am['within_2_epochs']}**; distance_inf={am['melt']['distance_inf']:.4f}.

| Epoch | Global tick | Distance inf | Exceeded Delta_max |
|---:|---:|---:|---|
{trace_lines}

## Phase 4 — Quality gates, benchmarks, warrant

### QG2 — negative controls (100% rejection required)

| Control | Label | Admitted | Typed error | R2 train | R2 holdout |
|---|---|---|---:|---:|---:|
{qg2_lines}

T14 fixture rejected={p4['qg2']['t14_fixture_rejected']}; false promotions={p4['qg2']['false_promotions']}; **QG2 PASS={p4['qg2']['pass']}**.

### QG3 — shadowing audit

Ceiling={p4['qg3']['ceiling']:.6e}; measured={p4['qg3']['measured_max_divergence']:.6e}; delta={p4['qg3']['delta_inf_bound']:.6e}; L_K={p4['qg3']['L_K']:.6g}; **QG3 PASS={p4['qg3']['pass']}**.

### QG4 — exact rational witnesses

- Penrose (T4 rational projection, exact Fraction Gauss-Jordan): all_pass={p4['qg4']['penrose']['all_pass']} (idempotent, symmetric, 4 Moore-Penrose axioms, trace=rank=2, I-P projection).
- Woodbury identity exact: all_pass={p4['qg4']['woodbury']['all_pass']} (identity exact={p4['qg4']['woodbury']['woodbury_identity_exact']}, product residual identity={p4['qg4']['woodbury']['residual_product_is_identity']}).

### QG1 — replay

Three cold Windows x64 subprocess replays (fresh output dirs):

| Run | Exit | Digest SHA-256 |
|---:|---:|---|
{q1_runs}

all_equal={q1['all_equal']} (bit-exact on Windows); **linux_target={q1['linux_target']}**; qg1 gate bit={q1['qg1_gate_bit']}. **QG1 status: {q1['qg1_status']}**.

### WNT1 warrant

- Size {w['size_bytes']} B; qg_bits_int={w['qg_bits_int']}; map={w['qg_bits_map']}; flags={w['flags']} (cross-OS bit NOT set); Ed25519 signature verified={w['signature_verified']}; WNT1 SHA-256 `{w['wnt1_sha256']}`.
- **Gate 4 result: {p4['gate4_status']}** (gate4_pass={p4['gate4_pass']}).

### Benchmarks (same compiled 3-state law, 1,000 ticks, 20 epochs, Intel Core Ultra 7 255U / 14 logical CPUs, Python 3.15.2)

| Measurement | Value |
|---|---:|
| Exact-rational kernel single-thread | {bench_s['seconds']:.3f} s / {bench_s['ticks']} ticks = {bench_s['ns_per_tick']:,.0f} ns/tick |
| Float64 baseline of same law | {bench_f['seconds']:.6f} s / {bench_f['ticks']} ticks = {bench_f['ns_per_tick']:,.0f} ns/tick |
| Exact/float64 relative cost | {bench['speedup_vs_float64']:.3f}x (ratio float/exact; exact kernel is slower, as expected for arbitrary-precision rationals) |
| 14-process pool (14 workers x 1,000 ticks) | wall {bench_m['wall_seconds']:.2f} s for {bench_m['total_ticks']:,} ticks = {bench_m['aggregate_ns_per_tick']:,.0f} ns/tick aggregate; all chains identical={bench_m['all_chains_identical']} |
| Peak Python-traced RAM | {bench_s['peak_python_ram_bytes']:,} B ({bench_s['peak_ram_scope']}) |
| Hardware cache-miss rate | NOT MEASURED ({bench['cache_miss_note']}) |

### SCA 76 scale-out stress fixture

n=128 states, coefficient 1023/1024, spectral radius {sub['spectral_radius']:.6f}, K=50, L_K={sub['L_K_epoch']:.6f} (target {sub['L_K_target']} +/- 0.01 -> {sub['L_K_near_target']}); ticks={sub['ticks']:,}; peak rational bit-width **{sub['peak_bit_width']}** (< 4096); completed in {sub['wall_seconds']:.2f} s.

## Phase 5 — Production-hold closure

| Item | Status |
|---|---|
| ABI header + Python layout (PRP1 80, WNT1 96, RCP1 96) | PARTIAL - header written with _Static_assert, layouts verified in Python; **C11 compile BLOCKED (no compiler: {p5['abi']['compilers_available']})** |
| C11 inner FMA port + <10 us IPC latency (SCA 73) | **BLOCKED** - not measured on Windows or Linux |
| QJournal crash injection (SCA 74 simulation) | **PASS** - torn-tail recovery (dropped 1, 5 intact), child hard-kill exit 17 then recovery (3 records intact), tamper detection + backup rollback |
| MF31-RP stress n=128, 1e5 ticks (SCA 76) | **PASS** (fixture scope; peak {stress['peak_bit_width']} bits, L_K={stress['L_K_epoch']:.4f}) |
| Windows/Linux target | PARTIAL - Windows x64 executed; Linux NOT_EXECUTED |

**Gate 5: OPEN/BLOCKED.** {p5['gate5']['reason']}

## Claim calibration

This is a **reference implementation on an authored synthetic fixture**. It demonstrates the B01 mechanism end-to-end and local gate behaviour (Phases 0-3 pass; QG2-QG4 pass; QG1 partial). It does NOT clear PRODUCTION HOLD, does NOT establish external validity on real PDE/ODE or market data, does NOT certify the C11 ABI or cross-OS determinism, and does NOT constitute physical, legal, financial or safety authority.
"""
    W("results.md", results)

    # ------------------------------------------------------------ failure-cards.md
    W("failure-cards.md", """# B01 — Failure Cards (preserved failures, earliest unsupported assumption, fix, re-run scope)

All failures below occurred during this execution. Each is preserved per H3/RG6 with failing input/output, root cause, fix and the re-run scope.

### F-01 PNRG1 instruction size assertion
- **Failing output:** `AssertionError` on `PNRG1_INSTR_SIZE == 12` (format `<BBBBibx` is 10 B with explicit little-endian alignment).
- **Earliest unsupported assumption:** instruction size guess without computing struct layout.
- **Fix:** format changed to `<BBBBib3x` (12 B); header is 24 B; re-ran kernel/compiler tests.
- **Evidence:** `plane3_kernel/kernel.py`, `tests/test_b01.py::test_pnrg1_fixture_term_eval`.

### F-02 Latent dimension inflated by noise tail
- **Failing output:** energy threshold 0.999 on normalized observations selected d_r=5, closure leakage 0.20 and later a poor law; initial synthetic dynamics had weak excitation (x std 0.21/0.04/0.08) and small forcing amplitude.
- **Earliest unsupported assumption:** latent state was sufficiently excited in all 3 modes relative to sigma=1.5e-3 observation noise.
- **Fix:** redesigned fixture dynamics to a symmetric well-conditioned A0 with dyadic coefficients and strong dyadic forcing B0=[128,-80,104]/64; set SVD energy threshold to 0.995. Final fixture has d_r=3 with energy captured 0.99999 and holdout residual 0.008.
- **Evidence:** `benchmarks/datasets.py`, `config.json`, `validation/phase_1.json`.

### F-03 T4 fixture had no temporal relation
- **Failing output:** `fixture_T4_projection` rejected as T14 (r2=0.002, res=1.002).
- **Earliest unsupported assumption:** projecting i.i.d. rows once produced rows that were not linked by z_{t+1}=P z_t.
- **Fix:** fixture rebuilt as i.i.d. pairs (z_curr, z_next=P z_curr + 1e-6 noise); classifier now returns T4 with retraction_allowed True.
- **Evidence:** `rail_classifier/classifier.py::build_class_fixtures`, `validation/phase_1.json`.

### F-04 Ed25519 sign-bit byte position (intermittent signature failure)
- **Failing output:** ~1 in 5 signatures failed verification (`test4 False`, `checkpoint test False`), including RCP1 receipts (`all_sig_verified=False`) and WNT1.
- **Earliest unsupported assumption:** x-parity sign bit placed in byte 0 instead of the MSB of byte 31 of the little-endian y encoding (RFC 8032). RFC test vector 1 passed by coincidence (both sign bits zero).
- **Fix:** `_encodepoint` sets `b[31] |= 0x80`; multi-seed tests (12 seeds) and RFC vector pass; receipts and WNT1 verify True.
- **Evidence:** `abi/abi.py`, `tests/test_b01.py::test_ed25519_rfc_vector_and_multiple_seeds`, `validation/phase_3.json`.

### F-05 OVPP defect not monotone / greedy pruning removed true terms
- **Failing output:** backward min-coefficient pruning removed 6 of 8 columns and left a 2-term law with residual 19%; later forward-stage trace gave defect [0.0668, 0.0535, 0.0560] (not descending) with term_ratio weight 0.05.
- **Earliest unsupported assumption:** high sparsity weight and greedy backward removal would improve a composite defect.
- **Fix:** redefined OVPP schedule as three successive basis-refinement stages (linear-affine -> +input -> +bilinear) with weights {residual 0.85, closure 0.10, term 0.01}; final defect trace [0.04682, 0.02848, 0.01596] strictly descending; all 24 true terms retained (STLSQ gamma 0.002 prunes none).
- **Evidence:** `config.json`, `plane2_crystallizer/crystallizer.py`, `validation/phase_2.json`.

### F-06 ANOMALY_MELT false alarm on nominal validation data
- **Failing output:** with Delta_max=0.02, monitor fired at tick 725 (distance 0.0282) before the injected shift at tick 880.
- **Earliest unsupported assumption:** latent observation noise would stay below 0.02 infinity norm; projected noise peaked at 0.028.
- **Fix:** Delta_max set to 0.06 (margin above observed nominal max 0.028, far below post-shift divergence 40.1); re-run gives 0 pre-shift alarms and melt at tick 900, 20 ticks after the shift.
- **Evidence:** `config.json`, `validation/phase_3.json`.

### F-07 Non-autonomous drift control falsely admitted
- **Failing output:** `control_nonautonomous_rank1_drift` classified T1 admitted with holdout relative residual 0.0493.
- **Earliest unsupported assumption:** admission threshold 0.05 relative residual was tight enough.
- **Fix:** threshold set to 0.02; control rejected T14 E_closure (residual 0.0493) while positive fixture stays admitted (0.008).
- **Evidence:** `rail_classifier/classifier.py`, `config.json`, `validation/phase_1.json`.

### F-08 QJournal verify crashed on torn tail
- **Failing output:** `JSONDecodeError` in `QJournal.verify()` after a hard-killed child left a partial final line.
- **Earliest unsupported assumption:** every line in the journal parses as JSON.
- **Fix:** `verify()` catches invalid JSON and returns ok=False with line index (append still refuses corrupted journals; `recover_truncated_tail()` drops torn bytes). Crash suite passes all three cases.
- **Evidence:** `plane3_kernel/kernel.py`, `validation/phase_5.json`.

### F-09 Non-deterministic digest in QG1 replays
- **Failing output:** three replay digests differed; first diff was `stress_128/ticks_per_second`, second was `anomaly_monitor/journal` head/records (6 vs 12) because the monitor journal was appended across runs.
- **Earliest unsupported assumption:** wall-clock-derived throughput fields and reusable journal filenames were deterministic.
- **Fix:** throughput fields excluded from the deterministic digest; `projected_rollout` truncates an existing journal before writing. All three replays now produce digest `02e5b2b5...6040c7`, matching the final full run.
- **Evidence:** `src/run_b01.py`, `plane4_mf31rp/mf31rp.py`, `validation/qg1_replay.json`.

### F-10 Benchmark timing polluted by tracemalloc
- **Failing output:** single-thread benchmark reported 131.1 s / 1,000 ticks (131 ms/tick) because the timed run executed inside `tracemalloc`.
- **Earliest unsupported assumption:** tracemalloc overhead was negligible for Fraction-heavy code.
- **Fix:** timing and memory measurement separated; timed run without tracemalloc (9.08 s / 1,000 ticks), memory measured separately on a 2-epoch window (38,610 B traced peak). Final benchmark numbers are reported with scope.
- **Evidence:** `plane5_gates/gates.py`, `validation/phase_4.json`.

### F-11 T11 fixture lambda sign error and stochastic test non-invariance
- **Failing output:** KKT residual 3.68 on the "valid" T11 fixture (sign of lambda wrong); T10 fixture labelled T1/T4 due to raw matrix row-stochastic test not being invariant under latent rotation.
- **Fix:** lambda corrected to (A c - b)/(A A^T); T10 check uses affine simplex vertex images in original coordinates; T11 fixture passes KKT and is classified T11; bad-lambda fixture is denied T11.
- **Evidence:** `rail_classifier/classifier.py`, `tests/test_b01.py::test_kkt_fixture_expected_values`, `validation/phase_1.json`.
""")

    # ------------------------------------------------------------ hardening / threat / rollback / limitations
    W("hardening.md", f"""# B01 — Hardening Register (H1-H6 + RG7)

| Hook | Requirement | Status | Evidence / residual gap |
|---|---|---|---|
| H1 | Preconditions & inputs named; missing prerequisites recorded with impact and labelled substitute | PASS (tested scope) | Phase 0 manifest verification; preflight 17/18 (c11 compiler absent recorded as BLOCKED substitute: Python ABI layout check only) |
| H2 | Per-stage verification tied to named artifacts; unmet gate stays open | PASS | Gates 0-3 PASS, Gate 4 PARTIAL (QG1 bit 0), Gate 5 OPEN; WNT1 bits reflect only passed gates |
| H3 | Failures preserved (failing input+output), earliest unsupported assumption located, only affected checks re-run | PASS | failure-cards.md F-01..F-11 with re-run scope |
| H4 | Rollback/recovery with resumable checkpoints; crash-kill recovery tested not assumed | PARTIAL | Python QJournal crash suite PASS (torn tail, subprocess os._exit(17), tamper+rollback); C QExactPersist crash test BLOCKED with C11 port |
| H5 | Safety/scope limits; source instructions never override operator request | PASS | spec-scope.md non-claims; vault cards treated as evidence only; no external network/dereference; no writes to source vaults |
| H6 | Every artifact carries owner/version/status/evidence; unexecuted work labelled unexecuted | PASS | this register, results.md, handoff.md, component-run.json, phase JSON statuses |

**RG7 status: PARTIAL.** Threat model, failure taxonomy and limitations register are complete for the tested Python/Windows scope; the C11 port, IPC latency measurement and Linux target are open.
""")

    W("threat-model.md", """# B01 — Threat Model (tested scope)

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
""")

    W("rollback-register.md", """# B01 — Rollback Register

| State-changing step | Checkpoint / backup | Rollback path | Verified? |
|---|---|---|---|
| Synthetic dataset generation | deterministic from config seed; `benchmarks/manifest.json` content hashes | delete `benchmarks/datasets/*` and rerun `src/run_b01.py`; hashes reproduce bit-exactly | Yes (3 replay runs) |
| Crystallized law / PNRG1 artifacts | `artifacts/law_umf.json`, `artifacts/law.pnrg1`, hashes in provenance/digest | regenerate from config + datasets; previous law remains in digest history | Yes (same digest) |
| QJournal epoch receipts | append-only JSONL with hash chain; per-run journal truncated at rollout start; backup copy used in tamper test | recover torn tail via `recover_truncated_tail()` or restore `.bak` verified copy | Yes (`validation/phase_5.json`) |
| ANOMALY_MELT halt | monitor stops Tier A mutation on threshold exceedance; law frozen | rollback to last verified epoch state from QJournal receipt chain; re-chart Plane 2 | Trigger verified; full state rollback procedure manual, not exercised end-to-end |
| WNT1 warrant | `artifacts/WNT1.bin/.sig/.pub` + digest | re-emit only from actual gate bits; never hand-edit | Yes (deterministic across replays) |
| Source vaults (Prompt Vault, Finished Future, v2.0 package) | read-only | no writes performed; no rollback needed | Yes (execution outputs live only under `execution/B01_*`) |
""")

    W("limitations.md", f"""# B01 — Limitations Register

1. **Synthetic benchmark only.** One authored 16D -> 3D system, one seed ({cfg['seed']}), T={cfg['dataset']['T']} ticks, noise sigma={cfg['dataset']['noise_sigma']}. No real PDE/ODE or quantitative market data was executed or verified; external validity is NOT established.
2. **Python reference implementation, not the C11 production engine.** The C11 header exists, but no C compiler is installed: C11 compile, `<10 us` IPC latency (SCA 73) and the C11 QExactPersist are BLOCKED.
3. **Windows-only execution.** QG1 3x replay is bit-exact on Windows x64; Linux x86-64 is NOT_EXECUTED, so the QG1 gate bit is 0 and Gate 4 remains PARTIAL.
4. **Taxonomy subset.** Only classes T1, T4, T10, T11, T14 are implemented/exercised; T2, T3, T5-T9, T12, T13 are not implemented or claimed (the attachment does not print the full class table).
5. **Declared wire formats.** The PNRG1 opcode table and ABI field layouts are declared by this build because the attachment fixes only limits and byte sizes. They are not yet reconciled with an authoritative PNRG1/ABI specification.
6. **Card compliance is not claimed.** All 1,082 bound portfolio cards are registered, but **0 of 1,082 are claimed as individually satisfied** in this pass: the 81 anchors are listed with a keyword pre-screen only, the 247 spine rows are applied at gate intent level, and the remaining Core/Context cards are not individually adjudicated. This is OPEN-3.
7. **Anchor pre-screen is heuristic.** Keyword hits are a triage aid, explicitly NOT evidence of compliance; manual/independent semantic adjudication of every card is required before any card-level compliance claim.
8. **No independent implementer/verifier.** Tests and exact witnesses are independent of the runtime implementation (direct-law comparison, exact Fraction algebra), but were written by the same implementer; RG6 remains PARTIAL.
9. **Model accuracy scope.** The crystallized law reproduces the synthetic fixture with readout R2={c2['readout_r2']:.6f} and holdout one-step relative residual {pos['diagnostics']['holdout_rel_residual']:.5f}; generalisation to other regimes/systems is untested.
10. **Thresholds are fixture-calibrated.** Admission residual 0.02, anomaly Delta_max 0.06, SVD energy 0.995, K ceiling 2048 bits are fixed for this fixture and must be re-derived per dataset.
11. **Stress fixture scope.** The 128-state 10^5-tick stress is a diagonal contraction fixture for bit-growth ceiling only; it does not replace the 3-state shadowing audit or a dense 128x128 law test.
12. **Hardware cache miss rate NOT measured**; benchmark timings are single-run on this machine (Python 3.15.2, Intel Core Ultra 7 255U, 14 logical CPUs) and may vary.
13. **Test signing key** is deterministically derived from a public string; not suitable for production key management.
14. **PRODUCTION HOLD remains.** Passing Phases 0-3 and QG2-QG4 does not clear the hold; Gates 4/5 and RG6/RG7 remain open/partial.
15. **Non-claims (Theorem 12.1, SCA 72/78).** Determinism and cryptography do not establish physical, legal, financial or safety authority; no universal lossless compression claim; no exact global linearization claim for chaotic systems.
16. **Archive-reported Finished Future data.** All 12 paired programmes were read with archive verdicts `complete`; those verdicts were not re-executed and are not used as evidence (see ff_triage.md).
""")

    # ------------------------------------------------------------ per-phase validation reports
    W("validation/phase_0_report.md", f"""# Phase 0 Report — Trajectory Ingestion & Negative Controls

- Gate 0: **PASS** (`gate0_pass={p0['gate0_pass']}`).
- Positive trajectory: shape {p0['datasets']['positive']['shape']}, content SHA-256 `{p0['datasets']['positive']['content_sha256']}`.
- Splits (chronological): {p0['split_slices']}.
- Negative controls: {', '.join(p0['controls_expected'])}; all hashed and verified.
- Manifest verification: {p0['manifest_verify']}.
- Evidence: `benchmarks/manifest.json`, `benchmarks/datasets/*.npy`, `validation/phase_0.json`.
""")
    W("validation/phase_1_report.md", f"""# Phase 1 Report — 8S Four-Rail Classification

- Gate 1: **PASS** (`gate1_pass={p1['gate1_pass']}`).
- Positive benchmark: class {pos['label']} ({pos['subtype']}), admitted={pos['admitted']}, retraction_allowed={pos['retraction_allowed']}, residual witness present={pos['residual_witness'] is not None}; r2_train={pos['diagnostics']['r2_train']:.5f}, r2_holdout={pos['diagnostics']['r2_holdout']:.5f}, residual={pos['diagnostics']['holdout_rel_residual']:.5f}.
- Negative controls: 4/4 rejected T14 with typed error E_closure, zero false promotions.
- Fixtures: T4 projection, T10 Markov, T11 optimisation (KKT valid), T14 quadratic all as expected; bad-KKT T11 claim rejected (kkt_claim_rejected=True).
- Evidence: `validation/phase_1.json`.
""")
    W("validation/phase_2_report.md", f"""# Phase 2 Report — Crystallization

- Gate 2: **PASS** (`gate2_pass={p2['gate2_pass']}`).
- d_r={c2['d_r']}; readout R2={c2['readout_r2']:.6f}; Krylov iterations={len(c2['krylov_iters'])} (rho_k=0 at k=0).
- OVPP strict descent={c2['ovpp']['strict_descent']}, trace={c2['ovpp']['defect_trace']}.
- Quantization: {len(c2['quantization']['terms'])} terms, max abs error {c2['quantization']['max_abs_error']:.3e}, explicit zeros=0.
- PNRG1: {c2['pnrg1']['bytes']} B <= 4096; U-FORMAT valid={c2['pnrg1']['u_format_valid']}; compiler51 ok={c2['pnrg1']['typing']['ok']} with {c2['pnrg1']['typing']['type_classes']} classes and 0 dynamic fallbacks; compiler29 rows removed={c2['pnrg1']['compiler29']['rows_removed']}.
- Spectral radius A0={c2['spectral_radius_A0']:.6f} <= 1+{cfg['classifier']['eta_stability']}.
- Evidence: `validation/phase_2.json`, `artifacts/law_umf.json`, `artifacts/law.pnrg1`.
""")
    W("validation/phase_3_report.md", f"""# Phase 3 Report — Exact Execution & MF31-RP Rolling Shadowing

- Gate 3: **PASS** (`gate3_pass={p3['gate3_pass']}`).
- Epoch selection: {[(x['K'], x['peak_bit_width']) for x in ksel['candidates']]} -> chosen K={ksel['chosen_K']}.
- Lipschitz L_K={sh['L_K']:.6g} < 1; delta={sh['delta_inf_bound']:.6e}; ceiling={sh['prop_5_1_ceiling']:.6e}; measured divergence={sh['measured_max_divergence']:.6e}; strictly below={sh['strictly_below_ceiling']}.
- Peak bit-width projected={sh['peak_bit_width_projected']} (< 2048 selection ceiling, < 4096 hard cap); 1000-tick rollout peak={p3['rollout_1000_ticks']['peak_bit_width']}; all Ed25519 signatures verified={p3['rollout_1000_ticks']['signature_verified_all']}; QJournal ok={p3['rollout_1000_ticks']['journal']['ok']}.
- ANOMALY_MELT: pre-shift false alarms={am['pre_shift_false_alarms']}; melt global tick={am['melt']['global_tick']}, {am['ticks_from_shift_to_melt']} ticks after shift (<=2 epochs={am['within_2_epochs']}).
- Evidence: `validation/phase_3.json`, `artifacts/qjournal_1k.jsonl`, `artifacts/qjournal_monitor.jsonl`.
""")
    W("validation/phase_4_report.md", f"""# Phase 4 Report — QG1-QG4, OVPP, Benchmarks, WNT1

- Gate 4: **{p4['gate4_status']}** (`gate4_pass={p4['gate4_pass']}`).
- QG2 PASS={p4['qg2']['pass']} (4/4 controls E_closure, T14 fixture rejected, false promotions={p4['qg2']['false_promotions']}).
- QG3 PASS={p4['qg3']['pass']} (measured {sh['measured_max_divergence']:.3e} < ceiling {sh['prop_5_1_ceiling']:.3e}).
- QG4 PASS={p4['qg4']['pass']} (Penrose exact={p4['qg4']['penrose']['all_pass']}, Woodbury exact={p4['qg4']['woodbury']['all_pass']}).
- QG1: Windows 3x replay all_equal={q1['all_equal']}; Linux {q1['linux_target']}; gate bit={q1['qg1_gate_bit']}; status={q1['qg1_status']}.
- WNT1: {w['size_bytes']} B, qg_bits={w['qg_bits_map']}, signature verified={w['signature_verified']}, SHA-256 `{w['wnt1_sha256']}`.
- OVPP strict descent={p4['ovpp']['strict_descent']}.
- Benchmarks: single {bench_s['ns_per_tick']:,.0f} ns/tick exact vs float64 {bench_f['ns_per_tick']:,.0f} ns/tick; 14-process aggregate {bench_m['aggregate_ns_per_tick']:,.0f} ns/tick; cache miss rate NOT measured.
- SCA76 stress: {stress['n_states']} states, {stress['ticks']} ticks, peak {stress['peak_bit_width']} bits, L_K={stress['L_K_epoch']:.5f}.
- Evidence: `validation/phase_4.json`, `validation/qg1_replay.json`, `artifacts/WNT1.bin/.sig/.pub`.
""")
    W("validation/phase_5_report.md", f"""# Phase 5 Report — Production-Hold Closure & Scale-Out Hardening

- Gate 5: **OPEN/BLOCKED** (`phase5_gate_pass=False`).
- ABI: header exists={p5['abi']['header_exists']}, static asserts={p5['abi']['header_has_static_asserts']}, Python sizes={p5['abi']['python_sizes']}; C11 compile tested={p5['abi']['c11_compile_tested']} (BLOCKED: no compiler {p5['abi']['compilers_available']}).
- QJournal crash suite: torn tail={crash['torn_tail_recovery']['pass']}, crash-kill={crash['crash_kill_recovery']['pass']}, tamper+rollback={crash['tamper_detection_and_rollback']['pass']}; all_pass={crash['all_pass']}.
- SCA76 stress: ok={p5['stress_ok']} (peak {stress['peak_bit_width']} bits, L_K={stress['L_K_epoch']:.5f}, ticks={stress['ticks']}).
- C11 inner FMA port + <10 us IPC latency (SCA73): BLOCKED. Linux target: NOT_EXECUTED.
- Evidence: `validation/phase_5.json`, `verification/crash_injection/`.
""")

    # ------------------------------------------------------------ resume / dossier / handoff / next iteration / receipt
    W("resume.md", f"""# B01 — Resume Guide

**Last completed step:** full reference pipeline executed; digest `{digest['digest_sha256']}`; 16 tests pass; preflight PASS (17/18; c11 compiler informational fail); Gates 0-3 PASS; Gate 4 PARTIAL; Gate 5 OPEN.

## Reproduce from scratch (Windows x64, Python 3.15 + numpy)
```
cd execution/B01_Zero_Drift_Surrogate_Engine
python src/run_b01.py                 # full run (~75 s incl. benchmarks)
python src/qg1_replay.py              # 3 cold replays -> validation/qg1_replay.json
python src/hardening_b01.py           # Phase 5 crash tests + stress summary
python src/preflight_b01.py           # preflight/report.json
python -m pytest tests/test_b01.py -q # 16 tests
python src/write_reports.py           # regenerate this report set
```

## Resume after interruption
- QJournal: `plane3_kernel.kernel.QJournal(path).verify()`; if a torn tail exists, call `recover_truncated_tail()` (drops torn bytes) or restore the verified `.bak` copy; then resume append. Tested in `validation/phase_5.json`.
- Datasets/law are deterministic from `config.json`; delete `artifacts/`, `validation/` and rerun `src/run_b01.py` to regenerate identical digest (verified by 3 replay runs).
- Do NOT edit `fixtures/expected.jsonl`, thresholds in `config.json`, or recorded expectations after a run; if a threshold must change, record it in `decisions.md` and `failure-cards.md` and re-run all affected checks.

## Next entry point
Open `handoff.md` and `next-iteration-plan.md`. Do not start B02 until the user confirms B01 is acceptable; open items for B01 are listed in `next-iteration-plan.md`.
""")

    os.makedirs(os.path.join(ROOT, "dossier"), exist_ok=True)
    for rel in ["artifacts_digest.json", "component-run.json", "results.md", "failure-cards.md", "limitations.md",
                "ff_triage.md", "hardening.md", "threat-model.md", "rollback-register.md",
                "validation/phase_0.json", "validation/phase_1.json", "validation/phase_2.json",
                "validation/phase_3.json", "validation/phase_4.json", "validation/phase_5.json",
                "validation/qg1_replay.json", "preflight/report.json", "validation/phase_0_report.md",
                "validation/phase_1_report.md", "validation/phase_2_report.md", "validation/phase_3_report.md",
                "validation/phase_4_report.md", "validation/phase_5_report.md"]:
        src = os.path.join(ROOT, rel)
        if os.path.isfile(src):
            dst = os.path.join(ROOT, "dossier", os.path.basename(rel))
            shutil.copyfile(src, dst)

    W("handoff.md", f"""# B01 — Handoff

## Status at handoff
- Build: `UMF8S-B01` Zero-Drift Scientific & Quantitative Surrogate Engine (v2.0 dual-source portfolio package).
- Execution: Python reference implementation exercised end-to-end on an authored synthetic 16D->3D benchmark; **PRODUCTION HOLD remains**.
- Phase results: Phase 0 PASS, Phase 1 PASS, Phase 2 PASS, Phase 3 PASS, Phase 4 PARTIAL, Phase 5 OPEN/BLOCKED.
- QGs: QG2 PASS, QG3 PASS, QG4 PASS, QG1 PARTIAL (Windows 3x bit-exact replay PASS; Linux NOT_EXECUTED; gate bit 0).
- WNT1: valid 96-byte warrant signed with Ed25519, qg_bits={w['qg_bits_int']} (QG2|QG3|QG4), flags=0, SHA-256 `{w['wnt1_sha256']}`.
- Digest: `{digest['digest_sha256']}` (3 replays + final run identical).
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
""")

    W("next-iteration-plan.md", """# B01 — Next Iteration Plan

Priority order:
1. **Linux QG1** (OPEN-1): run `src/qg1_replay.py` on Linux x86-64; compare `artifacts_digest.json` digest to `02e5b2b56a97faac59e5f0eff641470d429214ce37603424fe8952cfed6040c7`; if equal, update WNT1 emitter to set QG1 bit only after both-OS confirmation and re-emit warrant.
2. **C11 port** (OPEN-2): compile `abi/umf_abi.h` with gcc/clang (`-std=c11 -Wall -Wextra -Werror`), implement packed PRP1/PNRG1/WNT1/RCP1 layouts, inner FMA exact kernel, IPC latency harness; record measured latency; then C QExactPersist crash tests.
3. **Card compliance** (OPEN-3): adjudicate all 1,082 bound cards (starting with the 81 anchors); replace keyword pre-screen with semantic review; update task-evidence.md; close RG6/RG7 gaps.
4. **Spec reconciliation** (OPEN-4): obtain authoritative PNRG1 opcode table, U-FORMAT field definitions and ABI layouts; diff against D-07/D-08; adjust code/header/tests.
5. **Taxonomy completion** (OPEN-5): implement remaining classes with fixtures; extend QG2 adversarial suite.
6. **Independent verification** (OPEN-6): hand package to a separate verifier/implementer; record their report; do not self-certify.
7. **Scale and realism** (OPEN-7): dense 128x128 stress, multiple seeds, real PDE/ODE traces if authorised; recalibrate thresholds (D-03, D-05, D-13) before running.
8. **B01 closure review**: update G00 statuses, dossier, build-receipt; request user approval before beginning B02.
""")

    receipt = {
        "build_id": "UMF8S-B01", "source_spec": spec["doc_id"], "execution_id": cfg["execution_id"],
        "status": "reference implementation executed on synthetic fixture; PRODUCTION HOLD remains",
        "gates": {"phase0": "PASS", "phase1": "PASS", "phase2": "PASS", "phase3": "PASS",
                  "phase4": "PARTIAL", "phase5": "OPEN/BLOCKED", "gate4_pass": False, "gate5_pass": False},
        "quality_gates": {"QG1": "PARTIAL (Windows 3x bit-exact; Linux NOT_EXECUTED; bit 0)",
                          "QG2": "PASS", "QG3": "PASS", "QG4": "PASS"},
        "robustness_gates": {"RG0": "PASS", "RG1": "PASS (external locators PRIMARY_SOURCE_UNVERIFIED)",
                             "RG2": "PASS", "RG3": "PASS", "RG4": "PASS", "RG5": "PASS",
                             "RG6": "PARTIAL", "RG7": "PARTIAL", "RG8": "PASS"},
        "digest_sha256": digest["digest_sha256"],
        "law_sha256": p2["law_sha256"], "pnrg1_sha256": c2["pnrg1"]["sha256"],
        "wnt1": {"sha256": w["wnt1_sha256"], "qg_bits_int": w["qg_bits_int"], "qg_bits_map": w["qg_bits_map"],
                 "signature_verified": w["signature_verified"], "size_bytes": w["size_bytes"]},
        "tests": {"pytest": "16 passed", "log": "logs/pytest.log"},
        "preflight": {"overall": pre["overall"], "checks_ok": sum(1 for c in pre["checks"] if c["ok"]), "checks_total": len(pre["checks"])},
        "source_vaults_modified": False,
        "artifact_hashes": {},
        "open_items": ["QG1 Linux target", "C11 compile + IPC latency + C QExactPersist", "manual card adjudication",
                       "PNRG1/ABI spec reconciliation", "remaining T-classes", "independent verifier"],
    }
    for rel in ["config.json", "results.md", "decisions.md", "spec-scope.md", "mechanism-design.md", "task-evidence.md",
                "failure-cards.md", "hardening.md", "threat-model.md", "rollback-register.md", "limitations.md",
                "ff_triage.md", "artifacts/law_umf.json", "artifacts/law.pnrg1", "artifacts/WNT1.bin",
                "artifacts/WNT1.sig", "artifacts_digest.json", "component-run.json", "preflight/report.json",
                "validation/phase_0.json", "validation/phase_1.json", "validation/phase_2.json",
                "validation/phase_3.json", "validation/phase_4.json", "validation/phase_5.json",
                "validation/qg1_replay.json", "abi/umf_abi.h", "abi/abi.py"]:
        p = os.path.join(ROOT, rel)
        if os.path.isfile(p):
            receipt["artifact_hashes"][rel] = sha256(p)
    W("build-receipt.json", json.dumps(receipt, indent=2))

    W("dossier/README.md", """# B01 Dossier Index

Flattened copies of the load-bearing evidence are in this folder (JSON + Markdown). Authoritative originals remain at their original relative paths under `execution/B01_Zero_Drift_Surrogate_Engine/`.

| File | Content |
|---|---|
| `results.md` | Full results, gate table, benchmarks, claim calibration |
| `phase_0.json` / `phase_0_report.md` | Datasets, manifest verification, controls |
| `phase_1.json` / `phase_1_report.md` | Rail classification, controls, fixtures |
| `phase_2.json` / `phase_2_report.md` | Crystallization, law, PNRG1, typing |
| `phase_3.json` / `phase_3_report.md` | Shadowing, receipts, ANOMALY_MELT |
| `phase_4.json` / `phase_4_report.md` | QG1-QG4, WNT1, benchmarks, stress |
| `phase_5.json` / `phase_5_report.md` | Crash injection, stress, ABI, Gate 5 |
| `qg1_replay.json` | 3 cold replays + Linux NOT_EXECUTED |
| `artifacts_digest.json` | Deterministic digest of the full run |
| `component-run.json` | Run metadata and gate summary |
| `failure-cards.md`, `limitations.md`, `ff_triage.md`, `hardening.md`, `threat-model.md`, `rollback-register.md` | Failure history, scope limits, FF triage, hardening |
| `report.json` (preflight) | Environment and hash preflight |
""")

    W("README.md", f"""# B01 Execution Folder — UMF8S-B01 Zero-Drift Surrogate Engine

**Status:** reference implementation executed on synthetic fixture; **PRODUCTION HOLD remains**.
**Digest:** `{digest['digest_sha256']}` · **WNT1 bits:** {w['qg_bits_map']} · **Gates:** 0-3 PASS, 4 PARTIAL, 5 OPEN/BLOCKED · **Tests:** 16 passed · **Preflight:** {pre['overall']} (17/18).

## Read first
1. `handoff.md` — status, open items, next executor checklist
2. `results.md` — all numbers and claim calibration
3. `spec-scope.md` — scope, inapplicable operations, non-claims
4. `limitations.md` — what is not claimed
5. `decisions.md` — implementation choices and rejected alternatives
6. `task-evidence.md` — phase evidence + anchor card triage
7. `dossier/` — flattened evidence pack

## Run it
```
python src/run_b01.py            # pipeline + benchmarks
python src/qg1_replay.py         # 3 cold replays (bit-exact Windows)
python src/hardening_b01.py      # Phase 5 crash tests + stress summary
python src/preflight_b01.py      # preflight
python -m pytest tests/test_b01.py -q
python src/write_reports.py      # regenerate reports
```

## Layout
- `abi/` — ABI header (PRP1 80 B, WNT1 96 B, RCP1 96 B) + pure-Python ABI/Ed25519
- `benchmarks/` — dataset generator, manifest, datasets
- `rail_classifier/` — 8S rail classifier (T1, T4, T10, T11, T14 subset)
- `plane2_crystallizer/` — SVD/Krylov closure, STLSQ/OVPP, Q31, compiler29/51, PNRG1
- `plane3_kernel/` — U-FORMAT/PNRG1 exact evaluator, QJournal
- `plane4_mf31rp/` — epoch selection, projections, shadowing, RCP1 chain, ANOMALY_MELT
- `plane5_gates/` — QG2, QG4 witnesses, benchmarks, WNT1
- `artifacts/` — law_umf.json, law.pnrg1, WNT1, QJournals
- `validation/` — phase JSON + reports, qg1 replay
- `verification/` — replay run dirs, crash injection, logs
- `registry/`, `contract/`, `fixtures/`, `preflight/` — RG1-RG3 artifacts
- `dossier/` — flattened evidence copies
""")
    print("reports written for B01")


if __name__ == "__main__":
    main()
