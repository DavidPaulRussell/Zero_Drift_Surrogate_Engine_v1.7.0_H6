#!/usr/bin/env python3
"""UMF8S-B01 execution orchestrator — reference implementation (Python 3.15, numpy).

Executes Phases 0-4 (Plane 1-5) on the synthetic 16D->3D benchmark and writes
phase evidence JSON files, law artifacts, WNT1 warrant and deterministic digest.
Phase 5 hardening checks live in src/hardening_b01.py.

Usage:
  python src/run_b01.py [--out DIR] [--skip-bench] [--skip-stress]
"""
import argparse
import hashlib
import json
import os
import sys
import time
from fractions import Fraction

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from abi import abi
from benchmarks import datasets as DS
from rail_classifier import classifier as CL
from plane2_crystallizer import crystallizer as CR
from plane3_kernel import kernel as K
from plane4_mf31rp import mf31rp as RP
from plane5_gates import gates as G

BENCH_BUNDLE_KEYS = ["manifest_content_hashes", "phase1_classification", "crystallization", "shadowing",
                     "anomaly_monitor", "qg2", "qg4", "ovpp_summary", "stress_128", "wnt1_hex", "abi_selftest"]


def jwrite(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(obj, fh, indent=2, sort_keys=True)


def canonical_hash(obj):
    blob = json.dumps(obj, sort_keys=True, separators=(",", ":"), default=str).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()


def stress_128_1e5(cfg):
    """SCA 76 stress fixture: n=128 diagonal contraction, 10^5 ticks, K=50.
    Coefficients a_i = 1023/1024 (spectral radius 0.9990234 => L_K = a^50 ~ 0.9523,
    near the L_K -> 0.95 target). Exact rational FMA is diagonal so an epoch equals
    a^K * x, evaluated with exact Fraction arithmetic and projected with Pi_2b0 each epoch."""
    n = cfg["stress"]["n_states"]
    ticks = cfg["stress"]["ticks"]
    K_ep = cfg["stress"]["K"]
    b0 = cfg["mf31rp"]["b0"]
    a = Fraction(1023, 1024)
    L_K = float(a) ** K_ep
    a_pow = a ** K_ep
    # initial states: dyadic grid values in [-1, 1]
    x = [Fraction(((i * 37) % 2001) - 1000, 1024) for i in range(n)]
    n_epochs = ticks // K_ep
    peak = 0
    t0 = time.perf_counter()
    for e in range(n_epochs):
        x_next = []
        for v in x:
            v2 = a_pow * v
            bw = max(v2.numerator.bit_length(), v2.denominator.bit_length())
            if bw > peak:
                peak = bw
            q, _ = RP.quantize_fraction(v2, b0)
            x_next.append(q)
        x = x_next
    dt = time.perf_counter() - t0
    final_absmax = max(abs(float(v)) for v in x)
    return {"n_states": n, "ticks": n_epochs * K_ep, "K": K_ep, "epochs": n_epochs,
            "coefficient": "1023/1024", "spectral_radius": float(a),
            "L_K_epoch": L_K, "L_K_target": cfg["stress"]["target_L_K"],
            "L_K_near_target": bool(abs(L_K - cfg["stress"]["target_L_K"]) <= 0.01),
            "peak_bit_width": int(peak), "hard_bit_cap": cfg["mf31rp"]["hard_bit_cap"],
            "peak_below_4096": bool(peak < 4096),
            "projection": "Pi_2b0", "b0": b0,
            "wall_seconds": dt, "ticks_per_second": (n_epochs * K_ep) / max(dt, 1e-12),
            "final_absmax": final_absmax,
            "scope_note": "diagonal exact rational contraction fixture for bit-growth ceiling only; does not replace 3-state law shadowing audit"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=ROOT)
    ap.add_argument("--skip-bench", action="store_true")
    ap.add_argument("--skip-stress", action="store_true")
    args = ap.parse_args()
    out = os.path.abspath(args.out)
    os.makedirs(out, exist_ok=True)
    cfg = json.load(open(os.path.join(ROOT, "config.json"), encoding="utf-8"))
    t_start = time.perf_counter()

    # ------------------------------------------------------------ ABI selftest
    rfc = abi.selftest_rfc8032()
    abi_selftest = {"ed25519_rfc8032_test1_ok": rfc["ok"], "PRP1_size": abi.PRP1_SIZE,
                    "WNT1_size": abi.WNT1_SIZE, "RCP1_size": abi.RCP1_SIZE}

    # ------------------------------------------------------------ Phase 0
    data = DS.build_datasets(ROOT, cfg)
    manifest = data["manifest"]
    vman = DS.verify_manifest(ROOT, manifest)
    phase0 = {"datasets": {k: {"shape": v["shape"], "content_sha256": v["content_sha256"]} for k, v in manifest["datasets"].items()},
              "manifest_verify": vman, "split_slices": manifest["split_slices"],
              "normalization": manifest["normalization"],
              "controls_expected": manifest["controls_expected"],
              "gate0_pass": bool(vman["ok"] and len(manifest["controls_expected"]) == 4)}
    jwrite(os.path.join(out, "validation", "phase_0.json"), phase0)

    # ------------------------------------------------------------ Phase 1
    cry = data["splits"]["crystallization"]
    pos_dec = CL.classify(cry["z_curr"], cry["z_next"], cry["u"], cfg, name="positive_benchmark")
    ctrl_results = {}
    for name in manifest["controls_expected"]:
        arr = data["controls"][name.replace("control_", "", 1)]
        d = CL.classify(arr[:-1], arr[1:], None, cfg, name=name)
        ctrl_results[name] = d.to_dict()
    fixtures = CL.build_class_fixtures(cfg)
    fixture_results = {}
    for fname, fx in fixtures.items():
        d = CL.classify(fx["z_curr"], fx["z_next"], fx["u"], cfg,
                        optimisation_certificate=fx.get("optimisation_certificate"), name=fname)
        row = d.to_dict()
        row["expected"] = fx["expect"]
        if fx["expect"] == "T11":
            row["expectation_met"] = bool(d.label == "T11" and d.admitted)
        elif fx["expect"] == "T1_T11_claim_rejected":
            row["expectation_met"] = bool(d.label != "T11" and d.diagnostics.get("kkt_claim_rejected") is True)
        else:
            row["expectation_met"] = bool(d.label == fx["expect"])
        fixture_results[fname] = row
    all_controls_rejected = all(r["label"] == "T14" and not r["admitted"] and r["typed_error"] == "E_closure"
                                for r in ctrl_results.values())
    fixtures_ok = all(r["expectation_met"] for r in fixture_results.values())
    phase1 = {"positive_benchmark": pos_dec.to_dict(), "negative_controls": ctrl_results,
              "class_fixtures": fixture_results,
              "gate1_pass": bool(all_controls_rejected and fixtures_ok
                                 and pos_dec.admitted and pos_dec.residual_witness is not None),
              "negative_controls_all_E_closure": bool(all_controls_rejected),
              "fixtures_all_as_expected": bool(fixtures_ok)}
    jwrite(os.path.join(out, "validation", "phase_1.json"), phase1)

    # ------------------------------------------------------------ Phase 2
    cry_res = CR.crystallize(cry, manifest["normalization"], cfg)
    law = cry_res["law"]
    prog = cry_res["prog"]
    os.makedirs(os.path.join(out, "artifacts"), exist_ok=True)
    jwrite(os.path.join(out, "artifacts", "law_umf.json"), law)
    with open(os.path.join(out, "artifacts", "law.pnrg1"), "wb") as fh:
        fh.write(prog)
    crym = cry_res["crystallization"]
    phase2 = {"law_sha256": cry_res["law_sha256"], "crystallization": crym,
              "gate2_pass": bool(crym["pnrg1"]["bytes"] <= 4096 and crym["pnrg1"]["typing"]["ok"]
                                 and crym["pnrg1"]["typing"]["dynamic_fallbacks"] == 0
                                 and crym["pnrg1"]["u_format_valid"] and crym["spectral_ok"]),
              "readout_r2": crym["readout_r2"]}
    jwrite(os.path.join(out, "validation", "phase_2.json"), phase2)

    # ------------------------------------------------------------ Phase 3
    b0 = cfg["mf31rp"]["b0"]
    val = data["splits"]["validation_shadowing"]
    stress = data["splits"]["regime_shift_stress"]
    z_norm = data["z_norm"]
    n_cry = cfg["dataset"]["split"]["crystallization"]
    X_val0 = RP.latent_project(z_norm[n_cry:n_cry + 1], law)[0]
    x0 = [RP.quantize_fraction(float(v), b0)[0] for v in X_val0]
    u_val = list(val["u_obs"][:len(val["u_obs"]) - 1])
    u_stress = list(stress["u_obs"][:len(stress["u_obs"]) - 1])
    Ksel = RP.choose_epoch_K(prog, x0, u_val, cfg)
    K_ep = Ksel["chosen_K"]

    # exact-vs-projected shadowing audit on validation window (250 ticks)
    sh = RP.shadowing_audit(prog, x0, u_val, K_ep, cfg)
    sh["K_meanings"] = {"K": K_ep, "n_ticks": len(u_val) // K_ep * K_ep}

    # 1000-tick projected rollout (validation input sequence repeated 4x) for bit-width and chain health
    u_1k = (u_val * 4)[:1000]
    roll1k = RP.projected_rollout(prog, x0, u_1k, K_ep, cfg,
                                  journal_path=os.path.join(out, "artifacts", "qjournal_1k.jsonl"))
    roll1k_summary = {k: v for k, v in roll1k.items() if k not in ("epochs", "receipts")}
    roll1k_summary["n_receipts"] = len(roll1k["receipts"])
    roll1k_summary["receipt_rcp1_bytes_unique"] = sorted({len(bytes.fromhex(r["rcp1_hex"])) for r in roll1k["receipts"]})
    roll1k_summary["all_sig_verified"] = roll1k["signature_verified_all"]

    # live ANOMALY_MELT monitor across validation + stress window, epoch grid from tick 600
    z_obs_all = np.vstack([val["z_obs"], stress["z_obs"][1:]])  # ticks 600..1000
    obs_latent_all = RP.latent_project(z_obs_all, law)
    u_all = u_val + u_stress
    mon = RP.projected_rollout(prog, x0, u_all, K_ep, cfg, projection="Pi_2b0",
                               journal_path=os.path.join(out, "artifacts", "qjournal_monitor.jsonl"),
                               obs_latent=obs_latent_all, anomaly_delta_max=cfg["mf31rp"]["anomaly_delta_max"],
                               start_global_tick=n_cry)
    shift_tick = cfg["dataset"]["regime_shift_global_tick"]
    melt = mon["anomaly_melt"]
    pre_shift_trace = [a for a in mon["anomaly_trace"] if a["global_tick"] <= shift_tick]
    post_shift_trace = [a for a in mon["anomaly_trace"] if a["global_tick"] > shift_tick]
    melt_ok = bool(melt is not None and melt["global_tick"] > shift_tick
                   and (melt["global_tick"] - shift_tick) <= 2 * K_ep
                   and all(not a["exceeded"] for a in pre_shift_trace))
    anomaly_summary = {"melt": melt, "trace": mon["anomaly_trace"], "shift_tick": shift_tick,
                       "delta_max": cfg["mf31rp"]["anomaly_delta_max"],
                       "pre_shift_false_alarms": sum(1 for a in pre_shift_trace if a["exceeded"]),
                       "ticks_from_shift_to_melt": None if melt is None else melt["global_tick"] - shift_tick,
                       "within_2_epochs": bool(melt is not None and (melt["global_tick"] - shift_tick) <= 2 * K_ep),
                       "monitor_ok": melt_ok,
                       "journal": mon["journal"]}
    phase3 = {"epoch_selection": Ksel, "shadowing_audit": sh,
              "rollout_1000_ticks": roll1k_summary, "anomaly_monitor": anomaly_summary,
              "gate3_pass": bool(Ksel["candidates"] and all(c["below_hard_cap"] for c in Ksel["candidates"])
                                 and sh["strictly_below_ceiling"]
                                 and sh["peak_bit_width_projected"] < cfg["mf31rp"]["K_safe_bit_ceiling"]
                                 and melt_ok and roll1k["peak_bit_width"] < cfg["mf31rp"]["K_safe_bit_ceiling"])}
    jwrite(os.path.join(out, "validation", "phase_3.json"), phase3)

    # ------------------------------------------------------------ Phase 4
    qg2 = G.qg2_negative_controls(CL.classify, data["controls"], cfg)
    qg2["t14_fixture_rejected"] = bool(fixture_results["fixture_T14_quadratic"]["label"] == "T14"
                                       and not fixture_results["fixture_T14_quadratic"]["admitted"])
    qg2["pass"] = bool(qg2["all_rejected_with_E_closure"] and qg2["t14_fixture_rejected"])
    qg4 = {"penrose": G.exact_penrose_witness(), "woodbury": G.exact_woodbury_witness()}
    qg4["pass"] = bool(qg4["penrose"]["all_pass"] and qg4["woodbury"]["all_pass"])
    ovpp_summary = {"strict_descent": crym["ovpp"]["strict_descent"],
                    "accepted_steps": crym["ovpp"]["accepted_steps"],
                    "defect_trace": crym["ovpp"]["defect_trace"]}
    qg3_pass = bool(sh["strictly_below_ceiling"] and sh["peak_bit_width_projected"] < cfg["mf31rp"]["K_safe_bit_ceiling"]
                    and melt_ok)

    stress_res = None if args.skip_stress else stress_128_1e5(cfg)
    bench = None
    if not args.skip_bench:
        bench = G.run_benchmarks(prog, law, x0, u_1k, K_ep, cfg, n_workers=14)

    # WNT1: qg_bits = QG2|QG3|QG4; QG1 bit stays 0 until BOTH 3x replay and Linux target verified
    qg1_state = {"status": "PENDING_REPLAY_RUN", "windows_replay": None, "linux_target": "NOT_EXECUTED",
                 "note": "QG1 bit intentionally 0: gate requires 3x replay AND Windows/Linux targets; Linux unexecuted"}
    q_g1_path = os.path.join(out, "validation", "qg1_replay.json")
    if os.path.isfile(q_g1_path):
        q1 = json.load(open(q_g1_path, encoding="utf-8"))
        qg1_state.update({"status": q1.get("qg1_status", q1.get("status", "unknown")), "windows_replay": q1.get("all_equal"),
                          "runs": q1.get("run_digests")})
    qg_bits = 0
    if qg2["pass"]: qg_bits |= abi.QG_BITS["QG2"]
    if qg3_pass: qg_bits |= abi.QG_BITS["QG3"]
    if qg4["pass"]: qg_bits |= abi.QG_BITS["QG4"]
    witness = {"qg2": qg2, "qg3": {"ceiling": sh["prop_5_1_ceiling"], "measured": sh["measured_max_divergence"]},
               "qg4": qg4, "ovpp": ovpp_summary}
    witness_sha = canonical_hash(witness)
    wnt1 = G.emit_wnt1(qg_bits, 1000, cry_res["law_sha256"], witness_sha, cfg, os.path.join(out, "artifacts"))
    phase4 = {"qg1": qg1_state, "qg2": qg2, "qg3": {"pass": qg3_pass, "ceiling": sh["prop_5_1_ceiling"],
                                                     "measured_max_divergence": sh["measured_max_divergence"],
                                                     "delta_inf_bound": sh["delta_inf_bound"], "L_K": sh["L_K"]},
              "qg4": qg4, "ovpp": ovpp_summary, "wnt1": wnt1,
              "gate4_pass": bool((qg_bits & 0b1111) == 0b1111),
              "gate4_status": "PARTIAL: QG2,QG3,QG4 pass; QG1 Windows replay pending and Linux target unexecuted",
              "benchmarks": bench, "stress_128_1e5": stress_res}
    jwrite(os.path.join(out, "validation", "phase_4.json"), phase4)

    # ------------------------------------------------------------ component-run + deterministic digest
    deterministic = {
        "manifest_content_hashes": {k: v["content_sha256"] for k, v in manifest["datasets"].items()},
        "phase1_classification": {"positive": pos_dec.to_dict(), "controls": ctrl_results,
                                  "fixtures": {k: {kk: vv for kk, vv in v.items() if kk in
                                                   ("label", "admitted", "retraction_allowed", "typed_error", "eta_ind", "d_r", "expectation_met")}
                                               for k, v in fixture_results.items()}},
        "crystallization": {"law_sha256": cry_res["law_sha256"], "d_r": crym["d_r"],
                            "readout_r2": crym["readout_r2"], "krylov_iters": crym["krylov_iters"],
                            "ovpp": {k: v for k, v in crym["ovpp"].items() if k != "iterations"},
                            "pnrg1": crym["pnrg1"], "spectral_radius_A0": crym["spectral_radius_A0"],
                            "quantization_max_abs_error": crym["quantization"]["max_abs_error"]},
        "shadowing": {k: v for k, v in sh.items() if k != "per_epoch"},
        "anomaly_monitor": anomaly_summary,
        "qg2": qg2, "qg4": qg4, "ovpp_summary": ovpp_summary,
        "stress_128": {k: v for k, v in stress_res.items() if k not in ("wall_seconds", "ticks_per_second")} if stress_res else None,
        "wnt1_hex": wnt1["wnt1_hex"],
        "abi_selftest": abi_selftest,
        "epoch_selection": Ksel,
    }
    digest = {"schema": "b01.artifacts.digest.v1", "edition": cfg["execution_id"],
              "digest_sha256": None, "components": deterministic}
    digest["digest_sha256"] = canonical_hash(deterministic)
    jwrite(os.path.join(out, "artifacts_digest.json"), digest)
    comp_run = {"build_id": "UMF8S-B01", "execution_id": cfg["execution_id"], "python": sys.version.split()[0],
                "platform": sys.platform, "config_sha256": hashlib.sha256(open(os.path.join(ROOT, "config.json"), "rb").read()).hexdigest(),
                "digest_sha256": digest["digest_sha256"],
                "law_sha256": cry_res["law_sha256"], "pnrg1_sha256": crym["pnrg1"]["sha256"],
                "wnt1_sha256": wnt1["wnt1_sha256"],
                "gates": {"phase0": phase0["gate0_pass"], "phase1": phase1["gate1_pass"], "phase2": phase2["gate2_pass"],
                          "phase3": phase3["gate3_pass"], "phase4": phase4["gate4_pass"],
                          "qg2": qg2["pass"], "qg3": qg3_pass, "qg4": qg4["pass"], "qg1": "PARTIAL"},
                "elapsed_seconds": time.perf_counter() - t_start}
    jwrite(os.path.join(out, "component-run.json"), comp_run)
    print(json.dumps({"status": "ok", "out": out, "K": K_ep, "digest": digest["digest_sha256"],
                      "gates": comp_run["gates"], "mit": None, "elapsed": round(time.perf_counter() - t_start, 2)},
                     sort_keys=True))


if __name__ == "__main__":
    main()
