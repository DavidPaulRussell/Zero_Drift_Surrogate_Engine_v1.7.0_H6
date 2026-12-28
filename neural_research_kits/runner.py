"""Repository wrapper for the additive neural research-kit sidecar.

The canonical kit runtime, vendored data and evidence reports remain under
`<build_root>/upgrades/neural_research_kits/`. This module exposes them as a
normal Python package API without rewriting original build files or evidence.

Hardened revision 1.7.0 (H6) adds opt-in ephemeral `__pycache__/*.py[co]`
handling for locked original manifests on clean checkouts, strict JSON constant
rejection (`NaN`/`Infinity`) across all manifest/evidence loaders, zero-`exec`
compiled affine evaluation, AST-based security scanning, and cross-document
version consistency checks on top of H1-H5 hardening.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

PACKAGE_VERSION = "1.7.0"
RELEASE_LINE = "v1.7.0-neural-kits-hardened"
HARDENING_REVISION = "H6"
PACKAGE_ROOT = Path(__file__).resolve().parent
BUILD_ROOT = PACKAGE_ROOT.parent
SIDECAR_REL = Path("upgrades") / "neural_research_kits"
EXPECTED_KIT_IDS = (
    "K01_Formula_Neural", "K02_Sentence_Network", "K03_Event_Memory",
    "K04_Neural_Memory_Discovery", "K05_Neural_Memory", "K06_Question_Circuit",
    "K07_Neural_Action", "K08_Neural_Connection", "K09_Memory_Growth",
    "K10_Neural_Variable", "K11_Active_Neural", "K12_Ownership_Neural",
)
EXPECTED_KIT_COUNT = len(EXPECTED_KIT_IDS)
EXPECTED_VENDOR_FILES = 59
_SHA_LINE_RE = re.compile(r"^([0-9a-fA-F]{64})[ \t]+\*?(.+?)[ \t]*$")
_SAFE_COMPONENT_RE = re.compile(r"^[A-Za-z0-9._-]+$")
_EPHEMERAL_PYCACHE_RE = re.compile(r"^(?:.+/)?__pycache__/[^/]+\.py[co]$")


def sidecar_dir(build_root=None):
    root = Path(build_root).resolve() if build_root is not None else BUILD_ROOT.resolve()
    return root / SIDECAR_REL


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _safe_relpath(rel):
    if not rel or "\\" in rel:
        return False
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in rel):
        return False
    if rel.startswith("/") or rel.startswith("~"):
        return False
    parts = rel.split("/")
    for p in parts:
        if p in ("", ".", "..") or ":" in p:
            return False
        if p.endswith(".") or p.endswith(" "):
            return False
    return True


def _reject_json_constant(token):
    raise ValueError(f"non-standard JSON constant: {token}")


def _no_duplicate_keys(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise ValueError(f"duplicate JSON object key: {k!r}")
        out[k] = v
    return out


def _json_loads_strict(text):
    return json.loads(
        text,
        object_pairs_hook=_no_duplicate_keys,
        parse_constant=_reject_json_constant,
    )


def verify_sha_manifest(manifest_path, base_root=None, *, ignore_missing_pycache=False):
    """Strictly parse and verify a `sha256  relative/path` manifest file.

    Rejects blank/malformed lines, duplicate paths (including case-insensitive
    collisions), control characters, absolute/traversal paths, trailing-dot or
    trailing-space path components, missing files and hash mismatches. When
    `ignore_missing_pycache=True` (opt-in for locked original build manifests),
    absent `__pycache__/*.py[co]` bytecode entries are recorded transparently
    under `ephemeral_skipped`; any present `.py[co]` file is still hash-checked
    and all non-pycache files must exist and match byte-for-byte.
    """
    manifest_path = Path(manifest_path)
    base = Path(base_root).resolve() if base_root is not None else manifest_path.parent.resolve()
    result = {
        "manifest": str(manifest_path),
        "entries": 0,
        "files_checked": 0,
        "paths": [],
        "ephemeral_skipped": [],
        "problems": [],
        "ok": False,
    }
    if not manifest_path.is_file():
        result["problems"].append(f"missing manifest: {manifest_path}")
        return result
    try:
        text = manifest_path.read_text(encoding="utf-8")
    except Exception as exc:
        result["problems"].append(f"manifest is not valid UTF-8: {exc}")
        return result
    seen = set()
    seen_casefold = set()
    for lineno, raw in enumerate(text.splitlines(), 1):
        if not raw.strip():
            result["problems"].append(f"line {lineno}: blank checksum line")
            continue
        m = _SHA_LINE_RE.match(raw)
        if not m:
            result["problems"].append(f"line {lineno}: malformed checksum line")
            continue
        expect = m.group(1).lower()
        rel = m.group(2)
        if rel.startswith("./"):
            rel = rel[2:]
        if not _safe_relpath(rel):
            result["problems"].append(f"line {lineno}: unsafe relative path {rel!r}")
            continue
        folded = rel.casefold()
        if rel in seen or folded in seen_casefold:
            result["problems"].append(f"line {lineno}: duplicate path {rel}")
            continue
        seen.add(rel)
        seen_casefold.add(folded)
        result["paths"].append(rel)
        result["entries"] += 1
        target = base / rel
        try:
            if not target.resolve().is_relative_to(base.resolve()):
                result["problems"].append(f"line {lineno}: path escapes base: {rel}")
                continue
        except Exception as exc:
            result["problems"].append(f"line {lineno}: path resolution failed for {rel}: {exc}")
            continue
        if not target.is_file():
            if ignore_missing_pycache and _EPHEMERAL_PYCACHE_RE.match(rel):
                result["ephemeral_skipped"].append(rel)
                continue
            result["problems"].append(f"line {lineno}: missing file {rel}")
            continue
        actual = sha256_file(target)
        if actual != expect:
            result["problems"].append(f"line {lineno}: hash mismatch {rel}")
            continue
        result["files_checked"] += 1
    accounted = result["files_checked"] + len(result["ephemeral_skipped"])
    result["ok"] = (
        result["entries"] > 0
        and result["files_checked"] > 0
        and accounted == result["entries"]
        and not result["problems"]
    )
    return result


def _is_strict_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def node_executable(node=None):
    candidate = node or os.environ.get("NEURAL_KITS_NODE") or shutil.which("node")
    if not candidate:
        raise RuntimeError(
            "Node.js 18+ was not found on PATH. Install Node.js or set "
            "NEURAL_KITS_NODE to the node executable."
        )
    return str(candidate)


def verify_vendor(build_root=None):
    """Strictly verify every vendored kit file against vendor_manifest.json."""
    vendor = sidecar_dir(build_root) / "vendor"
    manifest_path = vendor / "vendor_manifest.json"
    if not manifest_path.is_file():
        return {"ok": False, "error": f"missing {manifest_path}", "files_verified": 0}
    try:
        manifest = _json_loads_strict(manifest_path.read_text(encoding="utf-8"))
    except Exception as exc:
        return {"ok": False, "error": f"invalid vendor manifest: {exc}", "files_verified": 0}
    if not isinstance(manifest, dict) or not isinstance(manifest.get("kits"), list):
        return {"ok": False, "error": "vendor manifest lacks kits list", "files_verified": 0}

    mismatches = []
    verified = 0
    seen_kits = []
    seen_files = set()
    recorded_bytes = 0
    for kit in manifest["kits"]:
        if not isinstance(kit, dict):
            mismatches.append({"file": "?", "reason": "kit entry not an object"})
            continue
        kid = kit.get("id")
        if not isinstance(kid, str) or not _SAFE_COMPONENT_RE.match(kid):
            mismatches.append({"file": str(kid), "reason": "unsafe kit id"})
            continue
        if kid in seen_kits:
            mismatches.append({"file": kid, "reason": "duplicate kit id"})
            continue
        seen_kits.append(kid)
        files = kit.get("files")
        if not isinstance(files, list):
            mismatches.append({"file": kid, "reason": "files not a list"})
            continue
        for f in files:
            if not isinstance(f, dict):
                mismatches.append({"file": kid, "reason": "file entry not an object"})
                continue
            name = f.get("name")
            if not isinstance(name, str) or not _safe_relpath(name):
                mismatches.append({"file": f"{kid}/{name}", "reason": "unsafe file name"})
                continue
            key = f"{kid}/{name}"
            if key in seen_files:
                mismatches.append({"file": key, "reason": "duplicate file entry"})
                continue
            seen_files.add(key)
            expect_sha = f.get("sha256")
            expect_bytes = f.get("bytes")
            if (not isinstance(expect_sha, str) or
                    not re.fullmatch(r"[0-9a-f]{64}", expect_sha)):
                mismatches.append({"file": key, "reason": "invalid sha256 field"})
                continue
            if not _is_strict_int(expect_bytes) or expect_bytes < 0:
                mismatches.append({"file": key, "reason": "invalid bytes field"})
                continue
            recorded_bytes += expect_bytes
            p = vendor / kid / name
            if not p.is_file():
                mismatches.append({"file": key, "reason": "missing"})
                continue
            got = sha256_file(p)
            size = p.stat().st_size
            if got != expect_sha:
                mismatches.append({"file": key, "reason": "sha256",
                                   "expected": expect_sha, "actual": got})
            elif expect_bytes != size:
                mismatches.append({"file": key, "reason": "bytes",
                                   "expected": expect_bytes, "actual": size})
            else:
                verified += 1

    # Check for unlisted files inside kit directories (ignore nothing in vendor except manifest itself).
    on_disk = set()
    for kit_dir in sorted(p for p in vendor.iterdir() if p.is_dir()):
        for dp, dn, fn in os.walk(kit_dir):
            for f in fn:
                rel = (Path(dp) / f).relative_to(vendor).as_posix()
                on_disk.add(rel)
    unlisted = sorted(on_disk - seen_files)
    if unlisted:
        mismatches.append({"file": unlisted[0], "reason": f"unlisted vendor files: {len(unlisted)}"})

    ids_ok = tuple(seen_kits) == EXPECTED_KIT_IDS
    if not ids_ok:
        mismatches.append({"file": "kit ids", "reason": "kit order/set differs from expected"})
    if manifest.get("kit_count") != EXPECTED_KIT_COUNT:
        mismatches.append({"file": "kit_count", "reason": "not 12"})
    if manifest.get("file_count") != len(seen_files):
        mismatches.append({"file": "file_count", "reason": "manifest file_count differs from entries"})
    if manifest.get("total_bytes") != recorded_bytes:
        mismatches.append({"file": "total_bytes", "reason": "manifest total_bytes differs from entries"})
    return {
        "ok": (not mismatches and verified == len(seen_files) and
               verified == EXPECTED_VENDOR_FILES and ids_ok),
        "kit_count": len(seen_kits),
        "file_count": manifest.get("file_count"),
        "files_verified": verified,
        "bytes": manifest.get("total_bytes"),
        "manifest_sha256": sha256_file(manifest_path),
        "mismatches": mismatches,
    }


def _is_bad_positive_number(obj, key):
    val = obj.get(key)
    return not isinstance(val, (int, float)) or isinstance(val, bool) or val <= 0


def verify_original_manifest(build_root=None, *, ignore_missing_pycache=True):
    """Verify original build files against the locked original SHA256SUMS.txt."""
    root = Path(build_root).resolve() if build_root is not None else BUILD_ROOT.resolve()
    sums_path = root / "SHA256SUMS.txt"
    info = verify_sha_manifest(
        sums_path,
        root,
        ignore_missing_pycache=ignore_missing_pycache,
    )
    info["problems"] = list(info["problems"])
    info["sums_sha256"] = sha256_file(sums_path) if sums_path.is_file() else None
    return info


def apply_all(build_root=None, node=None, timeout=180):
    """Run the Node kit adapter for all 12 kits and return its verified JSON object.

    `build_root` may point at another repository copy that contains the same
    sidecar layout; by default this package's repository root is used.
    """
    root = Path(build_root).resolve() if build_root is not None else BUILD_ROOT.resolve()
    if not root.is_dir():
        raise FileNotFoundError(f"build root not found: {root}")
    sidecar = root / SIDECAR_REL
    adapter = sidecar / "apply_kits.js"
    if not adapter.is_file():
        raise FileNotFoundError(f"kit adapter not found: {adapter}")
    proc = subprocess.run(
        [node_executable(node), str(adapter)],
        cwd=str(sidecar),
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout or "")[-2000:]
        raise RuntimeError(f"neural kit adapter failed for {root.name} (rc={proc.returncode}): {detail}")
    try:
        app = _json_loads_strict(proc.stdout)
    except Exception as exc:
        raise RuntimeError(f"invalid kit adapter JSON for {root.name}: {exc}") from exc
    if not isinstance(app, dict):
        raise RuntimeError(f"kit adapter did not return a JSON object for {root.name}")
    if app.get("build") != root.name:
        raise RuntimeError(f"kit adapter build mismatch: {app.get('build')!r} != {root.name!r}")
    if app.get("kit_count") != EXPECTED_KIT_COUNT or app.get("kits_passed") != EXPECTED_KIT_COUNT \
            or app.get("kits_failed") != 0:
        raise RuntimeError(
            f"kit adapter did not pass 12/12 for {root.name}: "
            f"{app.get('kits_passed')}/{app.get('kit_count')}"
        )
    kits = app.get("kits")
    if not isinstance(kits, list) or [k.get("id") for k in kits] != list(EXPECTED_KIT_IDS):
        raise RuntimeError(f"kit adapter kit list/order is invalid for {root.name}")
    if app.get("kit_ids") != list(EXPECTED_KIT_IDS):
        raise RuntimeError(f"kit adapter kit_ids is invalid for {root.name}")
    if any(k.get("status") != "PASS" for k in kits):
        raise RuntimeError(f"kit adapter reported a non-PASS kit for {root.name}")
    local_vendor = verify_vendor(root)
    if not local_vendor.get("ok"):
        raise RuntimeError(f"vendor verification failed for {root.name}")
    if app.get("vendor_files_verified") != local_vendor.get("file_count"):
        raise RuntimeError(f"vendor verification count mismatch for {root.name}")
    if app.get("vendor_manifest_sha256") != local_vendor.get("manifest_sha256"):
        raise RuntimeError(f"vendor manifest SHA mismatch for {root.name}")
    return app


def stable_digest(obj):
    """Canonical SHA-256 of a JSON-compatible object (key order independent).

    The ``build`` field is intentionally excluded so that repackaged copies of a
    build (whose root directory name differs from the original build folder) still
    verify against their stored kit-application evidence.
    """
    if isinstance(obj, dict):
        obj = {k: v for k, v in obj.items() if k != "build"}
    blob = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                      allow_nan=False).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()


def load_stored_application(build_root=None):
    path = sidecar_dir(build_root) / "kit_application.json"
    return _json_loads_strict(path.read_text(encoding="utf-8"))


def check_evidence_consistency(build_root=None):
    """Validate the existing sidecar evidence and manifests without running Node."""
    root = Path(build_root).resolve() if build_root is not None else BUILD_ROOT.resolve()
    sidecar = root / SIDECAR_REL
    problems = []
    vendor = verify_vendor(root)
    if not vendor.get("ok"):
        problems.append("vendor manifest verification failed")
    required = [
        "apply_kits.js", "apply_kits.py", "kit_application.json", "upgrade_results.json",
        "performance_report.json", "ABILITY_REPORT.md", "PERFORMANCE_REPORT.md",
        "README.md", "SHA256SUMS_UPGRADE.txt", "vendor/vendor_manifest.json",
    ]
    for name in required:
        if not (sidecar / name).is_file():
            problems.append(f"missing sidecar file: {name}")
    sidecar_manifests = {}
    for label, manifest_path, base in (
        ("sidecar_inner", sidecar / "SHA256SUMS_UPGRADE.txt", sidecar),
        ("sidecar_root", root / "SHA256SUMS_NEURAL_UPGRADE.txt", root),
    ):
        if manifest_path.is_file():
            info = verify_sha_manifest(manifest_path, base)
            sidecar_manifests[label] = {"entries": info["entries"],
                                        "files_checked": info["files_checked"],
                                        "ok": info["ok"]}
            if not info["ok"]:
                problems.append(f"{label} manifest verification failed: {info['problems'][:2]}")
        else:
            problems.append(f"missing sidecar manifest: {manifest_path.name}")

    app = {}
    res = {}
    perf = {}
    try:
        app = load_stored_application(root)
        res = _json_loads_strict((sidecar / "upgrade_results.json").read_text(encoding="utf-8"))
        perf = _json_loads_strict((sidecar / "performance_report.json").read_text(encoding="utf-8"))
    except Exception as exc:
        problems.append(f"could not load sidecar evidence: {exc}")
    if app:
        if app.get("kit_count") != EXPECTED_KIT_COUNT or app.get("kits_passed") != EXPECTED_KIT_COUNT \
                or app.get("kits_failed") != 0:
            problems.append("stored kit_application does not show 12/12 PASS")
        kits = app.get("kits")
        if not isinstance(kits, list) or [k.get("id") for k in kits] != list(EXPECTED_KIT_IDS):
            problems.append("stored kit_application kit ids/order invalid")
        if any(k.get("status") != "PASS" for k in kits if isinstance(k, dict)):
            problems.append("stored kit_application has non-PASS kit")
        if vendor.get("ok") and app.get("vendor_manifest_sha256") != vendor.get("manifest_sha256"):
            problems.append("stored kit_application vendor manifest SHA mismatch")
        if res.get("kits", {}).get("passed") != EXPECTED_KIT_COUNT:
            problems.append("stored upgrade_results does not show 12 passed")
        if res.get("kits", {}).get("failed") != 0:
            problems.append("stored upgrade_results shows failed kits")
        if res.get("kits", {}).get("ids") != list(EXPECTED_KIT_IDS):
            problems.append("stored upgrade_results kit ids/order invalid")
        app_sha = sha256_file(sidecar / "kit_application.json")
        if res.get("kits", {}).get("application_json_sha256") != app_sha:
            problems.append("kit_application.json SHA does not match upgrade_results")
        if not res.get("original_checksum_check", {}).get("ok"):
            problems.append("stored upgrade_results original checksum check is not ok")
        if not res.get("vendor", {}).get("ok"):
            problems.append("stored upgrade_results vendor check is not ok")
        if perf:
            if perf.get("vectors") != 20 or perf.get("fixture_parity_vectors") != 20:
                problems.append("performance report vector count is not 20/20")
            if not perf.get("bit_exact_parity"):
                problems.append("performance report bit-exact parity is not true")
            if _is_bad_positive_number(perf, "speedup_compiled_vs_baseline") or \
                    _is_bad_positive_number(perf, "speedup_cached_vs_baseline"):
                problems.append("performance report speedup fields missing/invalid")
        else:
            problems.append("missing performance_report data")
    return {
        "ok": not problems,
        "problems": problems,
        "vendor": vendor,
        "sidecar_manifests": sidecar_manifests,
        "stored_application_digest": stable_digest(app) if app else None,
        "kits_passed": app.get("kits_passed"),
        "perf_speedups": {
            "compiled_vs_baseline": perf.get("speedup_compiled_vs_baseline"),
            "cached_vs_baseline": perf.get("speedup_cached_vs_baseline"),
        } if perf else {},
    }
