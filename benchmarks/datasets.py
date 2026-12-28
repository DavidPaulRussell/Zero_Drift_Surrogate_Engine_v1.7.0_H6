"""Phase 0 — trajectory ingestion, normalization, chronological splits,
negative-control scaffolding and content-addressed manifest.

All synthetic datasets are generated deterministically from config seed; no external
data is required. Ground-truth law coefficients are exact dyadic rationals.
"""
import hashlib
import json
import os
from fractions import Fraction

import numpy as np

# ---------------------------------------------------------------- ground truth (exact dyadic)
A0 = np.array([
    [44 / 64, 6 / 64, 3 / 64],
    [6 / 64, 44 / 64, 6 / 64],
    [3 / 64, 6 / 64, 40 / 64],
], dtype=np.float64)
A1 = np.array([
    [5 / 64, -2 / 64, 1 / 64],
    [1 / 64, 4 / 64, -3 / 64],
    [-2 / 64, 1 / 64, 4 / 64],
], dtype=np.float64)
B0 = np.array([128 / 64, -80 / 64, 104 / 64], dtype=np.float64)
B1 = np.array([8 / 64, 6 / 64, -4 / 64], dtype=np.float64)
X0 = np.array([0.4, -0.2, 0.3], dtype=np.float64)
SHIFT_DELTA = 0.15  # spectral shift applied at regime_shift_global_tick


def input_signal(T):
    t = np.arange(T, dtype=np.float64)
    return 0.6 * np.sin(0.07 * t) + 0.25 * np.sin(0.023 * t + 1.1) + 0.15 * np.cos(0.19 * t)


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def _arr_digest(a):
    a = np.ascontiguousarray(a, dtype="<f8")
    return sha256_bytes(a.tobytes())


def simulate_positive(cfg, rng):
    T = cfg["dataset"]["T"]
    D = cfg["dataset"]["obs_dim"]
    d = cfg["dataset"]["latent_dim"]
    sigma = cfg["dataset"]["noise_sigma"]
    shift_tick = cfg["dataset"]["regime_shift_global_tick"]
    W = rng.normal(0.0, 0.5, size=(D, d))
    u = input_signal(T + 1)
    xs = np.zeros((T + 1, d), dtype=np.float64)
    xs[0] = X0
    for t in range(T):
        A = A0 + (SHIFT_DELTA * np.eye(d) if t >= shift_tick else 0.0)
        xs[t + 1] = A @ xs[t] + A1 @ (xs[t] * u[t]) + B0 + B1 * u[t]
    z_clean = xs @ W.T
    y_clean = xs.copy()
    z = z_clean + rng.normal(0.0, sigma, size=z_clean.shape)
    y = y_clean + rng.normal(0.0, sigma, size=y_clean.shape)
    return {"z": z, "u": u, "y": y, "W": W, "x_true": xs, "A0_shift": A0 + SHIFT_DELTA * np.eye(d)}


def build_datasets(root, cfg):
    """Generates datasets, normalization metadata, chronological splits and manifest."""
    os.makedirs(os.path.join(root, "benchmarks", "datasets"), exist_ok=True)
    seed = cfg["seed"]
    rng = np.random.default_rng(seed)
    pos = simulate_positive(cfg, rng)
    T = cfg["dataset"]["T"]
    D = cfg["dataset"]["obs_dim"]
    n_cry = cfg["dataset"]["split"]["crystallization"]
    n_val = cfg["dataset"]["split"]["validation_shadowing"]
    # checks
    assert pos["z"].shape == (T + 1, D)
    assert n_cry + n_val < T, "stress window empty"

    # affine scaling fitted ONLY on crystallization window (avoids temporal leakage)
    z_cry_raw = pos["z"][:n_cry]
    mean_z = z_cry_raw.mean(axis=0)
    scale_z = z_cry_raw.std(axis=0)
    scale_z = np.where(scale_z < 1e-12, 1.0, scale_z)
    u_scale = 1.0
    z_norm = (pos["z"] - mean_z) / scale_z
    y_norm = (pos["y"] - mean_z[:3]) / scale_z[:3]
    norm_meta = {"mean_z": mean_z.tolist(), "scale_z": scale_z.tolist(),
                 "u_scale": u_scale, "y_mean": mean_z[:3].tolist(), "y_scale": scale_z[:3].tolist()}

    splits = {
        "crystallization": {"z_curr": z_norm[0:n_cry], "z_next": z_norm[1:n_cry + 1],
                            "u": pos["u"][0:n_cry] / u_scale,
                            "y_curr": y_norm[0:n_cry], "y_next": y_norm[1:n_cry + 1]},
        "validation_shadowing": {"z_curr": z_norm[n_cry:n_cry + n_val], "z_next": z_norm[n_cry + 1:n_cry + n_val + 1],
                                 "u": pos["u"][n_cry:n_cry + n_val] / u_scale,
                                 "z_obs": z_norm[n_cry:n_cry + n_val + 1],
                                 "u_obs": pos["u"][n_cry:n_cry + n_val + 1] / u_scale},
        "regime_shift_stress": {"z_curr": z_norm[n_cry + n_val:T], "z_next": z_norm[n_cry + n_val + 1:T + 1],
                                "u": pos["u"][n_cry + n_val:T] / u_scale,
                                "z_obs": z_norm[n_cry + n_val:T + 1],
                                "u_obs": pos["u"][n_cry + n_val:T + 1] / u_scale},
    }

    # ---------------------------------------------------------------- negative controls
    rng2 = np.random.default_rng(seed + 101)
    controls = {}
    controls["gaussian_iid"] = rng2.normal(0.0, 1.0, size=(T + 1, D))
    perm = rng2.permutation(T + 1)
    controls["shuffled_time"] = z_norm[:T + 1][perm].copy()
    v1 = rng2.normal(0.0, 1.0, size=D)
    v1 /= np.linalg.norm(v1)
    drift = np.zeros((T + 1, D))
    drift[0] = 0.2 * v1
    for t in range(T):
        drift[t + 1] = drift[t] + (0.05 * np.sin(0.05 * t + 0.3)) * v1 + rng2.normal(0.0, 1e-4, size=D)
    controls["nonautonomous_rank1_drift"] = drift
    v2 = rng2.normal(0.0, 1.0, size=D)
    v2 /= np.linalg.norm(v2)
    s = np.zeros(T + 1)
    s[0] = 0.4
    for t in range(T):
        s[t + 1] = 0.85 * s[t] * s[t] + 0.12
    controls["quadratic_closure_obstruction"] = s[:, None] * v2[None, :] + rng2.normal(0.0, 1e-4, size=(T + 1, D))

    # persist npy files
    ds_dir = os.path.join(root, "benchmarks", "datasets")
    entries = {}
    np.save(os.path.join(ds_dir, "positive_z.npy"), z_norm)
    np.save(os.path.join(ds_dir, "positive_y.npy"), y_norm)
    np.save(os.path.join(ds_dir, "positive_u.npy"), pos["u"] / u_scale)
    entries["positive"] = {
        "files": ["positive_z.npy", "positive_y.npy", "positive_u.npy"],
        "shape": list(z_norm.shape),
        "content_sha256": sha256_bytes(z_norm.astype("<f8").tobytes() + y_norm.astype("<f8").tobytes() + (pos["u"] / u_scale).astype("<f8").tobytes()),
        "split": cfg["dataset"]["split"],
        "regime_shift_global_tick": cfg["dataset"]["regime_shift_global_tick"],
    }
    for name, arr in controls.items():
        fn = f"control_{name}.npy"
        np.save(os.path.join(ds_dir, fn), arr)
        entries["control_" + name] = {"files": [fn], "shape": list(arr.shape),
                                      "content_sha256": _arr_digest(arr)}
    manifest = {
        "schema": "b01.benchmarks.manifest.v1",
        "seed": seed,
        "dataset_spec": cfg["dataset"],
        "normalization": norm_meta,
        "datasets": entries,
        "controls_expected": ["control_gaussian_iid", "control_shuffled_time",
                              "control_nonautonomous_rank1_drift", "control_quadratic_closure_obstruction"],
        "ground_truth": {
            "A0": A0.tolist(), "A1": A1.tolist(), "B0": B0.tolist(), "B1": B1.tolist(),
            "note": "synthetic benchmark fixtures authored for this build; exact dyadic rationals",
        },
        "split_slices": {"crystallization": [0, n_cry], "validation_shadowing": [n_cry, n_cry + n_val],
                         "regime_shift_stress": [n_cry + n_val, T],
                         "shift_tick_global": cfg["dataset"]["regime_shift_global_tick"]},
    }
    with open(os.path.join(root, "benchmarks", "manifest.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(manifest, fh, indent=2)
    return {"manifest": manifest, "splits": splits, "controls": controls, "pos": pos,
            "z_norm": z_norm, "y_norm": y_norm, "u_norm": pos["u"] / u_scale}


def verify_manifest(root, manifest):
    ds_dir = os.path.join(root, "benchmarks", "datasets")
    bad = []
    for name, e in manifest["datasets"].items():
        if name == "positive":
            z = np.load(os.path.join(ds_dir, "positive_z.npy"))
            y = np.load(os.path.join(ds_dir, "positive_y.npy"))
            u = np.load(os.path.join(ds_dir, "positive_u.npy"))
            h = sha256_bytes(z.astype("<f8").tobytes() + y.astype("<f8").tobytes() + u.astype("<f8").tobytes())
        else:
            arr = np.load(os.path.join(ds_dir, e["files"][0]))
            h = _arr_digest(arr)
        if h != e["content_sha256"]:
            bad.append(name)
    return {"ok": not bad, "checked": len(manifest["datasets"]), "bad": bad}
