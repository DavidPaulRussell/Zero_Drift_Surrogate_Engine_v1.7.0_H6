"""Phase 3 — Plane 4 MF31-RP rolling epoch projection, boundary projections,
Proposition 5.1 shadowing ceiling, Ed25519-signed RCP1 checkpoint chain and the
live ANOMALY_MELT monitor.
"""
import hashlib
import json
import os
from fractions import Fraction

import numpy as np

from abi import abi
from plane3_kernel import kernel as K


# ---------------------------------------------------------------- projections
def quantize_fraction(v, b):
    """Nearest dyadic with denominator 2^b (ties-to-even), returns (Fraction, abs_err)."""
    v = Fraction(v)
    scaled = v * (1 << b)
    n = round(scaled)  # Python int round is banker's (deterministic)
    q = Fraction(n, 1 << b)
    return q, abs(q - v)


def project_state(vec, projection="Pi_2b0", b0=20):
    """Pi_2b0: component-wise dyadic rounding; Pi_CF: continued-fraction convergent
    (limit_denominator(2^b0)); Pi_I: enforce sum=1 on last component before dyadic rounding."""
    if projection == "Pi_I":
        vals = list(vec)
        s = sum(vals[:-1], Fraction(0))
        vals[-1] = Fraction(1) - s
        out = [quantize_fraction(v, b0)[0] for v in vals]
        # enforce exact sum 1 on the rounded vector by absorbing residual in the last state
        resid = Fraction(1) - sum(out, Fraction(0))
        out[-1] = out[-1] + resid
        return out, float(abs(resid))
    if projection == "Pi_CF":
        out = []
        worst = Fraction(0)
        for v in vec:
            fr = Fraction(v)
            best = None
            for cand in [fr.limit_denominator(1 << b0), fr.limit_denominator((1 << b0) - 1)]:
                err = abs(cand - fr)
                if best is None or err < best[1]:
                    best = (cand, err)
            q = best[0]
            out.append(q)
            worst = max(worst, best[1])
        return out, float(worst)
    # default Pi_2b0
    out = []
    worst = Fraction(0)
    for v in vec:
        q, err = quantize_fraction(v, b0)
        out.append(q)
        worst = max(worst, err)
    return out, float(worst)


def state_bytes(state):
    return (";".join(f"{v.numerator}/{v.denominator}" for v in state)).encode("ascii")


def inputs_dyadic(u_seq, b):
    return [Fraction(round(float(u) * (1 << b)), 1 << b) for u in u_seq]


def choose_epoch_K(prog, x0, u_seq, cfg, projection="Pi_2b0"):
    """Measure peak rational bit-width over the validation window for candidate K."""
    b0 = cfg["mf31rp"]["b0"]
    ceiling = cfg["mf31rp"]["K_safe_bit_ceiling"]
    hard = cfg["mf31rp"]["hard_bit_cap"]
    dec = K.decode_pnrg1(prog)
    table = []
    chosen = None
    for Kc in cfg["mf31rp"]["K_candidates"]:
        cur = list(x0)
        us = inputs_dyadic(u_seq, cfg["mf31rp"]["b_input"])
        peak = max(K.bit_width(v) for v in cur)
        complete = False
        for off in range(0, len(us) - Kc + 1, Kc):
            cur, pk = K.run_epoch(prog, cur, us[off:off + Kc], dec)
            cur, _ = project_state(cur, projection, b0)
            peak = max(peak, pk)
            complete = True
        table.append({"K": Kc, "peak_bit_width": int(peak), "ceiling": ceiling,
                      "below_ceiling": bool(peak < ceiling), "below_hard_cap": bool(peak < hard),
                      "ticks_exercised": (len(us) // Kc) * Kc})
        if peak < ceiling:
            chosen = Kc
    if chosen is None:
        chosen = min(cfg["mf31rp"]["K_candidates"])
    return {"candidates": table, "chosen_K": chosen, "selection_rule": f"largest K in candidates with peak_bit_width < {ceiling}",
            "K_safe": chosen}


def epoch_jacobian_float(law, u_val):
    d = law["n_states"]
    A0 = np.zeros((d, d)); A1 = np.zeros((d, d))
    for t in law["terms"]:
        fac = t["factors"]
        c = t["quantized_value"]
        if fac and fac[0].startswith("x"):
            j = int(fac[0][1:])
            if len(fac) == 1:
                A0[t["out"], j] += c
            elif "u" in fac:
                A1[t["out"], j] += c
    return A0 + A1 * float(u_val)


def estimate_lipschitz(law, u_seq, K_epoch, window_start=0):
    """Max spectral norm of epoch Jacobian product J_{t+K-1}...J_t over the window."""
    us = list(u_seq)
    d = law["n_states"]
    worst = 0.0
    for off in range(window_start, len(us) - K_epoch + 1, K_epoch):
        P = np.eye(d)
        for t in range(off, off + K_epoch):
            P = epoch_jacobian_float(law, us[t]) @ P
        s = float(np.linalg.svd(P, compute_uv=False)[0])
        worst = max(worst, s)
    return worst


def make_signing_key(cfg):
    seed = hashlib.sha256(f"B01-UMF8S-checkpoint-key-v1-{cfg['seed']}".encode()).digest()
    return seed, abi.ed25519_public_key(seed)


def projected_rollout(prog, x0, u_seq, K_epoch, cfg, projection="Pi_2b0", journal_path=None,
                      epoch_offset=0, obs_latent=None, anomaly_delta_max=None, start_global_tick=0):
    """Rolls the compiled law with projection at every epoch boundary.
    Returns epoch states, receipts, chain head, peak bit-width and optional anomaly trace."""
    b0 = cfg["mf31rp"]["b0"]
    dec = K.decode_pnrg1(prog)
    us = inputs_dyadic(u_seq, cfg["mf31rp"]["b_input"])
    cur = list(x0)
    prev_chain = b"\x00" * 32
    key_seed, pub = make_signing_key(cfg)
    epochs = []
    receipts = []
    peak = max(K.bit_width(v) for v in cur)
    if journal_path and os.path.exists(journal_path):
        os.remove(journal_path)
    journal = K.QJournal(journal_path) if journal_path else None
    anomaly = []
    melt = None
    n_epochs = len(us) // K_epoch
    for e in range(n_epochs):
        seg = us[e * K_epoch:(e + 1) * K_epoch]
        cur, pk = K.run_epoch(prog, cur, seg, dec)
        peak = max(peak, pk)
        cur, proj_err = project_state(cur, projection, b0)
        sbytes = state_bytes(cur)
        sdig = hashlib.sha256(sbytes).digest()
        ep_idx = epoch_offset + e + 1
        chain = abi.checkpoint_digest(sbytes, prev_chain, ep_idx)
        msg = abi.CHECKPOINT_DOMAIN + sbytes + prev_chain
        sig = abi.ed25519_sign(key_seed, msg)
        ok_sig = abi.ed25519_verify(pub, msg, sig)
        rcp = abi.pack_rcp1(projection=projection, epoch=ep_idx, epoch_K=K_epoch, state_dim=len(cur),
                            state_sha256=sdig, chain_sha256=chain, sig_tag=sig[:18])
        rec = {"epoch": ep_idx, "global_tick": start_global_tick + (e + 1) * K_epoch,
               "projection": projection, "K": K_epoch,
               "state": [str(v) for v in cur], "state_sha256": sdig.hex(),
               "chain_sha256": chain.hex(), "prev_chain": prev_chain.hex(),
               "rcp1_hex": rcp.hex(), "rcp1_bytes": len(rcp),
               "ed25519_sig": sig.hex(), "ed25519_pub": pub.hex(), "sig_verified": bool(ok_sig)}
        if journal:
            journal.append(rec)
        epochs.append({"epoch": ep_idx, "global_tick": start_global_tick + (e + 1) * K_epoch,
                       "state": [str(v) for v in cur], "state_float": [float(v) for v in cur],
                       "state_sha256": sdig.hex(), "chain_sha256": chain.hex()})
        receipts.append({"epoch": ep_idx, "rcp1_hex": rcp.hex(), "chain_sha256": chain.hex(),
                         "sig_verified": bool(ok_sig), "projection_error_bound": proj_err})
        prev_chain = chain
        if obs_latent is not None and anomaly_delta_max is not None:
            tick_local = (e + 1) * K_epoch
            if tick_local < len(obs_latent):
                pred = np.array([float(v) for v in cur])
                obs = np.asarray(obs_latent[tick_local], dtype=float)
                dist = float(np.max(np.abs(pred - obs)))
                g_tick = start_global_tick + tick_local
                anomaly.append({"epoch": ep_idx, "global_tick": g_tick, "distance_inf": dist,
                                "threshold": anomaly_delta_max, "exceeded": bool(dist > anomaly_delta_max)})
                if dist > anomaly_delta_max and melt is None:
                    melt = {"epoch": ep_idx, "global_tick": g_tick, "distance_inf": dist,
                            "threshold": anomaly_delta_max, "status": "ANOMALY_MELT",
                            "action": "halt Tier A state mutation; freeze law; trigger Plane 2 re-chart"}
                    break
    return {"epochs": epochs, "receipts": receipts, "chain_head": prev_chain.hex(), "peak_bit_width": int(peak),
            "n_epochs_completed": len(epochs), "signature_verified_all": all(r["sig_verified"] for r in receipts),
            "projection": projection, "K": K_epoch, "anomaly_trace": anomaly, "anomaly_melt": melt,
            "journal": journal.verify() if journal else None}


def exact_rollout_at_epochs(prog, x0, u_seq_quantized, K_epoch, n_epochs):
    """Exact (unprojected) rollout using quantized inputs; returns states at epoch
    boundaries and peak bit-width."""
    dec = K.decode_pnrg1(prog)
    cur = list(x0)
    us = [u if isinstance(u, Fraction) else Fraction(u) for u in u_seq_quantized]
    out = []
    peak = max(K.bit_width(v) for v in cur)
    for e in range(n_epochs):
        seg = us[e * K_epoch:(e + 1) * K_epoch]
        cur, pk = K.run_epoch(prog, cur, seg, dec)
        peak = max(peak, pk)
        out.append(list(cur))
    return out, int(peak)


def shadowing_audit(prog, x0, u_seq, K_epoch, cfg, exact_states=None):
    """Compares exact epoch-boundary states against projected rollout states and
    checks the empirical divergence against delta/(1-L_K)."""
    b0 = cfg["mf31rp"]["b0"]
    n_epochs = len(u_seq) // K_epoch
    proj = projected_rollout(prog, x0, u_seq[:n_epochs * K_epoch], K_epoch, cfg)
    if exact_states is None:
        us_q = inputs_dyadic(u_seq[:n_epochs * K_epoch], cfg["mf31rp"]["b_input"])
        exact_states, exact_peak = exact_rollout_at_epochs(prog, x0, us_q, K_epoch, n_epochs)
    else:
        exact_peak = None
    divs = []
    worst = 0.0
    for e, (pe, ee) in enumerate(zip(proj["epochs"], exact_states)):
        pv = [float(Fraction(v)) for v in pe["state"]]
        ev = [float(Fraction(v)) for v in ee]
        d = float(max(abs(a - b) for a, b in zip(pv, ev)))
        divs.append({"epoch": e + 1, "divergence_inf": d})
        worst = max(worst, d)
    delta = 2.0 ** (-(b0 + 1))
    L_K = estimate_lipschitz_from_prog(prog, cfg, K_epoch, u_seq)
    ceiling = delta / max(1.0 - L_K, 1e-15)
    return {"delta_inf_bound": delta, "L_K": L_K, "L_K_below_1": bool(L_K < 1.0),
            "prop_5_1_ceiling": ceiling, "measured_max_divergence": worst,
            "strictly_below_ceiling": bool(worst < ceiling and L_K < 1.0),
            "peak_bit_width_exact": exact_peak,
            "peak_bit_width_exact_note": "unprojected counterfactual over the whole window (shows why projection is required; not the operating peak)",
            "peak_bit_width_projected": proj["peak_bit_width"],
            "per_epoch": divs, "n_epochs": n_epochs, "K": K_epoch}


def _law_from_prog(prog):
    dec = K.decode_pnrg1(prog)
    terms = []
    for ins in dec["instrs"]:
        fac = []
        if ins["state"] != 255:
            fac.append(f"x{ins['state']}")
        if ins["flags"] & 1:
            fac.append("u")
        terms.append({"out": ins["out"], "factors": fac, "quantized_value": float(ins["coeff"])})
    return {"n_states": dec["n_states"], "terms": terms}


def estimate_lipschitz_from_prog(prog, cfg, K_epoch, u_seq):
    law = _law_from_prog(prog)
    return estimate_lipschitz(law, u_seq, K_epoch)


def latent_project(z_rows, law):
    """Float projection of normalized observations onto crystallizer latent coordinates."""
    mean_z = np.array(law["latent"]["mean_z"], dtype=float)
    V_r = np.array(law["latent"]["V_r"], dtype=float)
    return (np.asarray(z_rows, dtype=float) - mean_z) @ V_r
