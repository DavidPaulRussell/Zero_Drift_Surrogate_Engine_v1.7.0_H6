"""B01 reference implementation tests (independent expectations where possible)."""
import hashlib
import json
import os
import sys
from fractions import Fraction

import pytest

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

CFG = json.load(open(os.path.join(ROOT, "config.json"), encoding="utf-8"))


def load_json(rel):
    return json.load(open(os.path.join(ROOT, rel), encoding="utf-8"))


# ---------------------------------------------------------------- ABI / crypto
def test_abi_sizes_and_roundtrip():
    assert (abi.PRP1_SIZE, abi.WNT1_SIZE, abi.RCP1_SIZE) == (80, 96, 96)
    p = abi.pack_prp1(n_states=3, n_inputs=1, n_outputs=3, epoch_K=50, tick_limit=8192, code_len=324,
                      stack_max=16, roles_max=16, scratch_max=32, rep_max=4, program_sha256=b"\x01" * 32)
    assert len(p) == 80 and abi.unpack_prp1(p)["magic"] == "PRP1"
    w = abi.pack_wnt1(qg_bits=14, issued_epoch=1000, n_states=3, n_inputs=1, n_outputs=3,
                      law_sha256=b"\x02" * 32, witness_sha256=b"\x03" * 32)
    assert len(w) == 96 and abi.unpack_wnt1(w)["qg_bits"] == 14
    r = abi.pack_rcp1(projection="Pi_2b0", epoch=1, epoch_K=50, state_dim=3,
                      state_sha256=b"\x04" * 32, chain_sha256=b"\x05" * 32, sig_tag=b"\x06" * 18)
    assert len(r) == 96 and abi.unpack_rcp1(r)["projection"] == "Pi_2b0"


def test_ed25519_rfc_vector_and_multiple_seeds():
    assert abi.selftest_rfc8032()["ok"] is True
    for i in range(12):
        seed = hashlib.sha256(f"b01-test-seed-{i}".encode()).digest()
        msg = f"checkpoint message {i}".encode() + os.urandom(0)
        pub = abi.ed25519_public_key(seed)
        sig = abi.ed25519_sign(seed, msg)
        assert abi.ed25519_verify(pub, msg, sig) is True
        assert abi.ed25519_verify(pub, msg + b"x", sig) is False
        assert len(sig) == 64 and len(pub) == 32


# ---------------------------------------------------------------- datasets / classifier
def test_dataset_manifest_verifies():
    man = load_json("benchmarks/manifest.json")
    v = DS.verify_manifest(ROOT, man)
    assert v["ok"] and v["checked"] >= 5
    assert len(man["controls_expected"]) == 4


def test_classifier_controls_and_fixtures():
    man = load_json("benchmarks/manifest.json")
    for name in man["controls_expected"]:
        arr = __import__("numpy").load(os.path.join(ROOT, "benchmarks", "datasets", f"control_{name.replace('control_', '', 1)}.npy"))
        d = CL.classify(arr[:-1], arr[1:], None, CFG)
        assert d.label == "T14" and not d.admitted and d.typed_error == "E_closure"
    fx = CL.build_class_fixtures(CFG)
    expect = {"fixture_T4_projection": "T4", "fixture_T10_markov": "T10",
              "fixture_T11_optimisation": "T11", "fixture_T14_quadratic": "T14"}
    for k, lab in expect.items():
        v = fx[k]
        d = CL.classify(v["z_curr"], v["z_next"], v["u"], CFG, optimisation_certificate=v.get("optimisation_certificate"))
        assert d.label == lab, (k, d.label)
    kb = fx["fixture_T11_bad_kkt"]
    d = CL.classify(kb["z_curr"], kb["z_next"], kb["u"], CFG, optimisation_certificate=kb["optimisation_certificate"])
    assert d.label != "T11" and d.diagnostics.get("kkt_claim_rejected") is True


def test_kkt_fixture_expected_values():
    import numpy as np
    Q = np.eye(2); A = np.array([[1.0, 1.0]]); b = np.array([1.0])
    c = np.array([[1.5, 1.2]])
    lam = ((c.sum(1) - 1) / 2)[:, None]
    xstar = c - lam * np.ones((1, 2))
    assert np.allclose(xstar, [[0.65, 0.35]])
    assert np.allclose(lam, [[0.85]])
    r = CL.kkt_precheck(Q, A, b, xstar, lam, c)
    assert r["ok"] and r["max_residual"] <= 1e-12
    r2 = CL.kkt_precheck(Q, A, b, xstar, lam + 0.75, c)
    assert not r2["ok"] and abs(r2["max_residual"] - 0.75) < 1e-9


# ---------------------------------------------------------------- crystallizer / artifacts
def test_crystallized_law_meets_gate2_and_ovpp_descent():
    p2 = load_json("validation/phase_2.json")
    c = p2["crystallization"]
    assert p2["gate2_pass"] is True
    assert c["pnrg1"]["bytes"] <= 4096 and c["pnrg1"]["typing"]["ok"]
    assert c["pnrg1"]["typing"]["dynamic_fallbacks"] == 0 and c["pnrg1"]["u_format_valid"]
    assert c["spectral_ok"] and c["spectral_radius_A0"] <= 1.0 + CFG["classifier"]["eta_stability"]
    assert c["ovpp"]["strict_descent"] is True and c["ovpp"]["accepted_steps"] >= 2
    law = load_json("artifacts/law_umf.json")
    terms = law["terms"]
    assert len(terms) == 24
    for t in terms:
        assert t["p"] != 0 and abs(t["p"]) <= 2 ** 31 - 1 and 0 <= t["b"] <= 30
        if t["b"] > 0:
            assert t["p"] % 2 != 0  # reduced dyadic
    prog = open(os.path.join(ROOT, "artifacts", "law.pnrg1"), "rb").read()
    assert len(prog) <= 4096
    dec = K.decode_pnrg1(prog)
    assert dec["n_terms"] == len(terms)


def test_quantize_fixture_values():
    q1 = CR.quantize_dyadic(0.5, rel_tol=2e-5, max_b=24)
    q2 = CR.quantize_dyadic(0.375, rel_tol=2e-5, max_b=24)
    q3 = CR.quantize_dyadic(0.046875, rel_tol=2e-5, max_b=24)
    assert (q1["p"], q1["b"]) == (1, 1)
    assert (q2["p"], q2["b"]) == (3, 3)
    assert (q3["p"], q3["b"]) == (3, 6)


def test_pnrg1_vm_matches_direct_law_evaluation():
    law = load_json("artifacts/law_umf.json")
    prog = open(os.path.join(ROOT, "artifacts", "law.pnrg1"), "rb").read()
    dec = K.decode_pnrg1(prog)
    x = [Fraction(3, 7), Fraction(-2, 5), Fraction(11, 13)]
    u = Fraction(-7, 9)
    got = K.run_pnrg1(prog, x, u, dec)
    want = [Fraction(0) for _ in range(3)]
    for t in law["terms"]:
        v = Fraction(t["p"], 1 << t["b"])
        for f in t["factors"]:
            v *= u if f == "u" else x[int(f[1:])]
        want[t["out"]] += v
    assert got == want


def test_pnrg1_fixture_term_eval():
    terms = [{"out": 0, "factors": ["x0"], "p": 3, "b": 3}, {"out": 0, "factors": ["u"], "p": 1, "b": 1}]
    prog = K.compile_pnrg1(terms, 1, 1, 1, epoch_K=1, tick_limit=10)
    assert len(prog) <= 4096
    assert K.run_pnrg1(prog, [Fraction(2)], Fraction(3)) == [Fraction(9, 4)]
    assert K.compile51_static_types(prog)["ok"] is True


def test_u_format_rejects_explicit_zero():
    terms = [{"out": 0, "factors": ["x0"], "p": 0, "b": 0}]
    assert K.validate_u_format(1, 1, 1, terms)["ok"] is False


# ---------------------------------------------------------------- projections / shadowing
def test_projection_rounding_bound():
    b0 = CFG["mf31rp"]["b0"]
    max_err = 2.0 ** (-(b0 + 1))
    for v in [Fraction(1, 3), Fraction(-7, 11), Fraction(12345, 777), Fraction(0)]:
        q, err = RP.project_state([v, Fraction(0), Fraction(1, 5)], "Pi_2b0", b0)[0], None
    qs, err = RP.project_state([Fraction(1, 3), Fraction(-7, 11), Fraction(1, 5)], "Pi_2b0", b0)
    for q, v in zip(qs, [Fraction(1, 3), Fraction(-7, 11), Fraction(1, 5)]):
        assert abs(Fraction(q) - v) <= Fraction(1, 1 << (b0 + 1))
    assert qs[0] == Fraction(349525, 1048576)


def test_shadowing_and_anomaly_results():
    p3 = load_json("validation/phase_3.json")
    sh = p3["shadowing_audit"]
    assert sh["strictly_below_ceiling"] is True
    assert sh["measured_max_divergence"] < sh["prop_5_1_ceiling"]
    assert sh["peak_bit_width_projected"] < CFG["mf31rp"]["K_safe_bit_ceiling"]
    assert abs(sh["delta_inf_bound"] - 2.0 ** -21) < 1e-18
    am = p3["anomaly_monitor"]
    assert am["melt"] is not None and am["pre_shift_false_alarms"] == 0
    assert am["within_2_epochs"] is True
    assert am["ticks_from_shift_to_melt"] <= 2 * p3["epoch_selection"]["chosen_K"]


def test_receipt_chain_and_journal(tmp_path):
    p = str(tmp_path / "j.jsonl")
    prog = open(os.path.join(ROOT, "artifacts", "law.pnrg1"), "rb").read()
    x0 = [RP.quantize_fraction(0.5, 20)[0], RP.quantize_fraction(-0.25, 20)[0], RP.quantize_fraction(0.125, 20)[0]]
    ro = RP.projected_rollout(prog, x0, [0.1] * 100, 50, CFG, journal_path=p)
    assert ro["signature_verified_all"] is True
    assert ro["journal"]["ok"] and ro["journal"]["records"] == 2
    assert all(len(bytes.fromhex(r["rcp1_hex"])) == 96 for r in ro["receipts"])


# ---------------------------------------------------------------- QG4 / hardening
def test_qg4_exact_witnesses():
    p = G.exact_penrose_witness()
    w = G.exact_woodbury_witness()
    assert p["all_pass"] is True and w["all_pass"] is True
    assert p["conditions"]["trace_equals_rank_2"] is True


def test_phase5_crash_suite_and_stress():
    p5 = load_json("validation/phase_5.json")
    assert p5["qjournal_crash_suite"]["all_pass"] is True
    assert p5["stress_ok"] is True
    assert p5["gate5"]["phase5_gate_pass"] is False  # C11/IPC/Linux blocked -> honestly open
    s = p5["stress_128_1e5"]
    assert s["n_states"] == 128 and s["ticks"] == 100000 and s["peak_bit_width"] < 4096
    assert abs(s["L_K_epoch"] - 0.95) <= 0.01


def test_warrant_bits_and_qg1_status():
    p4 = load_json("validation/phase_4.json")
    q1 = load_json("validation/qg1_replay.json")
    w = p4["wnt1"]
    assert w["size_bytes"] == 96 and w["signature_verified"] is True
    assert w["qg_bits_map"] == {"QG1": False, "QG2": True, "QG3": True, "QG4": True}
    assert q1["all_equal"] is True and q1["bit_exact_windows_3x"] is True
    assert q1["linux_target"] == "NOT_EXECUTED" and q1["qg1_gate_bit"] is False
    assert p4["gate4_pass"] is False and p4["gate4_status"].startswith("PARTIAL")
