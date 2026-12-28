"""Optional repository integration package for the neural research-kit sidecar."""
from .affine import (
    CompiledAffineLaw,
    DEFAULT_TERMS,
    GenericAffineLaw,
    benchmark,
    boundary_vectors,
    compile_source,
    evaluate_baseline,
    fixture_vectors,
)
from .audit import audit_repository, render_location_audit_markdown
from .bindings import (
    EXPECTED_KIT_IDS,
    KIT_HOOKS,
    affine_integration_row,
    build_context,
    build_profile,
    integration_matrix,
    kit_matrix,
    load_config,
)
from .runner import (
    BUILD_ROOT,
    EXPECTED_KIT_COUNT,
    EXPECTED_VENDOR_FILES,
    HARDENING_REVISION,
    PACKAGE_ROOT,
    PACKAGE_VERSION,
    RELEASE_LINE,
    SIDECAR_REL,
    apply_all,
    check_evidence_consistency,
    load_stored_application,
    node_executable,
    sha256_file,
    sidecar_dir,
    stable_digest,
    verify_original_manifest,
    verify_sha_manifest,
    verify_vendor,
)

__version__ = PACKAGE_VERSION
__release__ = RELEASE_LINE

__all__ = [
    "BUILD_ROOT", "PACKAGE_ROOT", "SIDECAR_REL", "EXPECTED_KIT_IDS", "KIT_HOOKS",
    "EXPECTED_KIT_COUNT", "EXPECTED_VENDOR_FILES", "PACKAGE_VERSION", "RELEASE_LINE",
    "HARDENING_REVISION", "__version__", "__release__", "DEFAULT_TERMS",
    "CompiledAffineLaw", "GenericAffineLaw", "evaluate_baseline", "compile_source",
    "boundary_vectors", "fixture_vectors", "benchmark", "apply_all", "verify_vendor",
    "verify_original_manifest", "verify_sha_manifest", "stable_digest",
    "load_stored_application", "check_evidence_consistency", "node_executable",
    "sidecar_dir", "sha256_file", "build_profile", "kit_matrix",
    "affine_integration_row", "integration_matrix", "build_context", "load_config",
    "audit_repository", "render_location_audit_markdown",
]
