"""Optional compiled/memoized affine-law evaluator and parity helpers.

This module is a Python reference-layer specialization of the exact 2-state Q31
affine law used by the B01/B02 reference core. `evaluate(x, u)` returns the same
((out0, out1), (rem0, rem1)) tuple shape as the generic evaluator.

Hardened revisions H1-H6 (1.2.0-1.7.0) validate term types/ranges strictly,
enforce a bounded non-negative cache size, validate strict integer inputs on
every evaluation call, eliminate dynamic `exec()` in favor of a pre-folded
pure-Python closure, and reject malformed fixture or benchmark input.
"""
from __future__ import annotations

import hashlib
import statistics
import struct
import time
from pathlib import Path

from .runner import _json_loads_strict

DEFAULT_TERMS = [
    (0, 0, 1610612736), (0, 1, 268435456), (0, 2, 134217728),
    (1, 0, -134217728), (1, 1, 1476395008), (1, 2, 67108864),
]
_INT32_MIN = -(1 << 31)
_INT32_MAX = (1 << 31) - 1
_MIN_ELAPSED = 1e-12


def _is_strict_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def _validate_terms(terms):
    """Validate terms as (out_idx, input_idx, int32 coefficient).

    A None or empty term list preserves the reference-core behavior of falling
    back to DEFAULT_TERMS. Other malformed values raise ValueError.
    """
    if terms is None:
        return list(DEFAULT_TERMS)
    if not isinstance(terms, (list, tuple)):
        raise ValueError("terms must be a list or tuple")
    if len(terms) == 0:
        return list(DEFAULT_TERMS)
    out = []
    for t in terms:
        if not isinstance(t, (list, tuple)) or len(t) != 3:
            raise ValueError("each affine term must be (out_index, input_index, coefficient)")
        o, i, c = t
        if not (_is_strict_int(o) and _is_strict_int(i) and _is_strict_int(c)):
            raise ValueError(f"affine term components must be strict integers: {t!r}")
        if o not in (0, 1) or i not in (0, 1, 2):
            raise ValueError(f"affine term index out of range: {t!r}")
        if c < _INT32_MIN or c > _INT32_MAX:
            raise ValueError(f"affine coefficient outside signed 32-bit range: {t!r}")
        out.append((o, i, c))
    return out


def _validate_eval_inputs(x, u):
    if not isinstance(x, (list, tuple)) or len(x) != 2:
        raise ValueError("x must be a 2-element sequence of strict integers")
    x0, x1 = x[0], x[1]
    if not (_is_strict_int(x0) and _is_strict_int(x1) and _is_strict_int(u)):
        raise ValueError("x elements and u must be strict integers (not bool/float)")
    return x0, x1, u


def _law_bytes(terms):
    body = b"".join(struct.pack("<BBi", o, i, c) for o, i, c in terms)
    hdr = struct.pack("<8sHHHH", b"PNRG1\x00\x00\x00", 1, 2, 1, len(terms))
    return hdr + body


def compile_source(terms):
    """Return deterministic straight-line Python source for the affine evaluator."""
    checked = _validate_terms(terms)
    vars_ = ("x0", "x1", "u")
    lines = ["def eval_compiled(x0, x1, u):"]
    for oi in range(2):
        pieces = []
        for (o, i, c) in checked:
            if o != oi:
                continue
            v = vars_[i] if i < 3 else "u"
            pieces.append(f"({c})*{v}")
        expr = " + ".join(pieces) if pieces else "0"
        lines.append(f"    a{oi} = {expr}")
        lines.append(f"    q{oi} = a{oi} >> 31")
        lines.append(f"    r{oi} = a{oi} - (q{oi} << 31)")
    lines.append("    return (q0, q1), (r0, r1)")
    return "\n".join(lines) + "\n"


def _make_fast_eval(checked):
    """Build a zero-exec pure-Python specialized closure from validated terms."""
    coeffs = [[0, 0, 0], [0, 0, 0]]
    for o, i, c in checked:
        coeffs[o][i] += c
    c00, c01, c02 = coeffs[0]
    c10, c11, c12 = coeffs[1]

    def eval_compiled(x0, x1, u):
        a0 = c00 * x0 + c01 * x1 + c02 * u
        q0 = a0 >> 31
        r0 = a0 - (q0 << 31)
        a1 = c10 * x0 + c11 * x1 + c12 * u
        q1 = a1 >> 31
        r1 = a1 - (q1 << 31)
        return (q0, q1), (r0, r1)

    return eval_compiled


class GenericAffineLaw:
    """Reference generic term-loop evaluator (equivalent to core.AffineLaw)."""

    def __init__(self, terms=None):
        self.terms = _validate_terms(terms)

    def to_bytes(self):
        return _law_bytes(self.terms)

    def sha(self):
        return hashlib.sha256(self.to_bytes()).digest()

    def sha_hex(self):
        return self.sha().hex()

    def evaluate(self, x, u):
        x0, x1, u_val = _validate_eval_inputs(x, u)
        out = []
        rem = []
        xs = (x0, x1)
        for oi in range(2):
            acc = 0
            for (o, i, c) in self.terms:
                if o == oi:
                    acc += c * (xs[i] if i < 2 else u_val)
            q = acc >> 31
            out.append(q)
            rem.append(acc - q * (1 << 31))
        return tuple(out), tuple(rem)


class CompiledAffineLaw:
    """Straight-line specialized evaluator with a bounded memo cache.

    The cache is optional (`max_cache=0` disables it). Evaluation uses a
    pre-folded pure-Python closure derived strictly from validated integer
    terms with zero dynamic code execution.
    """

    def __init__(self, terms=None, max_cache=65536):
        self.terms = _validate_terms(terms)
        if not _is_strict_int(max_cache) or max_cache < 0:
            raise ValueError("max_cache must be a non-negative strict integer")
        self.max_cache = max_cache
        self.source = compile_source(self.terms)
        self._fn = _make_fast_eval(self.terms)
        self._cache = {}
        self._hits = 0
        self._misses = 0

    def to_bytes(self):
        return _law_bytes(self.terms)

    def sha(self):
        return hashlib.sha256(self.to_bytes()).digest()

    def sha_hex(self):
        return self.sha().hex()

    def evaluate(self, x, u):
        x0, x1, u_val = _validate_eval_inputs(x, u)
        if self.max_cache:
            key = (x0, x1, u_val)
            try:
                val = self._cache[key]
                self._hits += 1
                return val
            except KeyError:
                pass
        val = self._fn(x0, x1, u_val)
        if self.max_cache:
            if len(self._cache) >= self.max_cache:
                self._cache.clear()
            self._cache[key] = val
        self._misses += 1
        return val

    def evaluate_uncached(self, x, u):
        x0, x1, u_val = _validate_eval_inputs(x, u)
        return self._fn(x0, x1, u_val)

    def clear_cache(self):
        self._cache.clear()
        self._hits = 0
        self._misses = 0

    def cache_info(self):
        return {"size": len(self._cache), "hits": self._hits, "misses": self._misses,
                "max_cache": self.max_cache}


def evaluate_baseline(x, u, terms=None):
    """One-shot generic evaluation with the same interface as CompiledAffineLaw."""
    return GenericAffineLaw(terms).evaluate(x, u)


def boundary_vectors():
    return [
        (0, 0, 0),
        (1, -1, 0),
        (-1, 1, 0),
        (2**31 - 1, -(2**31), 2**31 - 1),
        (-(2**31), 2**31 - 1, 0),
        (1610612736, -134217728, 268435456),
        (123456789, -987654321, 42),
        (-1, -1, 2**31 - 1),
        (2**30, -(2**30), 2**30),
        (0, 2**31 - 1, -(2**31)),
    ]


def fixture_vectors(build_root):
    """Return (vectors, expected_outputs, source) for this build's fixtures.

    Affine-format fixtures (B03-B41, MSA-MSE) use their real input/u records.
    B01/B02 fixture schemas are not affine records; deterministic vectors are
    derived from the fixture bytes, as documented in the upgrade report.
    """
    root = Path(build_root)
    fixture_path = root / "fixtures" / "expected.jsonl"
    raw = fixture_path.read_bytes()
    lines = [_json_loads_strict(x) for x in raw.decode("utf-8").splitlines() if x.strip()]
    if not lines:
        raise ValueError("fixture file has no records")
    if all(
        isinstance(r, dict)
        and isinstance(r.get("input"), list)
        and len(r["input"]) == 2
        and all(_is_strict_int(v) for v in r["input"])
        and _is_strict_int(r.get("u"))
        and isinstance(r.get("expected_output"), list)
        and len(r["expected_output"]) == 2
        and all(_is_strict_int(v) for v in r["expected_output"])
        for r in lines
    ):
        vecs = [(r["input"][0], r["input"][1], r["u"]) for r in lines]
        expected = [tuple(r["expected_output"]) for r in lines]
        return vecs, expected, "build_fixture_affine_records"
    digest = hashlib.sha256(raw).digest()
    vecs = []
    for i in range(20):
        d = hashlib.sha256(digest + bytes([i])).digest()
        x0 = int.from_bytes(d[0:4], "little", signed=True)
        x1 = int.from_bytes(d[4:8], "little", signed=True)
        u = int.from_bytes(d[8:12], "little") & 0x7FFFFFFF
        vecs.append((x0, x1, u))
    generic = GenericAffineLaw()
    expected = [generic.evaluate((v[0], v[1]), v[2])[0] for v in vecs]
    return vecs, expected, "fixture_digest_derived_vectors"


def _median_eval(fn, vectors, n, trials, warm=200):
    for i in range(warm):
        v = vectors[i % len(vectors)]
        fn((v[0], v[1]), v[2])
    times = []
    for _ in range(trials):
        t0 = time.perf_counter()
        for i in range(n):
            v = vectors[i % len(vectors)]
            fn((v[0], v[1]), v[2])
        times.append(time.perf_counter() - t0)
    return statistics.median(times), times


def benchmark(vectors=None, n=30000, trials=3):
    """Host-local benchmark of generic vs compiled vs memoized evaluators."""
    vecs = list(vectors or [])
    if not vecs:
        raise ValueError("vectors are required (use fixture_vectors(build_root))")
    if any(
        not isinstance(v, (list, tuple))
        or len(v) != 3
        or not all(_is_strict_int(c) for c in v)
        for v in vecs
    ):
        raise ValueError("each benchmark vector must be a 3-tuple of strict integers (x0, x1, u)")
    if not _is_strict_int(n) or n <= 0 or not _is_strict_int(trials) or trials <= 0:
        raise ValueError("n and trials must be positive integers")
    generic = GenericAffineLaw()
    compiled = CompiledAffineLaw()
    # Verify parity first.
    for v in vecs:
        x, u = (v[0], v[1]), v[2]
        base = generic.evaluate(x, u)
        if compiled.evaluate(x, u) != base:
            raise AssertionError(f"compiled parity failure on {v}")
    compiled.clear_cache()
    base_med, base_runs = _median_eval(generic.evaluate, vecs, n, trials)
    comp_med, comp_runs = _median_eval(compiled.evaluate_uncached, vecs, n, trials)
    compiled.clear_cache()
    cache_med, cache_runs = _median_eval(compiled.evaluate, vecs, n, trials)
    base_safe = max(base_med, _MIN_ELAPSED)
    comp_safe = max(comp_med, _MIN_ELAPSED)
    cache_safe = max(cache_med, _MIN_ELAPSED)
    return {
        "vectors": len(vecs),
        "evaluations_per_trial": n,
        "trials": trials,
        "bit_exact_parity": True,
        "baseline_seconds_median": round(base_med, 6),
        "compiled_seconds_median": round(comp_med, 6),
        "cached_seconds_median": round(cache_med, 6),
        "baseline_qps": round(n / base_safe, 1),
        "compiled_qps": round(n / comp_safe, 1),
        "cached_qps": round(n / cache_safe, 1),
        "speedup_compiled_vs_baseline": round(base_safe / comp_safe, 3),
        "speedup_cached_vs_baseline": round(base_safe / cache_safe, 3),
        "memo_cache_entries": compiled.cache_info()["size"],
        "baseline_runs_seconds": [round(x, 6) for x in base_runs],
        "compiled_runs_seconds": [round(x, 6) for x in comp_runs],
        "cached_runs_seconds": [round(x, 6) for x in cache_runs],
    }
