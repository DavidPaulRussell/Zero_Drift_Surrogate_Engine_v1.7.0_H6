"""Phase 1 — 8S Four-Rail classifier (operational T1–T14 subset for this benchmark).

Operational taxonomy used by this build (the attachment master prompt names T1–T14
and specifically T4, T10, T11, T14 but does not print the full class table):
  T1  linear / bilinear-in-input polynomial dynamics, linear-in-state
  T4  orthogonal projection (A^2=A, A^T=A, non-negative eigenvalues 0/1)
  T10 Markov / row-stochastic linear dynamics
  T11 constrained-optimisation response map, admitted ONLY after KKT pre-check
  T14 closure obstruction (delta Delta_8S == 0): rejected with E_closure
Other Atlas classes (T2,T3,T5-T9,T12,T13) are not reachable by these fixtures and are
declared untested, not claimed.

Erratta compliance implemented here:
  (a) retraction T_8S^(0)[L] = L allowed ONLY for T4 and for pure-linear T1 with
      operator dimension <= 3x3; every other admitted candidate carries an explicit
      residual witness.
  (b) T11 requires a KKT / Euler-Lagrange pre-check before any fold compilation.
  (c) T14 obstruction rejected from Tier A with typed error E_closure.
"""
from dataclasses import dataclass, asdict

import numpy as np


def _ridge_lstsq(phi, target, lam):
    p = phi.shape[1]
    reg = lam * np.eye(p)
    reg[-1, -1] = 0.0  # do not regularise intercept column
    lhs = phi.T @ phi + reg
    return np.linalg.solve(lhs, phi.T @ target)


def _design(x, u):
    cols = [x]
    if u is not None:
        cols.append(x * u[:, None])
        cols.append(u[:, None])
    cols.append(np.ones((x.shape[0], 1)))
    return np.hstack(cols)


def kkt_precheck(Q, A, b, x_star, lam, c, tol=1e-8):
    """Checks stationarity and primal feasibility of an equality-constrained QP:
    min 0.5 x^T Q x - c^T x  s.t.  A x = b  (inequalities absent in this fixture).
    Returns (ok, max_residual, n_checked).
    """
    Q = np.asarray(Q, float); A = np.asarray(A, float); b = np.asarray(b, float)
    x_star = np.asarray(x_star, float); lam = np.asarray(lam, float); c = np.asarray(c, float)
    n = x_star.shape[-1]
    worst = 0.0
    for i in range(x_star.shape[0]):
        xi, li, ci = x_star[i], lam[i], c[i]
        stat = Q @ xi + A.T @ li - ci
        primal = A @ xi - b
        worst = max(worst, float(np.max(np.abs(stat))), float(np.max(np.abs(primal))))
    return {"ok": bool(worst <= tol), "max_residual": worst, "n_checked": int(x_star.shape[0]), "tol": tol}


@dataclass
class RailDecision:
    label: str
    admitted: bool
    retraction_allowed: bool
    subtype: str
    typed_error: str
    reason: str
    eta_ind: float
    d_r: int
    diagnostics: dict
    residual_witness: dict = None

    def to_dict(self):
        return asdict(self)


def classify(z_curr, z_next, u=None, cfg=None, optimisation_certificate=None, name="dataset"):
    """Classifies a trajectory dataset against the operational rail taxonomy."""
    cfg = cfg or {}
    c = cfg.get("classifier", {})
    eps_star = c.get("eps_star", 1e-4)
    n_max = c.get("n_max", 128)
    energy_th = c.get("energy_threshold", 0.999)
    min_r2 = c.get("min_one_step_r2", 0.98)
    max_hold_res = c.get("max_holdout_rel_residual", 0.02)
    eta_stab = c.get("eta_stability", 0.01)
    N, D = z_curr.shape
    z_next = np.asarray(z_next, float)
    u_arr = None if u is None else np.asarray(u, float)

    # ---- latent discovery (SVD of centred current-state observations)
    mean = z_curr.mean(axis=0)
    zc = z_curr - mean
    U, S, Vt = np.linalg.svd(zc, full_matrices=False)
    energy = np.cumsum(S ** 2) / max(float(np.sum(S ** 2)), 1e-30)
    d_r = int(np.searchsorted(energy, energy_th) + 1)
    d_r = min(d_r, D, n_max)
    V_r = Vt[:d_r].T  # D x d_r
    X = zc @ V_r
    Xn = (z_next - mean) @ V_r

    # ---- fit on fit-window (first 60% of supplied window), validate on tail (40%)
    n_fit = max(8, int(0.6 * N))
    phi = _design(X, u_arr)
    coef = _ridge_lstsq(phi[:n_fit], Xn[:n_fit], 1e-10)
    pred_tr = phi[:n_fit] @ coef
    ss_res_tr = float(np.sum((Xn[:n_fit] - pred_tr) ** 2))
    ss_tot_tr = float(np.sum((Xn[:n_fit] - Xn[:n_fit].mean(axis=0)) ** 2))
    r2_train = 1.0 - ss_res_tr / max(ss_tot_tr, 1e-30)
    pred_ho = phi[n_fit:] @ coef
    ss_res_ho = float(np.sum((Xn[n_fit:] - pred_ho) ** 2))
    ss_tot_ho = float(np.sum((Xn[n_fit:] - Xn[n_fit:].mean(axis=0)) ** 2))
    r2_holdout = 1.0 - ss_res_ho / max(ss_tot_ho, 1e-30)
    holdout_rel_residual = float(np.sqrt(ss_res_ho) / max(np.sqrt(ss_tot_ho), 1e-30))

    # ---- full-window fit for structure diagnostics
    coef_full = _ridge_lstsq(phi, Xn, 1e-10)
    A0 = coef_full[:d_r].T  # d_r x d_r
    if u_arr is not None:
        A1 = coef_full[d_r:2 * d_r].T
        b0 = coef_full[2 * d_r].reshape(-1)
        b1 = coef_full[2 * d_r + 1].reshape(-1)
    else:
        A1 = np.zeros_like(A0); b0 = coef_full[d_r].reshape(-1); b1 = np.zeros(d_r)
    bilinear_norm = float(np.linalg.norm(A1))
    try:
        eig_lat = np.linalg.eigvals(A0)
        rho = float(np.max(np.abs(eig_lat)))
    except Exception:
        rho = float("nan")

    # ---- original-space linear fit for projection / stochastic tests
    phi_d = np.hstack([z_curr, np.ones((N, 1))])
    if u_arr is not None:
        phi_d = np.hstack([z_curr, z_curr * u_arr[:, None], u_arr[:, None], np.ones((N, 1))])
    coef_d = _ridge_lstsq(phi_d, z_next, 1e-9)
    # row-vector convention: z_next ~ z_curr @ M_rows + const
    M_rows = coef_d[:D]
    is_projection = bool(np.linalg.norm(M_rows @ M_rows - M_rows) <= 1e-3 * max(1.0, np.linalg.norm(M_rows))
                         and np.linalg.norm(M_rows - M_rows.T) <= 1e-3 * max(1.0, np.linalg.norm(M_rows)))
    # affine simplex test: images of the D unit vertices must be probability vectors
    if u_arr is None:
        c_offset = coef_d[D]            # intercept row
        vertex_preds = M_rows + c_offset[None, :]
    else:
        vertex_preds = M_rows           # input-dependent affine map: test linear part only
    nonneg = bool(np.min(vertex_preds) >= -1e-7)
    row_sums = vertex_preds.sum(axis=1)
    is_stochastic = bool(nonneg and np.max(np.abs(row_sums - 1.0)) <= 1e-5)

    diag = {
        "N": int(N), "D": int(D), "d_r": d_r,
        "singular_values_top8": [round(float(x), 6) for x in S[:8]],
        "energy_top_dr": round(float(energy[d_r - 1]), 9),
        "r2_train": round(float(r2_train), 9), "r2_holdout": round(float(r2_holdout), 9),
        "holdout_rel_residual": round(float(holdout_rel_residual), 9),
        "closure_leak": round(float(max(0.0, holdout_rel_residual - eps_star)), 9),
        "spectral_radius_A0": round(float(rho), 9),
        "bilinear_norm": round(bilinear_norm, 9),
        "is_projection_original_space": is_projection,
        "is_row_stochastic_original_space": is_stochastic,
        "eps_star": eps_star, "eta_stability": eta_stab,
    }
    eta_ind = round(float(max(0.0, 1.0 - r2_holdout)), 6)

    # ---- admission test
    admitted = bool(r2_train >= min_r2 and r2_holdout >= min_r2 and holdout_rel_residual <= max_hold_res and d_r <= n_max)
    if not admitted:
        reason_bits = []
        if r2_train < min_r2: reason_bits.append(f"r2_train {r2_train:.4f} < {min_r2}")
        if r2_holdout < min_r2: reason_bits.append(f"r2_holdout {r2_holdout:.4f} < {min_r2}")
        if holdout_rel_residual > max_hold_res: reason_bits.append(f"holdout_rel_residual {holdout_rel_residual:.4f} > {max_hold_res}")
        if d_r > n_max: reason_bits.append(f"d_r {d_r} > n_max {n_max}")
        return RailDecision("T14", False, False, "closure_obstruction", "E_closure",
                            "; ".join(reason_bits), eta_ind, d_r, diag, residual_witness=None)

    # ---- KKT pre-check for T11 claims (erratum b)
    kkt_result = None
    if optimisation_certificate is not None:
        cert = optimisation_certificate
        kkt_result = kkt_precheck(cert["Q"], cert["A"], cert["b"], cert["x_star"], cert["lam"], cert["c"])
        diag["kkt_precheck"] = kkt_result
        if kkt_result["ok"]:
            wit = {"note": "non-T4 class requires explicit residual witness (erratum a)",
                   "sample_index": 0, "residual_norm": float(np.linalg.norm(Xn[0] - (phi @ coef_full)[0]))}
            return RailDecision("T11", True, False, "constrained_optimisation", "",
                                "admitted via KKT/Euler-Lagrange pre-check", eta_ind, d_r, diag, residual_witness=wit)
        diag["kkt_claim_rejected"] = True

    if is_projection:
        return RailDecision("T4", True, True, "orthogonal_projection", "",
                            "A^2=A and A^T=A verified; Theorem J retraction applies", eta_ind, d_r, diag,
                            residual_witness=None)
    if is_stochastic:
        return RailDecision("T10", True, False, "markov_stochastic", "",
                            "row-stochastic transition matrix verified", eta_ind, d_r, diag,
                            residual_witness={"note": "non-T4 class requires residual witness (erratum a)",
                                              "sample_index": 0,
                                              "residual_norm": float(np.linalg.norm(Xn[0] - (phi @ coef_full)[0]))})

    retraction = bool(bilinear_norm <= 1e-6 and d_r <= 3)
    subtype = "linear" if bilinear_norm <= 1e-6 else "bilinear_input"
    witness = None
    if not retraction:
        i = 0
        pred = phi @ coef_full
        witness = {"note": "residual witness required: non-T4 or T1 with non-linear input terms",
                   "sample_index": i, "input_u": None if u_arr is None else float(u_arr[i]),
                   "exact_next_latent": [round(float(v), 9) for v in Xn[i]],
                   "predicted_next_latent": [round(float(v), 9) for v in pred[i]],
                   "residual_norm": round(float(np.linalg.norm(Xn[i] - pred[i])), 9),
                   "bilinear_norm": round(bilinear_norm, 9), "d_r": d_r,
                   "theorem_j_retraction_scope": "T4 and pure-linear T1 with dim <= 3x3 only"}
    return RailDecision("T1", True, retraction, subtype, "",
                        "linear-in-state dynamics closed within eps*" + ("; bilinear input terms present" if bilinear_norm > 1e-6 else ""),
                        eta_ind, d_r, diag, residual_witness=witness)


# ---------------------------------------------------------------- synthetic class fixtures
def build_class_fixtures(cfg):
    """Small independent fixtures exercising T4, T10, T11 (valid + invalid KKT), T14."""
    rng = np.random.default_rng(cfg["seed"] + 7)
    T = 400
    out = {}

    # T4: rational orthogonal projection of rank 2 in R^4 (iid pair draw: z' = P z + tiny noise)
    B = np.array([[1.0, 0.0], [0.0, 1.0], [0.5, 0.25], [-0.25, 0.5]])
    P = B @ np.linalg.inv(B.T @ B) @ B.T
    zc = rng.normal(size=(T, 4))
    zn = zc @ P.T + 1e-6 * rng.normal(size=(T, 4))
    out["fixture_T4_projection"] = {"z_curr": zc, "z_next": zn, "u": None, "expect": "T4"}

    # T10: row-stochastic Markov transition (4 states), ensemble of distributions
    M = np.array([[0.7, 0.1, 0.1, 0.1], [0.2, 0.6, 0.1, 0.1],
                  [0.1, 0.2, 0.6, 0.1], [0.1, 0.1, 0.2, 0.6]])
    zc_list, zn_list = [], []
    for _ in range(60):
        d = rng.dirichlet(np.ones(4))
        for _st in range(8):
            d_next = d @ M
            zc_list.append(d); zn_list.append(d_next)
            d = d_next
    out["fixture_T10_markov"] = {"z_curr": np.array(zc_list), "z_next": np.array(zn_list),
                                 "u": None, "expect": "T10"}

    # T11: argmin of equality-constrained QP with n=2, m=1, Q=I, A=[1,1], b=1
    Qm = np.eye(2); Am = np.array([[1.0, 1.0]]); bm = np.array([1.0])
    t = np.arange(T + 1)
    C = np.column_stack([1.5 + np.cos(0.1 * t), 1.2 + np.sin(0.13 * t)])
    Xstar = C - ((C.sum(axis=1) - 1.0) / 2.0)[:, None] * np.ones((1, 2))
    lam = ((C.sum(axis=1) - 1.0) / 2.0)[:, None]
    cert = {"Q": Qm.tolist(), "A": Am.tolist(), "b": bm.tolist(), "x_star": Xstar[:T],
            "lam": lam[:T], "c": C[:T]}
    out["fixture_T11_optimisation"] = {"z_curr": C[:T], "z_next": Xstar[:T], "u": None,
                                       "expect": "T11", "optimisation_certificate": cert}
    bad_cert = dict(cert); bad_cert["lam"] = lam[:T] + 0.75
    out["fixture_T11_bad_kkt"] = {"z_curr": C[:T], "z_next": Xstar[:T], "u": None,
                                  "expect": "T1_T11_claim_rejected", "optimisation_certificate": bad_cert}

    # T14: quadratic closure obstruction scalar
    s = np.zeros(T + 1); s[0] = 0.4
    for i in range(T):
        s[i + 1] = 0.85 * s[i] * s[i] + 0.12
    out["fixture_T14_quadratic"] = {"z_curr": s[:T, None], "z_next": s[1:, None], "u": None, "expect": "T14"}
    return out
