"""Phase 2 — Trace manifest build for Stage 2 Crack seed, per design doc §12.

For each coherent-subset seed from Phase 1 output:
  1. Load full-results pickle
  2. Extract trace_buffer
  3. Build trace-only pickle via build_trace_pickle_payload (schema per §5 of design doc)
  4. Compute SHA-256 of trace-only pickle (raw bytes on disk)
  5. Record (seed, trace_pickle_path, sha256) in manifest JSON

Output:
  - Trace pickles at: Seeds/The Crack/stage_2_traces/trace_seed_<N>.pkl
  - Manifest at:      Seeds/The Crack/stage_2_trace_manifest_2026-10-15.json

Manifest JSON locks the trace content Phase 3 (yoked) will consume via half-shift
mapping. Design doc §12: "commit manifest to GitHub BEFORE Phase 3."

Pre-reg references:
  - Design doc stage_2_yoked_design_2026-10-05.md §12 pipeline
  - Design doc §5 trace pickle schema
  - Eighth addendum §Phase 2 (follows from §Phase 1 completion)

Regime SHA at build: 77b0097d95d61b8d5430b870a45889477e5006fc5443600aa6233456e8387f87
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import pathlib
import pickle
import sys
import time

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

# ============================================================
# Paths + constants
# ============================================================

CODE_VERSIONS = pathlib.Path(
    r"CODE_VERSIONS_DIR"
)
V37_4 = CODE_VERSIONS / "v37.4_structural_metacognition_stage_2.py"
sys.path.insert(0, str(CODE_VERSIONS))

CRACK_DIR = pathlib.Path(r"CRACK_DIR")
PHASE_1_DIR = CRACK_DIR / "phase_1_output_2026-10-14"
TRACE_DIR = CRACK_DIR / "stage_2_traces"
TRACE_DIR.mkdir(exist_ok=True)

CUMULATIVE_JSON = PHASE_1_DIR / "phase_1_cumulative_results.json"
MANIFEST_JSON = CRACK_DIR / "stage_2_trace_manifest_2026-10-15.json"

EXPECTED_REGIME_SHA = "77b0097d95d61b8d5430b870a45889477e5006fc5443600aa6233456e8387f87"


# ============================================================
# Module load + SHA verify
# ============================================================

def _load_module():
    _spec = importlib.util.spec_from_file_location("v37_4", str(V37_4))
    mod = importlib.util.module_from_spec(_spec)
    sys.modules["v37_4"] = mod  # pickle resolution
    _spec.loader.exec_module(mod)
    return mod


def _verify_regime_sha():
    text = V37_4.read_text(encoding="utf-8").replace("\r\n", "\n").replace("\r", "\n")
    sha = hashlib.sha256(text.encode("utf-8")).hexdigest()
    if sha != EXPECTED_REGIME_SHA:
        raise RuntimeError(
            f"v37.4 SHA mismatch — regime drift.\n"
            f"  expected: {EXPECTED_REGIME_SHA}\n"
            f"  actual:   {sha}"
        )
    return sha


# ============================================================
# Main
# ============================================================

def main():
    print("=" * 72, flush=True)
    print("PHASE 2 — Trace manifest build", flush=True)
    print("=" * 72, flush=True)

    sha_v37 = _verify_regime_sha()
    print(f"regime SHA verified: {sha_v37}", flush=True)

    _load_module()  # required for pickle to resolve Agent class

    # Import schema builder
    from stage_2_hooks import build_trace_pickle_payload

    # Extract coherent-seed list
    with open(CUMULATIVE_JSON, encoding="utf-8") as f:
        cum = json.load(f)
    coherent_seeds = sorted(r["seed"] for r in cum["results"] if r["coherence_declaration"])
    print(f"coherent-subset seeds (K={len(coherent_seeds)}): {coherent_seeds}", flush=True)

    created_utc = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    manifest_entries = []

    for seed in coherent_seeds:
        src_pkl = PHASE_1_DIR / f"phase_1_seed_{seed}_arm_hot.pkl"
        with open(src_pkl, "rb") as f:
            full_results = pickle.load(f)

        trace_buffer = full_results.get("trace_buffer")
        if trace_buffer is None:
            raise RuntimeError(f"seed {seed}: trace_buffer missing from Phase 1 pickle")

        # Build trace-only payload per design doc §5 schema
        trace_payload = build_trace_pickle_payload(
            seed=seed,
            code_sha=sha_v37,
            trace_buffer=trace_buffer,
            created_utc=created_utc,
            coherence_declaration=True,
        )

        trace_pkl = TRACE_DIR / f"trace_seed_{seed}.pkl"
        with open(trace_pkl, "wb") as f:
            pickle.dump(trace_payload, f)

        # SHA-256 of raw bytes on disk (external-audit convention)
        sha_trace = hashlib.sha256(trace_pkl.read_bytes()).hexdigest()
        size_bytes = trace_pkl.stat().st_size

        entry = {
            "seed": seed,
            "trace_pickle_path": str(trace_pkl.relative_to(CRACK_DIR)),
            "size_bytes": size_bytes,
            "sha256": sha_trace,
        }
        manifest_entries.append(entry)
        print(f"  seed {seed:>3}: trace_seed_{seed}.pkl  {size_bytes:>8} B  sha {sha_trace[:16]}...", flush=True)

    manifest = {
        "schema_version": "stage_2_trace_manifest_v1_2026-10-15",
        "created_utc": created_utc,
        "regime_sha_python_text_lf": sha_v37,
        "pre_reg_references": {
            "ninth_addendum_commit": "0aad4cd",
            "design_doc_section_5": "trace pickle schema",
            "design_doc_section_12": "Phase 2 — SHA-256 manifest, commit before Phase 3",
        },
        "k_coherent": len(coherent_seeds),
        "coherent_seeds": coherent_seeds,
        "trace_dir": str(TRACE_DIR.relative_to(CRACK_DIR)),
        "entries": manifest_entries,
    }

    MANIFEST_JSON.write_text(json.dumps(manifest, indent=2, default=str), encoding="utf-8")

    print("\n" + "=" * 72, flush=True)
    print("PHASE 2 COMPLETE", flush=True)
    print(f"  trace pickles: {len(manifest_entries)}", flush=True)
    print(f"  manifest: {MANIFEST_JSON}", flush=True)
    print("=" * 72, flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
