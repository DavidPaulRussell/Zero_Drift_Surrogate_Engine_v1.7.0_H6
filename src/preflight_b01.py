#!/usr/bin/env python3
"""RG3 preflight: verify environment, inputs, fixtures and hashes before evidence claims.
Writes preflight/report.json."""
import hashlib
import importlib.util
import json
import os
import platform
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for ch in iter(lambda: fh.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


def main():
    checks = []

    def chk(name, ok, detail=""):
        checks.append({"check": name, "ok": bool(ok), "detail": str(detail)[:300]})

    chk("python_3_11_or_newer", sys.version_info >= (3, 11), platform.python_version())
    chk("numpy_available", bool(importlib.util.find_spec("numpy")), "numpy")
    chk("pytest_available", bool(importlib.util.find_spec("pytest")), "pytest")
    files = ["config.json", "abi/umf_abi.h", "abi/abi.py", "benchmarks/datasets.py",
             "rail_classifier/classifier.py", "plane2_crystallizer/crystallizer.py",
             "plane3_kernel/kernel.py", "plane4_mf31rp/mf31rp.py", "plane5_gates/gates.py",
             "src/run_b01.py", "src/hardening_b01.py", "src/qg1_replay.py",
             "contract/boundary.schema.json", "contract/errors.json", "fixtures/expected.jsonl"]
    missing = [f for f in files if not os.path.isfile(os.path.join(ROOT, f))]
    chk("source_and_contract_files_exist", not missing, missing)
    # manifest verification
    try:
        from benchmarks import datasets as DS
        man = json.load(open(os.path.join(ROOT, "benchmarks", "manifest.json"), encoding="utf-8"))
        v = DS.verify_manifest(ROOT, man)
        chk("benchmark_manifest_verifies", v["ok"] and v["checked"] >= 5, v)
        chk("negative_controls_4", len(man.get("controls_expected", [])) == 4, man.get("controls_expected"))
    except Exception as e:
        chk("benchmark_manifest_verifies", False, repr(e))
    # fixtures parse
    try:
        rows = [json.loads(l) for l in open(os.path.join(ROOT, "fixtures", "expected.jsonl"), encoding="utf-8") if l.strip()]
        chk("fixtures_parse_18", len(rows) == 18, len(rows))
    except Exception as e:
        chk("fixtures_parse_18", False, repr(e))
    # ABI struct sizes
    try:
        from abi import abi
        chk("abi_struct_sizes", (abi.PRP1_SIZE, abi.WNT1_SIZE, abi.RCP1_SIZE) == (80, 96, 96),
            (abi.PRP1_SIZE, abi.WNT1_SIZE, abi.RCP1_SIZE))
        rfc = abi.selftest_rfc8032()
        chk("ed25519_rfc8032_vector", rfc["ok"], rfc["pub"][:16])
    except Exception as e:
        chk("abi_struct_sizes", False, repr(e))
    # compiler environment (informational; blocked not a failure of preflight)
    compilers = {c: shutil.which(c) for c in ("gcc", "clang", "cl", "g++")}
    chk("c11_compiler_available", any(compilers.values()),
        {"compilers": compilers, "consequence": "Phase 5 C11 port/IPC item is BLOCKED, not claimed"})
    # final run artifacts consistency
    try:
        d = json.load(open(os.path.join(ROOT, "artifacts_digest.json"), encoding="utf-8"))
        cr = json.load(open(os.path.join(ROOT, "component-run.json"), encoding="utf-8"))
        chk("digest_matches_component_run", d["digest_sha256"] == cr["digest_sha256"], d["digest_sha256"])
        q1 = json.load(open(os.path.join(ROOT, "validation", "qg1_replay.json"), encoding="utf-8"))
        chk("final_digest_reproduced_in_qg1_replay", d["digest_sha256"] in q1.get("run_digests", []), q1.get("run_digests"))
        for pf in ("phase_0.json", "phase_1.json", "phase_2.json", "phase_3.json", "phase_4.json", "phase_5.json"):
            chk("validation_" + pf, os.path.isfile(os.path.join(ROOT, "validation", pf)), pf)
    except Exception as e:
        chk("artifacts_consistent", False, repr(e))

    critical = [c for c in checks if c["check"] not in ("c11_compiler_available",)]
    overall = "PASS" if all(c["ok"] for c in critical) else "FAIL"
    report = {
        "schema": "umf8s-b01.preflight.v1",
        "overall": overall,
        "platform": platform.platform(),
        "python": platform.python_version(),
        "c11_compiler_available": any(compilers.values()),
        "blocked_not_claimed": ["C11 compilation", "Windows/Linux IPC latency measurement", "Linux x86-64 target execution"],
        "checks": checks,
        "hashes": {
            "config.json": sha256(os.path.join(ROOT, "config.json")),
            "fixtures/expected.jsonl": sha256(os.path.join(ROOT, "fixtures", "expected.jsonl")),
            "contract/boundary.schema.json": sha256(os.path.join(ROOT, "contract", "boundary.schema.json")),
            "contract/errors.json": sha256(os.path.join(ROOT, "contract", "errors.json")),
            "abi/umf_abi.h": sha256(os.path.join(ROOT, "abi", "umf_abi.h")),
        },
    }
    os.makedirs(os.path.join(ROOT, "preflight"), exist_ok=True)
    with open(os.path.join(ROOT, "preflight", "report.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(report, fh, indent=2)
    print(f"PREFLIGHT {overall} ({sum(1 for c in checks if c['ok'])}/{len(checks)} checks ok)")
    for c in checks:
        if not c["ok"]:
            print("  FAIL", c["check"], c["detail"])
    sys.exit(0 if overall == "PASS" else 1)


if __name__ == "__main__":
    main()
