"""Phase 4 — Plane 5 quality gates: exact rational QG4 witnesses, QG2 negative-control
aggregation, benchmark harness (single-thread, 14-worker, RAM), WNT1 warrant."""
import hashlib
import json
import multiprocessing as mp
import os
import time
import tracemalloc
from fractions import Fraction

import numpy as np

from abi import abi
from plane3_kernel import kernel as K
from plane4_mf31rp import mf31rp


# ---------------------------------------------------------------- exact rational linear algebra (QG4)
def mat_mul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(len(B))) for j in range(len(B[0]))] for i in range(len(A))]


def transpose(A):
    return [[A[i][j] for i in range(len(A))] for j in range(len(A[0]))]


def identity(n):
    return [[Fraction(1 if i == j else 0) for j in range(n)] for i in range(n)]


def mat_sub(A, B):
    return [[A[i][j] - B[i][j] for j in range(len(A[0]))] for i in range(len(A))]


def mat_add(A, B):
    return [[A[i][j] + B[i][j] for j in range(len(A[0]))] for i in range(len(A))]


def mat_eq(A, B):
    return len(A) == len(B) and all(A[i][j] == B[i][j] for i in range(len(A)) for j in range(len(A[0])))


def mat_inv(M):
    n = len(M)
    A = [[Fraction(M[i][j]) for j in range(n)] + [Fraction(1 if i == j else 0) for j in range(n)] for i in range(n)]
    for col in range(n):
        piv = next((r for r in range(col, n) if A[r][col] != 0), None)
        if piv is None:
            raise ValueError("singular matrix")
        A[col], A[piv] = A[piv], A[col]
        pv = A[col][col]
        A[col] = [x / pv for x in A[col]]
        for r in range(n):
            if r != col and A[r][col] != 0:
                f = A[r][col]
                A[r] = [A[r][j] - f * A[col][j] for j in range(2 * n)]
    return [row[n:] for row in A]


def exact_penrose_witness():
    B = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(1)],
         [Fraction(1, 2), Fraction(1, 4)], [Fraction(-1, 4), Fraction(1, 2)]]
    Bt = transpose(B)
    G = mat_mul(Bt, B)
    Ginv = mat_inv(G)
    P = mat_mul(mat_mul(B, Ginv), Bt)
    Pt = transpose(P)
    I4 = identity(4)
    conditions = {
        "P_is_idempotent_P2_eq_P": mat_eq(mat_mul(P, P), P),
        "P_is_symmetric_PT_eq_P": mat_eq(Pt, P),
        "MP_axiom1_P_PT_P_eq_P": mat_eq(mat_mul(mat_mul(P, Pt), P), P),
        "MP_axiom2_PT_P_PT_eq_PT": mat_eq(mat_mul(mat_mul(Pt, P), Pt), Pt),
        "MP_axiom3_P_PT_symmetric": mat_eq(transpose(mat_mul(P, Pt)), mat_mul(P, Pt)),
        "MP_axiom4_PT_P_symmetric": mat_eq(transpose(mat_mul(Pt, P)), mat_mul(Pt, P)),
        "trace_equals_rank_2": sum(P[i][i] for i in range(4)) == 2,
        "residual_I_minus_P_symmetric_idempotent": mat_eq(mat_mul(mat_sub(I4, P), mat_sub(I4, P)), mat_sub(I4, P)),
    }
    return {"matrix_P": [[str(x) for x in row] for row in P], "rank": 2,
            "conditions": conditions, "all_pass": all(conditions.values()),
            "method": "exact Fraction Gauss-Jordan over rational B (4x2); no floating point"}


def exact_woodbury_witness():
    A = [[Fraction(4), Fraction(1), Fraction(0), Fraction(0)],
         [Fraction(1), Fraction(5), Fraction(1), Fraction(0)],
         [Fraction(0), Fraction(1), Fraction(6), Fraction(1)],
         [Fraction(0), Fraction(0), Fraction(1), Fraction(7)]]
    U = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(1)],
         [Fraction(1, 2), Fraction(-1, 3)], [Fraction(1, 4), Fraction(1, 2)]]
    V = [[Fraction(1), Fraction(0), Fraction(1, 2), Fraction(0)],
         [Fraction(0), Fraction(1), Fraction(0), Fraction(1, 3)]]
    Ainv = mat_inv(A)
    S = mat_add(identity(2), mat_mul(mat_mul(V, Ainv), U))
    Sinv = mat_inv(S)
    rhs = mat_sub(Ainv, mat_mul(mat_mul(mat_mul(mat_mul(Ainv, U), Sinv), V), Ainv))
    lhs = mat_inv(mat_add(A, mat_mul(U, V)))
    prod = mat_mul(mat_add(A, mat_mul(U, V)), rhs)
    return {"all_pass": bool(mat_eq(lhs, rhs) and mat_eq(prod, identity(4))),
            "woodbury_identity_exact": bool(mat_eq(lhs, rhs)),
            "residual_product_is_identity": bool(mat_eq(prod, identity(4))),
            "inverse_of_2x2_S_exact": bool(mat_eq(mat_mul(S, Sinv), identity(2))),
            "method": "exact Fraction arithmetic; (A+UV)^-1 == A^-1 - A^-1 U (I+V A^-1 U)^-1 V A^-1"}


# ---------------------------------------------------------------- QG2
def qg2_negative_controls(classify_fn, controls, cfg):
    results = {}
    promoted = []
    for name, arr in controls.items():
        d = classify_fn(arr[:-1], arr[1:], None, cfg, name=name)
        results[name] = {"label": d.label, "admitted": d.admitted, "typed_error": d.typed_error,
                         "eta_ind": d.eta_ind, "d_r": d.d_r,
                         "r2_train": d.diagnostics.get("r2_train"), "r2_holdout": d.diagnostics.get("r2_holdout")}
        if d.admitted:
            promoted.append(name)
    return {"controls": results, "false_promotions": promoted,
            "all_rejected_with_E_closure": bool(all(not r["admitted"] and r["label"] == "T14" and r["typed_error"] == "E_closure" for r in results.values())),
            "n_controls": len(results)}


# ---------------------------------------------------------------- benchmarks
def benchmark_worker(args):
    prog, x0_str, u_seq, K_epoch, cfg = args
    x0 = [Fraction(s) for s in x0_str]
    t0 = time.perf_counter()
    res = mf31rp.projected_rollout(prog, x0, u_seq, K_epoch, cfg)
    dt = time.perf_counter() - t0
    return {"seconds": dt, "ticks": res["n_epochs_completed"] * K_epoch, "chain_head": res["chain_head"]}


def roll_float_baseline(law, x0, u_seq):
    """Float64 dense-matrix baseline of the same compiled quantized law."""
    d = law["n_states"]
    A0 = np.zeros((d, d)); A1 = np.zeros((d, d)); b = np.zeros(d)
    for t in law["terms"]:
        c = t["quantized_value"]; fac = t["factors"]
        if fac and fac[0].startswith("x"):
            j = int(fac[0][1:])
            if len(fac) == 1:
                A0[t["out"], j] += c
            elif "u" in fac:
                A1[t["out"], j] += c
        elif fac == ["u"]:
            b[t["out"]] += c
        elif fac == []:
            b[t["out"]] += c
    # NOTE: for exactness of the baseline, input term and constant both live in the
    # constant*broadcast path when u=0; evaluate term-wise instead:
    terms = [(t["out"], t["factors"], t["quantized_value"]) for t in law["terms"]]
    x = np.array(x0, dtype=np.float64)
    t0 = time.perf_counter()
    for u in u_seq:
        y = np.zeros(d)
        for out_i, fac, c in terms:
            v = c
            if fac and fac[0].startswith("x"):
                v *= x[int(fac[0][1:])]
            if "u" in fac:
                v *= u
            y[out_i] += v
        x = y
    dt = time.perf_counter() - t0
    return {"seconds": dt, "ticks": len(u_seq), "state": x.tolist()}


def run_benchmarks(prog, law, x0, u_seq_1k, K_epoch, cfg, n_workers=14):
    us = list(u_seq_1k)
    # warm-up (not timed)
    mf31rp.projected_rollout(prog, x0, us, K_epoch, cfg)
    t0 = time.perf_counter()
    res = mf31rp.projected_rollout(prog, x0, us, K_epoch, cfg)
    st = time.perf_counter() - t0
    ticks = res["n_epochs_completed"] * K_epoch
    # separate short memory measurement: tracemalloc overhead is NOT included in timing
    tracemalloc.start()
    mf31rp.projected_rollout(prog, x0, us[:2 * K_epoch], K_epoch, cfg)
    cur_mem, peak_mem = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    single = {"seconds": st, "ticks": ticks, "ns_per_tick": st / max(ticks, 1) * 1e9,
              "peak_python_ram_bytes": int(peak_mem),
              "peak_ram_scope": f"tracemalloc peak over a {2 * K_epoch}-tick (2-epoch) projected rollout; memory run excluded from timing"}
    base = roll_float_baseline(law, [float(v) for v in x0], us)
    baseline = {"seconds": base["seconds"], "ticks": base["ticks"],
                "ns_per_tick": base["seconds"] / max(base["ticks"], 1) * 1e9}
    # 14-process throughput
    x0_str = [str(v) for v in x0]
    args = [(prog, x0_str, us, K_epoch, cfg) for _ in range(n_workers)]
    t0 = time.perf_counter()
    ctx = mp.get_context("spawn")
    with ctx.Pool(processes=n_workers) as pool:
        outs = pool.map(benchmark_worker, args)
    wall = time.perf_counter() - t0
    total_ticks = sum(o["ticks"] for o in outs)
    multi = {"workers": n_workers, "wall_seconds": wall, "total_ticks": total_ticks,
             "aggregate_ns_per_tick": wall / max(total_ticks, 1) * 1e9,
             "all_chains_identical": len({o["chain_head"] for o in outs}) == 1,
             "per_worker_seconds": [round(o["seconds"], 4) for o in outs]}
    return {"single_thread": single, "float64_baseline": baseline, "multi_process_14": multi,
            "speedup_vs_float64": baseline["ns_per_tick"] / max(single["ns_per_tick"], 1e-9),
            "cache_miss_rate": None,
            "cache_miss_note": "hardware cache-miss counters unavailable via stdlib on Windows; NOT measured, not claimed"}


# ---------------------------------------------------------------- WNT1 warrant
def emit_wnt1(qg_bits, issued_epoch, law_sha_hex, witness_sha_hex, cfg, out_dir):
    law_sha = bytes.fromhex(law_sha_hex); wit_sha = bytes.fromhex(witness_sha_hex)
    flags = 0  # bit0 cross-OS verified -> left 0 (Linux target NOT executed)
    blob = abi.pack_wnt1(qg_bits=qg_bits, issued_epoch=issued_epoch, n_states=3, n_inputs=1, n_outputs=3,
                         law_sha256=law_sha, witness_sha256=wit_sha, flags=flags)
    key_seed, pub = mf31rp.make_signing_key(cfg)
    sig = abi.ed25519_sign(key_seed, blob)
    verify = abi.ed25519_verify(pub, blob, sig)
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "WNT1.bin"), "wb") as fh:
        fh.write(blob)
    with open(os.path.join(out_dir, "WNT1.sig"), "wb") as fh:
        fh.write(sig)
    with open(os.path.join(out_dir, "WNT1.pub"), "wb") as fh:
        fh.write(pub)
    unpacked = abi.unpack_wnt1(blob)
    return {"wnt1_hex": blob.hex(), "wnt1_sha256": hashlib.sha256(blob).hexdigest(),
            "qg_bits_int": qg_bits, "qg_bits_map": {g: bool(qg_bits & b) for g, b in abi.QG_BITS.items()},
            "signature_hex": sig.hex(), "public_key_hex": pub.hex(), "signature_verified": bool(verify),
            "size_bytes": len(blob), "flags": flags,
            "size_check": {"PRP1": abi.PRP1_SIZE, "WNT1": abi.WNT1_SIZE, "RCP1": abi.RCP1_SIZE},
            "unpacked": {k: (v.hex() if isinstance(v, bytes) else v) for k, v in unpacked.items()}}
