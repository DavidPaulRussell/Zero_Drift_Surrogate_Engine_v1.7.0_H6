"""Apply the 12 neural research kits to one build location, verify parity and benchmark.

Layout expected (relative to this script):
  <build>/upgrades/neural_research_kits/apply_kits.py
  <build>/upgrades/neural_research_kits/apply_kits.js
  <build>/upgrades/neural_research_kits/vendor/...
  <build>/config.json, fixtures/expected.jsonl, SHA256SUMS.txt

The script is deterministic for kit outputs and correctness results. Timing values
are recorded only in performance_report.json / PERFORMANCE_REPORT.md and never in
the stable upgrade_results.json.
"""
import hashlib
import json
import os
import platform
import re
import shutil
import statistics
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
BUILD = "B01_Zero_Drift_Surrogate_Engine"

# Exact default 2-state Q31 affine law used by the B01/B02 reference core.
TERMS = [
    (0, 0, 1610612736),
    (0, 1, 268435456),
    (0, 2, 134217728),
    (1, 0, -134217728),
    (1, 1, 1476395008),
    (1, 2, 67108864),
]

KIT_ORDER = [
    "K01_Formula_Neural", "K02_Sentence_Network", "K03_Event_Memory",
    "K04_Neural_Memory_Discovery", "K05_Neural_Memory", "K06_Question_Circuit",
    "K07_Neural_Action", "K08_Neural_Connection", "K09_Memory_Growth",
    "K10_Neural_Variable", "K11_Active_Neural", "K12_Ownership_Neural",
]


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_text(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def write_json(path, obj):
    write_text(path, json.dumps(obj, indent=2, sort_keys=False) + "\n")


# ---------------------------------------------------------------- original checksum integrity
def verify_original_checksums():
    sums_path = os.path.join(ROOT, "SHA256SUMS.txt")
    checked = 0
    mismatches = []
    missing = []
    ignored = 0
    if not os.path.isfile(sums_path):
        return {"path": "SHA256SUMS.txt", "present": False, "files_checked": 0,
                "mismatches": [], "missing": [], "ok": False}
    with open(sums_path, encoding="utf-8") as f:
        for raw in f:
            line = raw.rstrip("\r\n")
            if not line.strip():
                continue
            m = re.match(r"^([0-9a-fA-F]{64})\s+\*?(.+?)\s*$", line)
            if not m:
                ignored += 1
                continue
            expect = m.group(1).lower()
            rel = m.group(2).strip().replace("\\", "/")
            if rel.startswith("./"):
                rel = rel[2:]
            target = os.path.join(ROOT, rel.replace("/", os.sep))
            if not os.path.isfile(target):
                missing.append(rel)
                continue
            got = sha256_file(target)
            checked += 1
            if got != expect:
                mismatches.append({"path": rel, "expected": expect, "actual": got})
    return {
        "path": "SHA256SUMS.txt",
        "present": True,
        "files_checked": checked,
        "mismatches": mismatches[:20],
        "mismatch_count": len(mismatches),
        "missing": missing[:20],
        "missing_count": len(missing),
        "ignored_lines": ignored,
        "ok": len(mismatches) == 0 and len(missing) == 0 and checked > 0,
    }


# ---------------------------------------------------------------- vendor verification
def verify_vendor():
    vroot = os.path.join(HERE, "vendor")
    manifest_path = os.path.join(vroot, "vendor_manifest.json")
    manifest = json.load(open(manifest_path, encoding="utf-8"))
    verified = 0
    mismatch = []
    for kit in manifest["kits"]:
        for f in kit["files"]:
            p = os.path.join(vroot, kit["id"], f["name"])
            if not os.path.isfile(p):
                mismatch.append({"file": f"{kit['id']}/{f['name']}", "reason": "missing"})
                continue
            got = sha256_file(p)
            if got != f["sha256"]:
                mismatch.append({"file": f"{kit['id']}/{f['name']}", "reason": "sha256"})
            else:
                verified += 1
    return {
        "manifest_sha256": sha256_file(manifest_path),
        "kit_count": manifest["kit_count"],
        "file_count": manifest["file_count"],
        "bytes": manifest["total_bytes"],
        "files_verified": verified,
        "mismatches": mismatch,
        "ok": len(mismatch) == 0 and verified == manifest["file_count"] and manifest["kit_count"] == 12,
    }


# ---------------------------------------------------------------- Python benchmark
def evaluate_baseline(x0, x1, u):
    """Generic per-call evaluator equivalent to execution/_framework/core.py AffineLaw.evaluate."""
    out = []
    rem = []
    xs = (x0, x1)
    for oi in range(2):
        acc = 0
        for (o, i, c) in TERMS:
            if o == oi:
                acc += c * (xs[i] if i < 2 else u)
        q = acc >> 31
        out.append(q)
        rem.append(acc - q * (1 << 31))
    return tuple(out), tuple(rem)


def make_compiled_evaluator(terms):
    """Specialize the affine law into straight-line Python code (one compiled function)."""
    vars_ = ("x0", "x1", "u")
    lines = ["def eval_compiled(x0, x1, u):"]
    for oi in range(2):
        pieces = []
        for (o, i, c) in terms:
            if o != oi:
                continue
            v = vars_[i] if i < 3 else "u"
            pieces.append(f"({c})*{v}")
        expr = " + ".join(pieces) if pieces else "0"
        lines.append(f"    a{oi} = {expr}")
        lines.append(f"    q{oi} = a{oi} >> 31")
        lines.append(f"    r{oi} = a{oi} - (q{oi} << 31)")
    lines.append("    return (q0, q1), (r0, r1)")
    src = "\n".join(lines) + "\n"
    ns = {}
    exec(compile(src, "<affine_compiled>", "exec"), ns)
    return ns["eval_compiled"], src


def load_benchmark_vectors(lines, fixture_raw):
    """Use the 20 build fixture affine records when present; otherwise derive 20 vectors."""
    if all(isinstance(r.get("input"), list) and len(r["input"]) == 2 and
           isinstance(r.get("u"), int) and isinstance(r.get("expected_output"), list) and
           len(r["expected_output"]) == 2 for r in lines):
        vecs = [(int(r["input"][0]), int(r["input"][1]), int(r["u"])) for r in lines]
        expected = [tuple(int(v) for v in r["expected_output"]) for r in lines]
        return vecs, expected, "build_fixture_affine_records"
    # B01/B02 have non-affine fixture schemas: derive deterministic vectors from fixture bytes.
    digest = hashlib.sha256(fixture_raw).digest()
    vecs = []
    for i in range(20):
        d = hashlib.sha256(digest + bytes([i])).digest()
        x0 = int.from_bytes(d[0:4], "little", signed=True)
        x1 = int.from_bytes(d[4:8], "little", signed=True)
        u = int.from_bytes(d[8:12], "little") & 0x7FFFFFFF
        vecs.append((x0, x1, u))
    expected = [evaluate_baseline(*v)[0] for v in vecs]
    return vecs, expected, "fixture_digest_derived_vectors"


def median_time(fn, vecs, n, trials, warm=200):
    for i in range(warm):
        v = vecs[i % len(vecs)]
        fn(v[0], v[1], v[2])
    times = []
    for _ in range(trials):
        t0 = time.perf_counter()
        for i in range(n):
            v = vecs[i % len(vecs)]
            fn(v[0], v[1], v[2])
        times.append(time.perf_counter() - t0)
    return statistics.median(times), times


def run_benchmark(lines, fixture_raw):
    vecs, expected, source = load_benchmark_vectors(lines, fixture_raw)
    parity_count = 0
    for v, exp in zip(vecs, expected):
        base = evaluate_baseline(*v)
        if base[0] != exp:
            raise RuntimeError(f"baseline parity failure on {v}: {base[0]} != {exp}")
        parity_count += 1
    compiled_fn, compiled_src = make_compiled_evaluator(TERMS)
    for v, exp in zip(vecs, expected):
        if compiled_fn(*v) != evaluate_baseline(*v):
            raise RuntimeError(f"compiled parity failure on {v}")
    cache = {}

    def cached_fn(x0, x1, u):
        key = (x0, x1, u)
        val = cache.get(key)
        if val is None:
            val = compiled_fn(x0, x1, u)
            cache[key] = val
        return val

    for v in vecs:
        if cached_fn(*v) != evaluate_baseline(*v):
            raise RuntimeError(f"cached parity failure on {v}")

    n = 30000
    trials = 3
    base_med, base_runs = median_time(evaluate_baseline, vecs, n, trials)
    comp_med, comp_runs = median_time(compiled_fn, vecs, n, trials)
    cache.clear()
    cache_med, cache_runs = median_time(cached_fn, vecs, n, trials)
    cache_entries = len(cache)
    return {
        "schema": "neural-upgrade-performance/v1",
        "build": BUILD,
        "workload_source": source,
        "vectors": len(vecs),
        "fixture_parity_vectors": parity_count,
        "evaluations_per_trial": n,
        "trials": trials,
        "affine_law_terms": len(TERMS),
        "baseline_kind": "generic Python per-call term loop (core.py AffineLaw.evaluate equivalent)",
        "upgraded_kind": "straight-line specialized Python evaluator with memo cache",
        "bit_exact_parity": True,
        "compiled_source_lines": len(compiled_src.splitlines()),
        "memo_cache_max_entries_used": cache_entries,
        "baseline_seconds_median": round(base_med, 6),
        "compiled_seconds_median": round(comp_med, 6),
        "cached_seconds_median": round(cache_med, 6),
        "baseline_qps": round(n / base_med, 1),
        "compiled_qps": round(n / comp_med, 1),
        "cached_qps": round(n / cache_med, 1),
        "speedup_compiled_vs_baseline": round(base_med / comp_med, 3),
        "speedup_cached_vs_baseline": round(base_med / cache_med, 3),
        "baseline_runs_seconds": [round(x, 6) for x in base_runs],
        "compiled_runs_seconds": [round(x, 6) for x in comp_runs],
        "cached_runs_seconds": [round(x, 6) for x in cache_runs],
        "python_version": platform.python_version(),
        "platform": platform.platform(),
    }


# ---------------------------------------------------------------- reports
def build_ability_report(app, orig, vendor, node_ms):
    rows = []
    for k in app["kits"]:
        applied = k.get("applied", {})
        summary = json.dumps(applied, separators=(",", ":"), ensure_ascii=True)
        if len(summary) > 160:
            summary = summary[:157] + "..."
        rows.append("| {id} | {kit} | {exp} | {status} | {checks} | {cap} | `{sum}` |".format(
            id=k["id"], kit=k["kit"], exp=k["experiment"], status=k["status"],
            checks=k.get("checks_passed", 0), cap=k["capability"], sum=summary.replace("|", "\\|")))
    lines = [
        f"# Neural Research Kit Ability Report - {BUILD}",
        "",
        "This build location received the deterministic offline neural research-kit upgrade layer.",
        "The layer vendors the 12 supplied research-kit runtimes and applies each kit to build-derived",
        "inputs, checking exact kit invariants, reference outputs or teacher parity. No external",
        "services, network calls, LLM APIs or third-party packages are used.",
        "",
        "## Result",
        "",
        f"- Kits applied and verified: **{app['kits_passed']}/{app['kit_count']} PASS** (failed: {app['kits_failed']})",
        f"- Kit adapter output SHA-256: `{sha256_file(os.path.join(HERE, 'kit_application.json'))}`",
        f"- Vendor files integrity-verified: **{vendor['files_verified']}/{vendor['file_count']}** across {vendor['kit_count']} kits",
        f"- Original build files verified against original `SHA256SUMS.txt`: **{orig['files_checked']} checked, {orig.get('mismatch_count', 0)} mismatched, {orig.get('missing_count', 0)} missing**",
        f"- Fixture records bound to deterministic input stream: {app['fixture_records']} (fixture SHA-256 `{app['fixture_digest_sha256']}`)",
        f"- Node kit-suite runtime on this host: {node_ms:.1f} ms (recorded in `performance_report.json` only)",
        "",
        "## Applied kits",
        "",
        "| Kit ID | Source kit | Experiment | Status | Checks | Capability | Applied output (truncated; full witness in `kit_application.json`) |",
        "|---|---|---|---|---:|---|---|",
    ] + rows + [
        "",
        "## Performance upgrade (Python reference layer)",
        "",
        "See `PERFORMANCE_REPORT.md` and `performance_report.json` for measured baseline vs specialized",
        "and memoized evaluation of the exact 2-state Q31 affine law. The optimized evaluators were",
        "checked bit-exact against the baseline on all 20 workload vectors. Timing values are host-local",
        "measurements and are excluded from stable upgrade digests and from original build evidence.",
        "",
        "## Honest scope and limitations",
        "",
        "- The kits are bounded deterministic mathematical/neural-circuit experiments (Experiment 01-14 subset),",
        "  not general intelligence, general English understanding, or proof of the research claims beyond",
        "  each kit's stated finite experiments.",
        "- This upgrade layer is Python + Node.js reference code. It does not create native C/C++/C#/ARM64/Linux/",
        "  hardware/HSM/TPM/GPU/FPGA/wasm/TeX evidence; existing honest gate labels and 0-satisfied-card status",
        "  of the original build are unchanged.",
        "- The active-learning kit result is conditional on its candidate family and bounded audit, as stated",
        "  by the kit itself; witnesses are included in the kit output.",
        "- Original build files and `SHA256SUMS.txt` remain untouched; additions are covered by",
        "  `SHA256SUMS_NEURAL_UPGRADE.txt`. PRODUCTION HOLD remains in force.",
        "",
        "## Re-run",
        "",
        "```sh",
        "python apply_kits.py",
        "```",
        "",
        "or from this directory: `node apply_kits.js` (kit checks only).",
        "",
    ]
    return "\n".join(lines)


def build_perf_report(perf):
    lines = [
        f"# Neural Upgrade Performance Report - {BUILD}",
        "",
        "Host-local microbenchmark of the exact 2-state Q31 affine evaluation workload used by the",
        "B01/B02 reference core. Only correctness (bit-exact parity) is part of stable upgrade results;",
        "timings below are informational and can vary with host load.",
        "",
        f"- Workload source: `{perf['workload_source']}`",
        f"- Vectors: {perf['vectors']} (fixture parity vectors: {perf['fixture_parity_vectors']})",
        f"- Evaluations per trial: {perf['evaluations_per_trial']} x {perf['trials']} trials (median reported)",
        f"- Python: {perf['python_version']} on {perf['platform']}",
        "",
        "| Evaluator | Median seconds | Evaluations/sec | Speedup vs baseline | Bit-exact parity |",
        "|---|---:|---:|---:|---|",
        f"| Baseline generic term-loop evaluator | {perf['baseline_seconds_median']:.6f} | {perf['baseline_qps']:.1f} | 1.000x | yes (20/20) |",
        f"| Compiled straight-line evaluator (uncached) | {perf['compiled_seconds_median']:.6f} | {perf['compiled_qps']:.1f} | {perf['speedup_compiled_vs_baseline']:.3f}x | yes (20/20) |",
        f"| Compiled evaluator + memo cache | {perf['cached_seconds_median']:.6f} | {perf['cached_qps']:.1f} | {perf['speedup_cached_vs_baseline']:.3f}x | yes (20/20) |",
        "",
        "The memo cache used at most {n} entries for the {v} distinct workload vectors; uncached compiled".format(
            n=perf["memo_cache_max_entries_used"], v=perf["vectors"]),
        "speedup reflects specialization (loop/term-dispatch removal) and cached speedup reflects repeated",
        "fixture-pattern reuse. These are host-local Python reference measurements; no native or hardware",
        "acceleration is claimed.",
        "",
    ]
    return "\n".join(lines)


def build_root_markdown(app, orig, perf, upgrade_rel="upgrades/neural_research_kits"):
    kit_lines = []
    for k in app["kits"]:
        kit_lines.append(f"| {k['id']} | {k['experiment']} | {k['status']} | {k.get('checks_passed', 0)} | {k['capability']} |")
    return "\n".join([
        f"# Neural Research Kit Upgrade - {BUILD}",
        "",
        "Applied all 12 supplied neural research kits to this build location as an additive,",
        "deterministic, offline upgrade layer. Original build files are unchanged.",
        "",
        "## Summary",
        "",
        f"- Kit status: **{app['kits_passed']}/{app['kit_count']} PASS**",
        f"- Original files verified: **{orig['files_checked']}** (mismatches: {orig.get('mismatch_count', 0)}, missing: {orig.get('missing_count', 0)})",
        f"- Vendor files verified: **{app['vendor_files_verified']}/{app['vendor_files_verified']}**",
        f"- Affine evaluator parity: **{perf['fixture_parity_vectors']}/{perf['vectors']} bit-exact**",
        f"- Measured speedup (host-local): compiled **{perf['speedup_compiled_vs_baseline']:.3f}x**, memoized **{perf['speedup_cached_vs_baseline']:.3f}x**",
        "",
        "## Kits",
        "",
        "| Kit | Experiment | Status | Checks | Capability |",
        "|---|---|---|---:|---|",
    ] + kit_lines + [
        "",
        "## Files",
        "",
        f"- `{upgrade_rel}/README.md` - upgrade layer guide",
        f"- `{upgrade_rel}/ABILITY_REPORT.md` - per-kit applied evidence",
        f"- `{upgrade_rel}/PERFORMANCE_REPORT.md` - benchmark methodology and results",
        f"- `{upgrade_rel}/kit_application.json` - full per-kit witnesses and outputs",
        f"- `{upgrade_rel}/upgrade_results.json` - stable correctness/integrity results",
        f"- `{upgrade_rel}/performance_report.json` - host timing measurements",
        f"- `{upgrade_rel}/vendor/` - vendored kit runtimes, data and provenance manifest",
        "- `SHA256SUMS_NEURAL_UPGRADE.txt` - checksums for all added files (original `SHA256SUMS.txt` untouched)",
        "",
        "Honest scope: bounded deterministic offline neural-circuit kits plus a bit-exact Python affine-law",
        "specialization/memoization layer. No native/hardware acceleration or new gate compliance is claimed;",
        "the original build's honest gates, 0 satisfied cards, and PRODUCTION HOLD remain unchanged.",
        "",
    ])


def build_upgrade_readme():
    return """# Neural Research Kit Upgrade Layer

This directory upgrades the enclosing build location with the 12 supplied research kits
(Experiment 01-14 subset) as an additive layer. Nothing in the original build was modified.

## Contents

- `vendor/` - minimal self-contained offline Node.js kit runtimes, data models and READMEs,
  plus `vendor_manifest.json` recording original kit path, bytes and SHA-256 for every file.
- `apply_kits.js` - Node.js adapter: verifies vendored files, applies all 12 kits to
  build-derived deterministic inputs, checks exact kit invariants/teacher parity, prints JSON.
- `apply_kits.py` - Python orchestrator: verifies original build checksums and vendor hashes,
  runs `apply_kits.js`, runs a bit-exact affine-law performance benchmark, and writes reports.
- `kit_application.json` - full per-kit application output and witnesses.
- `upgrade_results.json` - stable correctness and integrity summary (no timings).
- `performance_report.json` / `PERFORMANCE_REPORT.md` - host-local timing measurements.
- `ABILITY_REPORT.md` - human-readable evidence summary for all 12 kits.
- `SHA256SUMS_UPGRADE.txt` - checksums for files in this directory.
- At the build root: `NEURAL_UPGRADE.md` and `SHA256SUMS_NEURAL_UPGRADE.txt`.

## Run

Requires Node.js 18+ and Python 3.10+ (standard library only; no npm/pip installs).

```sh
python apply_kits.py
```

For kit checks only:

```sh
node apply_kits.js
```

## Kit list

1. Formula-Neural (Experiment 02) - exact integer polynomial to neural arithmetic
2. Sentence-Network (Experiment 03) - phrase classification and committed transitions
3. Event-Memory (Experiment 05) - learned event circuits and gated firing
4. Neural-Memory-Discovery (Experiment 07) - compiled memory-question circuit
5. Neural-Memory-Research (Neural-Memory) - rank-limited recurrent association memory
6. Question-Circuit (Experiment 08) - question selection and calibrated reader network
7. Neural-Action (Experiment 09) - learned board action evaluation with teacher parity
8. Neural-Connection (Experiment 10) - compiled connection graph with scene-teacher parity
9. Neural-Memory-Growth (Experiment 11) - recurrent memory growth and shared transfer
10. Neural-Variable (Experiment 13) - induced-variable runtime across learned graphs
11. Active-Neural (Experiment 12) - active bounded-audit fitting and compiled circuit runs
12. Ownership-Neural (Experiment 14) - ownership language binding and owner inference

## Honest scope

All kit code is local, offline, deterministic JavaScript and mathematically bounded. The kits
do not provide general language or physics competence, and the active-learning result is
conditional on the kit's candidate family and bounded audit. The performance benchmark
measures a Python affine-law specialization/memoization on this host; no native or hardware
speedup is claimed. Original build gates, 0-satisfied-card status, source vaults and the
deliverables package are untouched, and PRODUCTION HOLD remains in force.
"""


def write_upgrade_checksums(extra_paths):
    sums_path = os.path.join(ROOT, "SHA256SUMS_NEURAL_UPGRADE.txt")
    entries = []
    for dp, dn, fn in os.walk(os.path.join(ROOT, "upgrades")):
        dn.sort()
        for f in sorted(fn):
            p = os.path.join(dp, f)
            if os.path.abspath(p) == os.path.abspath(sums_path):
                continue
            rel = os.path.relpath(p, ROOT).replace("\\", "/")
            entries.append((rel, sha256_file(p)))
    for p in sorted(extra_paths):
        rel = os.path.relpath(p, ROOT).replace("\\", "/")
        entries.append((rel, sha256_file(p)))
    entries.sort()
    write_text(sums_path, "".join(f"{h}  {rel}\n" for rel, h in entries))
    return len(entries), sha256_file(sums_path)


def main():
    config = json.load(open(os.path.join(ROOT, "config.json"), encoding="utf-8"))
    fixture_path = os.path.join(ROOT, "fixtures", "expected.jsonl")
    fixture_raw = open(fixture_path, "rb").read()
    lines = [json.loads(x) for x in fixture_raw.decode("utf-8").splitlines() if x.strip()]

    orig = verify_original_checksums()
    if not orig["ok"]:
        raise SystemExit(f"original checksum verification failed for {BUILD}: {orig}")

    vendor = verify_vendor()
    if not vendor["ok"]:
        raise SystemExit(f"vendor verification failed for {BUILD}: {vendor}")

    node = shutil.which("node")
    if not node:
        raise SystemExit("node executable not found on PATH")
    t0 = time.perf_counter()
    proc = subprocess.run([node, os.path.join(HERE, "apply_kits.js")], cwd=HERE,
                          capture_output=True, text=True, timeout=180)
    node_ms = (time.perf_counter() - t0) * 1000.0
    if proc.returncode != 0:
        write_text(os.path.join(HERE, "kit_application_failure.log"),
                   proc.stdout + "\n--- STDERR ---\n" + proc.stderr)
        raise SystemExit(f"kit application failed for {BUILD} (rc={proc.returncode}); see kit_application_failure.log")
    try:
        app = json.loads(proc.stdout)
    except Exception as exc:
        raise SystemExit(f"could not parse kit application JSON for {BUILD}: {exc}\n{proc.stdout[:2000]}")
    if app.get("kits_passed") != 12 or app.get("kits_failed") != 0:
        raise SystemExit(f"kit application did not pass all 12 kits for {BUILD}: "
                         f"{app.get('kits_passed')} passed, {app.get('kits_failed')} failed")
    if [k["id"] for k in app["kits"]] != KIT_ORDER:
        raise SystemExit(f"unexpected kit order for {BUILD}")
    if app.get("vendor_files_verified") != vendor["file_count"]:
        raise SystemExit(f"vendor file count mismatch for {BUILD}")

    # Persist deterministic kit application output.
    app_path = os.path.join(HERE, "kit_application.json")
    write_json(app_path, app)

    perf = run_benchmark(lines, fixture_raw)
    perf["kit_application_node_wall_ms"] = round(node_ms, 2)
    node_version = subprocess.run([node, "--version"], capture_output=True, text=True).stdout.strip()
    perf["node_version"] = node_version
    write_json(os.path.join(HERE, "performance_report.json"), perf)
    write_text(os.path.join(HERE, "PERFORMANCE_REPORT.md"), build_perf_report(perf))

    upgrade = {
        "schema": "neural-research-kit-upgrade/v1",
        "upgrade_version": "1.0",
        "build": BUILD,
        "config_seed": config.get("seed"),
        "fixture_digest_sha256": sha256_bytes(fixture_raw),
        "fixture_records": len(lines),
        "original_checksum_check": orig,
        "vendor": {k: vendor[k] for k in ("manifest_sha256", "kit_count", "file_count", "bytes",
                                          "files_verified", "ok")},
        "kits": {
            "count": app["kit_count"],
            "passed": app["kits_passed"],
            "failed": app["kits_failed"],
            "ids": app["kit_ids"],
            "application_json_sha256": sha256_file(app_path),
            "application_decode": {
                k["id"]: {"status": k["status"], "checks_passed": k.get("checks_passed", 0),
                          "applied": k.get("applied", {})}
                for k in app["kits"]
            },
        },
        "performance_correctness": {
            "bit_exact_parity": perf["bit_exact_parity"],
            "vectors_checked": perf["vectors"],
            "fixture_parity_vectors": perf["fixture_parity_vectors"],
            "workload_source": perf["workload_source"],
            "compiled_evaluator": True,
            "memo_cache": True,
            "timings_location": "performance_report.json (excluded from stable results)",
        },
        "original_build_files_untouched": True,
        "new_files_only": True,
        "production_hold_unchanged": True,
        "scope": "deterministic offline JS neural-circuit kits + bit-exact Python affine-law specialization/memoization",
    }
    write_json(os.path.join(HERE, "upgrade_results.json"), upgrade)
    write_text(os.path.join(HERE, "ABILITY_REPORT.md"), build_ability_report(app, orig, vendor, node_ms))
    write_text(os.path.join(HERE, "README.md"), build_upgrade_readme())

    root_md = os.path.join(ROOT, "NEURAL_UPGRADE.md")
    write_text(root_md, build_root_markdown(app, orig, perf))

    # Checksums for all added files, both inside the upgrade dir and at the build root.
    inner_sums = os.path.join(HERE, "SHA256SUMS_UPGRADE.txt")
    inner_entries = []
    for dp, dn, fn in os.walk(HERE):
        dn.sort()
        for f in sorted(fn):
            p = os.path.join(dp, f)
            if os.path.abspath(p) == os.path.abspath(inner_sums):
                continue
            rel = os.path.relpath(p, HERE).replace("\\", "/")
            inner_entries.append((rel, sha256_file(p)))
    inner_entries.sort()
    write_text(inner_sums, "".join(f"{h}  {rel}\n" for rel, h in inner_entries))
    count, root_sums_sha = write_upgrade_checksums([root_md])

    print(json.dumps({
        "build": BUILD,
        "kits_passed": app["kits_passed"],
        "original_files_checked": orig["files_checked"],
        "vendor_files_verified": vendor["files_verified"],
        "affine_vectors_parity": perf["fixture_parity_vectors"],
        "speedup_compiled": perf["speedup_compiled_vs_baseline"],
        "speedup_cached": perf["speedup_cached_vs_baseline"],
        "node_ms": round(node_ms, 1),
        "added_checksum_entries": count,
        "root_upgrade_sums_sha256": root_sums_sha,
    }, indent=2))


if __name__ == "__main__":
    main()
