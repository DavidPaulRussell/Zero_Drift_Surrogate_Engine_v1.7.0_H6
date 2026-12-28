#!/usr/bin/env python3
"""QG1 replay harness: runs the B01 pipeline in 3 cold subprocesses (Windows x64),
compares deterministic artifact digests bit-exactly, and records the Linux target as
NOT_EXECUTED (so the QG1 gate bit stays 0 and Gate 4 remains PARTIAL)."""
import json
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "src", "run_b01.py")
REPLAY_DIR = os.path.join(ROOT, "verification", "replay")


def main():
    os.makedirs(REPLAY_DIR, exist_ok=True)
    runs = []
    for i in (1, 2, 3):
        outdir = os.path.join(REPLAY_DIR, f"run{i}")
        if os.path.isdir(outdir):
            shutil.rmtree(outdir)
        env = dict(os.environ, PYTHONHASHSEED="0")
        cmd = [sys.executable, SCRIPT, "--out", outdir, "--skip-bench"]
        log_path = os.path.join(REPLAY_DIR, f"run{i}.log")
        with open(log_path, "w", encoding="utf-8") as logf:
            r = subprocess.run(cmd, cwd=ROOT, env=env, stdout=logf, stderr=subprocess.STDOUT)
        digest_path = os.path.join(outdir, "artifacts_digest.json")
        digest = json.load(open(digest_path, encoding="utf-8"))["digest_sha256"] if os.path.isfile(digest_path) else None
        runs.append({"run": i, "exit_code": r.returncode, "digest_sha256": digest,
                     "log": os.path.relpath(log_path, ROOT).replace("\\", "/"),
                     "outdir": os.path.relpath(outdir, ROOT).replace("\\", "/"),
                     "command": " ".join(cmd)})
        print(f"replay run{i}: exit={r.returncode} digest={digest}", flush=True)
    digests = [x["digest_sha256"] for x in runs]
    all_ok = all(x["exit_code"] == 0 and x["digest_sha256"] for x in runs)
    all_equal = bool(all_ok and len(set(digests)) == 1)
    result = {
        "schema": "b01.qg1.replay.v1",
        "platform_executed": sys.platform,
        "runs": runs,
        "run_digests": digests,
        "all_runs_succeeded": all_ok,
        "all_equal": all_equal,
        "bit_exact_windows_3x": all_equal,
        "windows_target": "PASS" if all_equal else "FAIL",
        "linux_target": "NOT_EXECUTED",
        "qg1_gate_bit": False,
        "qg1_status": "PARTIAL" if all_equal else "FAIL",
        "status": "PARTIAL" if all_equal else "FAIL",
        "note": ("QG1 requires 3x bit-exact replay AND Windows/Linux targets. Three cold "
                 "Windows x64 runs are bit-exact; no Linux x86-64 environment was available, "
                 "so the QG1 gate bit is intentionally 0."),
    }
    os.makedirs(os.path.join(ROOT, "validation"), exist_ok=True)
    with open(os.path.join(ROOT, "validation", "qg1_replay.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(result, fh, indent=2)
    print(json.dumps({"all_equal": all_equal, "digests": digests}, indent=None))
    sys.exit(0 if all_equal else 1)


if __name__ == "__main__":
    main()
