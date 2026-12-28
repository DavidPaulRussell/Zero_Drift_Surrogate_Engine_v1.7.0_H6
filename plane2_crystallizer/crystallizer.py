"""Phase 2 — Plane 2 crystallizer: latent SVD projection, readout fit,
Krylov–SVD eps-closure loop, STLSQ/OVPP defect descent, shared dyadic Q31
quantization, compiler29 dead-row pruning, compiler51 static typing and PNRG1
compilation into a <=4096 B program.
"""
import hashlib
import json
from fractions import Fraction

import numpy as np

from plane3_kernel import kernel as K


def _ridge_multi(phi, Y, lam):
    p = phi.shape[1]
    reg = lam * np.eye(p)
    reg[-1, -1] = 0.0
    return np.linalg.solve(phi.T @ phi + reg, phi.T @ Y)


def _design_latent(X, u, d_r):
    cols = [X]
    if u is not None:
        cols.append(X * u[:, None])
        cols.append(u[:, None])
    cols.append(np.ones((X.shape[0], 1)))
    return np.hstack(cols)


def _column_factors(d_r):
    factors = [[f"x{j}"] for j in range(d_r)]
    if d_r:
        factors += [[f"x{j}", "u"] for j in range(d_r)]
    factors += [["u"], []]
    return factors


def quantize_dyadic(c, rel_tol=2e-5, max_b=24):
    """Smallest b <= max_b with |round(c*2^b)/2^b - c| <= rel_tol*max(1,|c|).
    Reduces p/2^b by removing factors of two; enforces Q31 bounds."""
    c = float(c)
    limit = rel_tol * max(1.0, abs(c))
    for b in range(0, max_b + 1):
        p = int(round(c * (1 << b)))
        if abs(p / (1 << b) - c) <= limit:
            if p == 0:
                return None
            while b > 0 and p % 2 == 0:
                p //= 2; b -= 1
            if abs(p) > 2 ** 31 - 1 or (1 << b) > 2 ** 31 - 1:
                raise ValueError("Q31 bound violated")
            return {"p": p, "b": b, "value": p / (1 << b), "abs_error": abs(p / (1 << b) - c),
                    "rel_error": abs(p / (1 << b) - c) / max(1e-30, abs(c))}
    raise ValueError(f"coefficient {c} not representable within tolerance")


def crystallize(split, data_meta, cfg, target_override=None):
    """split: crystallization split dict (z_curr, z_next, u, y_curr, y_next).
    target_override: optional (X, Xn) already projected (used by unit fixtures)."""
    ccfg = cfg["crystallizer"]
    lam = ccfg["ridge_lambda"]
    gamma = ccfg["stlsq_gamma"]
    max_iter = ccfg["stlsq_max_iter"]
    q_tol = ccfg["quantize_rel_tol"]
    max_b = ccfg["quantize_max_b"]
    w = cfg["gates"]["ovpp_weights"]
    z = split["z_curr"]; z_next = split["z_next"]; u = split["u"]
    y = split["y_curr"]
    N, D = z.shape

    # ---- 1. subspace projection & readout fit
    mean_z = z.mean(axis=0)
    zc = z - mean_z
    U, S, Vt = np.linalg.svd(zc, full_matrices=False)
    energy = np.cumsum(S ** 2) / max(float(np.sum(S ** 2)), 1e-30)
    d_r = int(np.searchsorted(energy, cfg["classifier"]["energy_threshold"]) + 1)
    d_r = min(d_r, D, cfg["classifier"]["n_max"])
    V_r = Vt[:d_r].T
    X = zc @ V_r
    Xn = (z_next - mean_z) @ V_r

    # readout: observed y ≈ C X^T + o0 (latent X -> output y); spec shorthand Y ≈ C X' + o0
    phi_r = np.hstack([X, np.ones((N, 1))])
    coef_r = _ridge_multi(phi_r, y, lam)
    C = coef_r[:d_r].T  # output_dim x d_r
    o0 = coef_r[-1]
    pred_y = phi_r @ coef_r
    ss_res_y = float(np.sum((y - pred_y) ** 2))
    ss_tot_y = float(np.sum((y - y.mean(axis=0)) ** 2))
    readout_r2 = 1.0 - ss_res_y / max(ss_tot_y, 1e-30)
    # P_0 = orth(C)
    Qc, _ = np.linalg.qr(C.T)
    P0 = Qc[:, :min(d_r, Qc.shape[1])].T  # r x d_r
    P0 = P0[:min(P0.shape[0], d_r)]

    phi = _design_latent(X, u, d_r)
    n_cols = phi.shape[1]
    factors = _column_factors(d_r)
    assert len(factors) == n_cols

    # ---- 2. Krylov–SVD eps-closure loop
    eps_star = cfg["classifier"]["eps_star"]
    krylov_iters = []
    P = P0.copy()
    coef = _ridge_multi(phi, Xn, lam)
    for k in range(8):
        A0_k = np.zeros((d_r, d_r))
        A0_k[:, :] = coef[:d_r].T
        proj = np.eye(d_r) - P.T @ P
        E_k = A0_k @ proj
        rho_k = float(np.linalg.norm(E_k) / max(np.linalg.norm(A0_k), 1e-12))
        residual_k = float(np.linalg.norm(Xn - phi @ coef) / max(np.linalg.norm(Xn - Xn.mean(axis=0)), 1e-30))
        krylov_iters.append({"k": k, "rows_P": int(P.shape[0]), "rho_k": round(rho_k, 12),
                             "rel_residual": round(residual_k, 9), "terminated": bool(rho_k <= eps_star or P.shape[0] >= cfg["classifier"]["n_max"])})
        if rho_k <= eps_star or P.shape[0] >= cfg["classifier"]["n_max"]:
            break
        # expand P by the leading left singular direction of the unclosed residual
        resid = Xn - phi @ coef
        U_r, S_r, _ = np.linalg.svd(resid, full_matrices=False)
        # project direction into latent coordinate space via least squares on X
        dir_lat, *_ = np.linalg.lstsq(X, U_r[:, 0], rcond=None)
        v = dir_lat / max(np.linalg.norm(dir_lat), 1e-12)
        v = v - P.T @ (P @ v)
        nv = np.linalg.norm(v)
        if nv < 1e-10:
            break
        P = np.vstack([P, v / nv])

    # ---- 3. STLSQ + OVPP composite defect descent across successive basis refinements
    ss_tot = max(float(np.linalg.norm(Xn - Xn.mean(axis=0))), 1e-30)
    idx_state = list(range(d_r))
    idx_const = [n_cols - 1]
    if u is not None:
        idx_bilin = list(range(d_r, 2 * d_r))
        idx_u = [2 * d_r]
        stages = [
            ("S0_linear_affine", np.array(idx_state + idx_const)),
            ("S1_add_input_terms", np.array(idx_state + idx_u + idx_const)),
            ("S2_add_bilinear_terms", np.arange(n_cols)),
        ]
    else:
        stages = [("S0_linear_affine", np.arange(n_cols))]

    def defect(coef_, mask_):
        mask_ = np.asarray(mask_)
        if mask_.dtype == bool:
            idx = mask_
        else:
            idx = np.zeros(n_cols, dtype=bool)
            idx[mask_] = True
        pred = phi[:, idx] @ coef_
        rel_res = float(np.linalg.norm(Xn - pred) / ss_tot)
        Cfull = np.zeros((n_cols, d_r))
        Cfull[idx] = coef_
        A0_ = Cfull[:d_r].T
        proj = np.eye(d_r) - P.T @ P
        rho_ = float(np.linalg.norm(A0_ @ proj) / max(np.linalg.norm(A0_), 1e-12))
        term_ratio = float(np.sum(idx)) / n_cols
        val = w["residual"] * rel_res + w["closure_leak"] * rho_ + w["term_ratio"] * term_ratio
        return val, rel_res, rho_, term_ratio

    iterations = []
    defects = []
    for alpha, (stage_name, mask) in enumerate(stages):
        c_stage = _ridge_multi(phi[:, mask], Xn, lam)
        dv, rr, rho_, tr = defect(c_stage, mask)
        iterations.append({"alpha": alpha, "action": stage_name, "n_terms": int(len(mask)),
                           "defect": round(dv, 9), "rel_residual": round(rr, 9),
                           "closure_leak": round(rho_, 12), "term_ratio": round(tr, 6)})
        defects.append(dv)
    strict_descent = all(defects[i + 1] < defects[i] - 1e-12 for i in range(len(defects) - 1))

    # STLSQ threshold applied to the full-basis coefficients, with one refit if anything is pruned
    full_mask = np.ones(n_cols, dtype=bool)
    coef = _ridge_multi(phi, Xn, lam)
    col_mags = [float(np.max(np.abs(coef[pos]))) for pos in range(n_cols)]
    below = [j for j in range(n_cols) if col_mags[j] < gamma]
    stlsq_log = {"gamma": gamma, "pruned_columns": below,
                 "pruned_factors": [factors[j] for j in below]}
    if below:
        active = full_mask.copy()
        active[below] = False
        coef = _ridge_multi(phi[:, active], Xn, lam)
        dv, rr, rho_, tr = defect(coef, active)
        stlsq_log.update({"pruned": True, "defect_after_prune": round(dv, 9),
                          "rel_residual_after_prune": round(rr, 9)})
    else:
        active = full_mask
        stlsq_log.update({"pruned": False, "note": "no full-basis coefficient below gamma"})

    ovpp = {"initial_defect": round(defects[0], 9), "final_defect": round(defects[-1], 9),
            "accepted_steps": len(stages) - 1, "strict_descent": bool(strict_descent),
            "weights": w, "iterations": iterations,
            "defect_trace": [round(x, 9) for x in defects], "stlsq": stlsq_log}

    # ---- 4. dyadic Q31 quantization of the active coefficients
    idx_active = list(np.where(active)[0])
    terms = []
    dropped_zero = []
    quant_report = []
    for out_i in range(d_r):
        for pos, j in enumerate(idx_active):
            cval = float(coef[pos][out_i])
            if abs(cval) < 1e-15:
                dropped_zero.append({"out": out_i, "column": int(j)})
                continue
            q = quantize_dyadic(cval, rel_tol=q_tol, max_b=max_b)
            if q is None:
                dropped_zero.append({"out": out_i, "column": int(j), "reason": "rounded_to_zero"})
                continue
            terms.append({"out": out_i, "factors": factors[int(j)], "p": q["p"], "b": q["b"],
                          "float_coef": cval, "quantized_value": q["value"]})
            quant_report.append({"out": out_i, "factors": factors[int(j)], "float": cval, "p": q["p"],
                                 "b": q["b"], "abs_error": q["abs_error"]})

    # compiler29 dead-row pruning (rows without any term)
    rows_with_terms = sorted({t["out"] for t in terms})
    dead_rows = [i for i in range(d_r) if i not in rows_with_terms]
    if dead_rows:
        remap = {old: new for new, old in enumerate(rows_with_terms)}
        for t in terms:
            t["out"] = remap[t["out"]]
        n_outputs = len(rows_with_terms)
    else:
        n_outputs = d_r

    # reconstructed quantized A0 and spectral radius
    A0q = np.zeros((n_outputs, d_r))
    for t in terms:
        if t["factors"] and t["factors"][0].startswith("x") and len(t["factors"]) == 1:
            j = int(t["factors"][0][1:])
            A0q[t["out"], j] += t["quantized_value"]
    eig = np.linalg.eigvals(A0q)
    rho_q = float(np.max(np.abs(eig))) if eig.size else 0.0

    # ---- 5. compile U-FORMAT + PNRG1 + compiler51 typing
    u_check = K.validate_u_format(d_r, 1, n_outputs, terms, tick_limit=8192,
                                  limits=cfg["crystallizer"]["u_format_limits"])
    prog = K.compile_pnrg1(terms, d_r, 1, n_outputs, epoch_K=0, tick_limit=8192,
                           limits=cfg["crystallizer"]["pnrg1_limits"])
    typing = K.compile51_static_types(prog)
    pnrg1_meta = {"bytes": len(prog), "sha256": hashlib.sha256(prog).hexdigest(),
                  "n_terms": len(terms), "n_instr": len(terms) + 1, "typing": typing,
                  "compiler29": {"rows_removed": len(dead_rows), "dead_rows": dead_rows},
                  "u_format_valid": u_check["ok"], "u_format_problems": u_check["problems"]}

    law = {
        "format": "U-FORMAT/1.0",
        "n_states": d_r, "n_inputs": 1, "n_outputs": n_outputs,
        "latent": {"mean_z": mean_z.tolist(), "V_r": V_r.tolist(), "d_r": d_r},
        "readout": {"C": C.tolist(), "o0": o0.tolist(), "r2": readout_r2},
        "terms": [{"out": t["out"], "factors": t["factors"], "p": t["p"], "b": t["b"],
                   "quantized_value": t["quantized_value"]} for t in terms],
        "spectral_radius_A0": rho_q,
    }
    law_canonical = json.dumps(law, sort_keys=True, separators=(",", ":")).encode("utf-8")
    law_sha = hashlib.sha256(law_canonical).hexdigest()
    return {
        "law": law, "law_sha256": law_sha, "prog": prog,
        "crystallization": {
            "d_r": d_r, "signal_energy_captured": float(energy[d_r - 1]),
            "readout_r2": readout_r2, "ridge_lambda": lam, "stlsq_gamma": gamma,
            "krylov_iters": krylov_iters, "ovpp": ovpp,
            "quantization": {"rel_tol": q_tol, "max_b": max_b, "terms": quant_report,
                             "max_abs_error": max([q["abs_error"] for q in quant_report], default=0.0)},
            "spectral_radius_A0": rho_q, "eta_stability": cfg["classifier"]["eta_stability"],
            "spectral_ok": bool(rho_q <= 1.0 + cfg["classifier"]["eta_stability"]),
            "pnrg1": pnrg1_meta, "dropped_zero_terms": dropped_zero,
        },
        "target_override": target_override,
    }
