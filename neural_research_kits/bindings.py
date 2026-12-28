"""Build-specific mapping metadata and optional integration hooks.

The sidecar remains the canonical applied evidence. These bindings expose a
per-build integration matrix without silently changing any original build path.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

from .runner import (
    BUILD_ROOT,
    EXPECTED_KIT_IDS as _RUNNER_KIT_IDS,
    HARDENING_REVISION,
    PACKAGE_VERSION,
    RELEASE_LINE,
    SIDECAR_REL,
    _is_strict_int,
    _json_loads_strict,
    load_stored_application,
    sidecar_dir,
)

EXPECTED_KIT_IDS = list(_RUNNER_KIT_IDS)

KIT_HOOKS = {
    "K01_Formula_Neural": "Optional bounded expression compiler for deterministic build formulas/calibration laws.",
    "K02_Sentence_Network": "Optional bounded phrase/intent classification over local spec/registry text.",
    "K03_Event_Memory": "Optional event-state replay and gated audit event evaluation.",
    "K04_Neural_Memory_Discovery": "Optional bounded history-query selection/readout for audit triage.",
    "K05_Neural_Memory": "Optional finite association recall over local record-link structures.",
    "K06_Question_Circuit": "Optional bounded question routing and calibrated reader evaluation.",
    "K07_Neural_Action": "Optional deterministic action evaluation over bounded state boards.",
    "K08_Neural_Connection": "Optional compiled connection-graph evaluation for bounded topologies.",
    "K09_Memory_Growth": "Optional recurrent state/graph evaluation and shared-transfer demonstrations.",
    "K10_Neural_Variable": "Optional induced-variable runtime evaluation across learned graph variants.",
    "K11_Active_Neural": "Optional bounded active test selection/audit model compilation.",
    "K12_Ownership_Neural": "Optional bounded ownership/provenance claim inference over the Ownership schema.",
}


def _root(build_root=None):
    return Path(build_root).resolve() if build_root is not None else BUILD_ROOT.resolve()


def load_config(build_root=None):
    return _json_loads_strict((_root(build_root) / "config.json").read_text(encoding="utf-8"))


def build_profile(build_root=None):
    root = _root(build_root)
    cfg = load_config(root)
    fixture_path = root / "fixtures" / "expected.jsonl"
    raw = fixture_path.read_bytes()
    try:
        lines = [
            _json_loads_strict(x)
            for x in raw.decode("utf-8").splitlines()
            if x.strip()
        ]
    except Exception as exc:
        raise ValueError(f"could not parse fixtures/expected.jsonl: {exc}") from exc
    if not lines:
        raise ValueError("fixtures/expected.jsonl has no records")
    is_affine = all(
        isinstance(r, dict)
        and isinstance(r.get("input"), list)
        and len(r["input"]) == 2
        and all(_is_strict_int(v) for v in r["input"])
        and _is_strict_int(r.get("u"))
        for r in lines
    )
    return {
        "folder": root.name,
        "build": cfg.get("build") or root.name.split("_", 1)[0],
        "build_id": cfg.get("build_id"),
        "title": cfg.get("title"),
        "seed": cfg.get("seed"),
        "is_mega": bool(cfg.get("is_mega", False)),
        "fixture_records": len(lines),
        "fixture_digest_sha256": hashlib.sha256(raw).hexdigest(),
        "fixture_schema": "affine_records" if is_affine else "build_specific_records",
        "sidecar_path": str(SIDECAR_REL).replace("\\", "/"),
        "package_version": PACKAGE_VERSION,
        "release_line": RELEASE_LINE,
        "hardening_revision": HARDENING_REVISION,
        "original_manifest_untouched": True,
        "production_hold_unchanged": True,
    }


def _validated_stored_app(build_root=None):
    app = load_stored_application(build_root)
    if not isinstance(app, dict):
        raise ValueError("stored kit_application is not a JSON object")
    if app.get("kit_count") != len(EXPECTED_KIT_IDS) or app.get("kits_passed") != len(EXPECTED_KIT_IDS) \
            or app.get("kits_failed") != 0:
        raise ValueError("stored kit_application is not 12/12 PASS")
    kits = app.get("kits")
    if not isinstance(kits, list) or [k.get("id") for k in kits] != EXPECTED_KIT_IDS:
        raise ValueError("stored kit_application kit ids/order invalid")
    if any(k.get("status") != "PASS" for k in kits):
        raise ValueError("stored kit_application contains a non-PASS kit")
    return app


def kit_matrix(build_root=None):
    app = _validated_stored_app(build_root)
    by_id = {k["id"]: k for k in app.get("kits", [])}
    rows = []
    for kid in EXPECTED_KIT_IDS:
        k = by_id[kid]
        rows.append({
            "kit_id": kid,
            "kit": k.get("kit"),
            "experiment": k.get("experiment"),
            "capability": k.get("capability"),
            "status": k.get("status"),
            "checks_passed": k.get("checks_passed", 0),
            "integrated_module": f"upgrades/neural_research_kits/vendor/{kid}",
            "entry_point": "neural_research_kits.runner.apply_all",
            "default_mode": "optional (sidecar preserved; original build path unchanged)",
            "verification": "tests/test_neural_kits.py::test_node_adapter_all_kits_pass",
            "evidence": "upgrades/neural_research_kits/kit_application.json",
            "integration_hook": KIT_HOOKS.get(kid, ""),
        })
    return rows


def affine_integration_row():
    return {
        "module": "neural_research_kits.affine",
        "entry_point": "from neural_research_kits import CompiledAffineLaw",
        "capability": "Bit-exact compiled + memoized 2-state Q31 affine-law evaluation",
        "default_mode": "optional opt-in (original core/evaluator path unchanged)",
        "verification": "tests/test_neural_kits.py::test_affine_compiled_and_memoized_parity",
        "evidence": "upgrades/neural_research_kits/performance_report.json",
        "integration_hook": (
            "Drop-in evaluator with the same evaluate(x, u) return shape and law bytes/hash "
            "as the generic AffineLaw; falls back to the original implementation unless explicitly enabled."
        ),
    }


def integration_matrix(build_root=None):
    return {
        "build": build_profile(build_root)["folder"],
        "package_version": PACKAGE_VERSION,
        "release_line": RELEASE_LINE,
        "hardening_revision": HARDENING_REVISION,
        "kits": kit_matrix(build_root),
        "affine_evaluator": affine_integration_row(),
    }


def build_context(build_root=None):
    root = _root(build_root)
    sidecar = sidecar_dir(root)
    res = _json_loads_strict((sidecar / "upgrade_results.json").read_text(encoding="utf-8"))
    perf = _json_loads_strict((sidecar / "performance_report.json").read_text(encoding="utf-8"))
    return {
        "package_version": PACKAGE_VERSION,
        "release_line": RELEASE_LINE,
        "hardening_revision": HARDENING_REVISION,
        "profile": build_profile(root),
        "sidecar": {
            "kits_passed": res.get("kits", {}).get("passed"),
            "kits_failed": res.get("kits", {}).get("failed"),
            "original_files_checked": res.get("original_checksum_check", {}).get("files_checked"),
            "affine_parity_vectors": perf.get("fixture_parity_vectors"),
            "workload_source": perf.get("workload_source"),
            "speedup_compiled_vs_baseline": perf.get("speedup_compiled_vs_baseline"),
            "speedup_cached_vs_baseline": perf.get("speedup_cached_vs_baseline"),
        },
        "matrix": integration_matrix(root),
    }
