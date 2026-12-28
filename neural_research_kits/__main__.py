"""Read-only CLI for the repository integration package (hardened 1.7.0 / H6)."""
from __future__ import annotations

import argparse
import json
import platform
import sys

from .affine import benchmark, fixture_vectors
from .audit import audit_repository
from .bindings import build_context, integration_matrix
from .runner import (
    BUILD_ROOT,
    HARDENING_REVISION,
    PACKAGE_VERSION,
    RELEASE_LINE,
    apply_all,
    check_evidence_consistency,
    load_stored_application,
    node_executable,
    stable_digest,
    verify_original_manifest,
)


def _print_json(obj):
    print(json.dumps(obj, indent=2, sort_keys=False, allow_nan=False))


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m neural_research_kits")
    sub = parser.add_subparsers(dest="cmd")
    sub.add_parser("verify", help="verify vendored files, sidecar evidence/manifests and original checksums")
    p_apply = sub.add_parser("apply", help="run the read-only Node kit adapter for this repository")
    p_apply.add_argument("--quiet", action="store_true")
    p_apply.add_argument("--check-stored", action="store_true",
                         help="compare fresh output digest with stored kit_application.json")
    p_bench = sub.add_parser("benchmark", help="run host-local affine evaluator benchmark")
    p_bench.add_argument("--n", type=int, default=30000)
    p_bench.add_argument("--trials", type=int, default=3)
    p_audit = sub.add_parser("audit", help="run end-to-end static parse/integrity audit")
    p_audit.add_argument("--no-js", action="store_true", help="skip Node.js syntax checks")
    p_audit.add_argument("--summary", action="store_true", help="print only audit totals/issues")
    p_audit.add_argument("--files", action="store_true", help="include per-file line-by-line audit records")
    sub.add_parser("matrix", help="print the build integration matrix")
    sub.add_parser("context", help="print build profile and sidecar summary")
    sub.add_parser("version", help="print package/release version metadata")
    args = parser.parse_args(argv)
    if not args.cmd:
        parser.print_help()
        return 2

    try:
        if args.cmd == "version":
            try:
                node_path = node_executable()
            except Exception:
                node_path = None
            _print_json({
                "package_version": PACKAGE_VERSION,
                "release_line": RELEASE_LINE,
                "hardening_revision": HARDENING_REVISION,
                "python": platform.python_version(),
                "node": node_path,
                "build_root": str(BUILD_ROOT),
            })
            return 0

        if args.cmd == "verify":
            evidence = check_evidence_consistency(BUILD_ROOT)
            original = verify_original_manifest(BUILD_ROOT)
            out = {"package_version": PACKAGE_VERSION, "release_line": RELEASE_LINE,
                   "hardening_revision": HARDENING_REVISION,
                   "evidence": evidence, "original_manifest": original,
                   "ok": bool(evidence.get("ok") and original.get("ok"))}
            _print_json(out)
            return 0 if out["ok"] else 1

        if args.cmd == "apply":
            app = apply_all(BUILD_ROOT)
            digest = stable_digest(app)
            stored = load_stored_application(BUILD_ROOT)
            match = digest == stable_digest(stored)
            if args.quiet:
                out = {"build": app.get("build"), "kits_passed": app.get("kits_passed"),
                       "kits_failed": app.get("kits_failed"), "stable_digest": digest,
                       "matches_stored": match, "package_version": PACKAGE_VERSION}
            else:
                out = app
            _print_json(out)
            if args.check_stored and not match:
                return 1
            return 0

        if args.cmd == "benchmark":
            vecs, _expected, source = fixture_vectors(BUILD_ROOT)
            out = benchmark(vecs, n=args.n, trials=args.trials)
            out["workload_source"] = source
            out["package_version"] = PACKAGE_VERSION
            out["note"] = "Host-local timing; informational only, not part of stable evidence."
            _print_json(out)
            return 0

        if args.cmd == "audit":
            report = audit_repository(BUILD_ROOT, check_js=not args.no_js,
                                      include_files=args.files and not args.summary)
            if args.summary:
                out = {
                    "build": report["build"],
                    "package_version": report["package_version"],
                    "release_line": report["release_line"],
                    "hardening_revision": report["hardening_revision"],
                    "ok": report["ok"],
                    "issue_count": report["issue_count"],
                    "warning_count": report["warning_count"],
                    "counts": report["counts"],
                    "issues": report["issues"],
                    "warnings": report["warnings"][:5],
                }
                _print_json(out)
            else:
                _print_json(report)
            return 0 if report["ok"] else 1

        if args.cmd == "matrix":
            _print_json(integration_matrix(BUILD_ROOT))
            return 0

        if args.cmd == "context":
            _print_json(build_context(BUILD_ROOT))
            return 0
    except Exception as exc:
        print(f"error: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    parser.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
