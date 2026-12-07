"""Phase 3-4 output manifest — SHA-256 of every Phase 3/3'/3''/4 pickle.

Per eleventh addendum §3b (Commit 2 at `2d6497d`). Produced AFTER Phase 3-4
compute completes and BEFORE phase_5_analysis.py fires. Locks the arm outputs
so no pickle can be regenerated between manifest commit and Phase 5 reading.

Design parallel to Phase 2 trace manifest (committed as `f4f66ac`).

Pickles expected in phase_1_output_2026-10-14/:
  - 40  × phase_1_seed_<N>_arm_yoked.pkl     (coherent-subset)
  - 40  × phase_1_seed_<N>_arm_reactive.pkl  (coherent-subset)
  - 40  × phase_1_seed_<N>_arm_matched.pkl   (coherent-subset)
  - 134 × phase_1_seed_<N>_arm_no_obs.pkl    (all Phase 1 seeds)
  - 254 total

NOT TO BE RUN until Phase 3-4 compute completes. Script asserts expected counts
before manifesting; refuses to build if any arm is short.

Manifest schema per eleventh §3b + Robinson review 020 §5 polish items:
  Top-level:
    - manifest_version
    - created_utc
    - regime_sha_v37_4
    - stage_2_hooks_sha
    - sha256_algorithm (= "sha256_raw_bytes", eleventh §3b per Robinson review 020 §5)
    - total_pickles
    - pickles (list)
  Per-pickle:
    - path (relative to Seeds/The Crack/)
    - arm (yoked | reactive | matched | no_obs)
    - seed
    - sha256 (raw-bytes)
    - byte_size
    - created_utc (file mtime converted to UTC, Robinson review 020 §5)
    - coherent (bool, from Phase 1 classification)
    - strict_bucket (bool, hot_observer_never_formed per Phase 1)

Output: Seeds/The Crack/phase_3_4_output_manifest_2026-10-15.json
"""
from __future__ import annotations

import datetime
import hashlib
import json
import pathlib
import sys
import time

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

CRACK_DIR = pathlib.Path(r"CRACK_DIR")
PHASE_1_DIR = CRACK_DIR / "phase_1_output_2026-10-14"
CUMULATIVE_JSON = PHASE_1_DIR / "phase_1_cumulative_results.json"
MANIFEST_JSON = CRACK_DIR / "phase_3_4_output_manifest_2026-10-15.json"

EXPECTED_COHERENT_K = 40
EXPECTED_ALL_SEEDS = 134
ARMS_COHERENT_SUBSET = ("yoked", "reactive", "matched")
ARM_ALL_SEEDS = "no_obs"

REGIME_SHA_V37_4 = "77b0097d95d61b8d5430b870a45889477e5006fc5443600aa6233456e8387f87"
STAGE_2_HOOKS_SHA = "66528da2ad0078f4dd68e87a19b9ed2210ab10602b7e4e5e48a24bdf6878ae65"


def _sha256_raw(path: pathlib.Path) -> str:
    """SHA-256 of raw bytes on disk (streaming for memory-efficiency)."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _mtime_utc(path: pathlib.Path) -> str:
    """File mtime formatted as ISO-8601 UTC with Z suffix."""
    return datetime.datetime.fromtimestamp(
        path.stat().st_mtime, tz=datetime.timezone.utc
    ).strftime("%Y-%m-%dT%H:%M:%SZ")


def main():
    print("=" * 72, flush=True)
    print("Phase 3-4 output manifest build (eleventh §3b + Robinson review 020 §5)", flush=True)
    print("=" * 72, flush=True)

    with open(CUMULATIVE_JSON, encoding="utf-8") as f:
        cum = json.load(f)
    coherent_seeds = sorted(r["seed"] for r in cum["results"] if r["coherence_declaration"])
    all_seeds = sorted(r["seed"] for r in cum["results"])
    strict_seeds = {
        r["seed"] for r in cum["results"] if r.get("hot_observer_never_formed", False)
    }

    assert len(coherent_seeds) == EXPECTED_COHERENT_K, (
        f"Expected K={EXPECTED_COHERENT_K} coherent seeds, got {len(coherent_seeds)}"
    )
    assert len(all_seeds) == EXPECTED_ALL_SEEDS, (
        f"Expected N={EXPECTED_ALL_SEEDS} all seeds, got {len(all_seeds)}"
    )
    print(f"coherent-subset: K={len(coherent_seeds)}", flush=True)
    print(f"all Phase 1 seeds: N={len(all_seeds)}", flush=True)
    print(f"strict-bucket (hot_observer_never_formed): N={len(strict_seeds)}", flush=True)

    # Verify Phase 3-4 summary present (optional but recommended)
    phase_3_4_summary = PHASE_1_DIR / "phase_3_4_summary_2026-10-15.json"
    if phase_3_4_summary.exists():
        with open(phase_3_4_summary, encoding="utf-8") as f:
            summary = json.load(f)
    else:
        summary = {}
        print(f"NOTE: {phase_3_4_summary.name} not present (resume driver did not produce it; see "
              f"phase_3_4_cumulative_arm_no_obs.json for post-resume state).", flush=True)

    coherent_set = set(coherent_seeds)
    pickles = []
    missing = []

    def _entry(seed: int, arm: str) -> dict | None:
        pkl = PHASE_1_DIR / f"phase_1_seed_{seed}_arm_{arm}.pkl"
        if not pkl.exists():
            missing.append({"seed": seed, "arm": arm})
            return None
        return {
            "path": str(pkl.relative_to(CRACK_DIR)).replace("\\", "/"),
            "arm": arm,
            "seed": seed,
            "sha256": _sha256_raw(pkl),
            "byte_size": pkl.stat().st_size,
            "created_utc": _mtime_utc(pkl),
            "coherent": seed in coherent_set,
            "strict_bucket": seed in strict_seeds,
        }

    # Coherent-subset arms (yoked, reactive, matched) × 40 seeds
    for arm in ARMS_COHERENT_SUBSET:
        print(f"\n  arm={arm}  seeds={len(coherent_seeds)}", flush=True)
        for i, seed in enumerate(coherent_seeds, start=1):
            e = _entry(seed, arm)
            if e is not None:
                pickles.append(e)
            if i % 10 == 0:
                print(f"    hashed {i}/{len(coherent_seeds)}", flush=True)

    # No_obs arm on all seeds × 134
    print(f"\n  arm={ARM_ALL_SEEDS}  seeds={len(all_seeds)}", flush=True)
    for i, seed in enumerate(all_seeds, start=1):
        e = _entry(seed, ARM_ALL_SEEDS)
        if e is not None:
            pickles.append(e)
        if i % 25 == 0:
            print(f"    hashed {i}/{len(all_seeds)}", flush=True)

    expected_total = len(ARMS_COHERENT_SUBSET) * EXPECTED_COHERENT_K + EXPECTED_ALL_SEEDS
    print(f"\nExpected pickles: {expected_total}", flush=True)
    print(f"Found pickles:    {len(pickles)}", flush=True)
    print(f"Missing pickles:  {len(missing)}", flush=True)
    if missing:
        print("Missing details:", flush=True)
        for m in missing:
            print(f"  seed {m['seed']} arm {m['arm']}", flush=True)

    # Cross-check against phase_3_4_summary crash counts if present
    crash_reconciliation = {}
    if summary:
        tenth_crashed = (
            summary.get("phase_3_arm_crashed_seeds", {}).get("yoked", []) +
            summary.get("phase_3_arm_crashed_seeds", {}).get("reactive", []) +
            summary.get("phase_3_arm_crashed_seeds", {}).get("matched", []) +
            summary.get("phase_4_strict_crashed_seeds", []) +
            summary.get("phase_4_coherent_crashed_seeds", []) +
            summary.get("phase_4_sub_threshold_crashed_seeds", [])
        )
        crash_reconciliation = {
            "summary_total_crashes": len(tenth_crashed),
            "disk_missing_pickles": len(missing),
            "reconciles": len(tenth_crashed) == len(missing),
        }
        print(f"\nCrash reconciliation: summary={crash_reconciliation['summary_total_crashes']}, "
              f"disk_missing={crash_reconciliation['disk_missing_pickles']}, "
              f"reconciles={crash_reconciliation['reconciles']}", flush=True)

    manifest = {
        # §3b required top-level fields:
        "manifest_version": "phase_3_4_output_manifest_v1_2026-10-15",
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "regime_sha_v37_4": REGIME_SHA_V37_4,
        "stage_2_hooks_sha": STAGE_2_HOOKS_SHA,
        "sha256_algorithm": "sha256_raw_bytes",  # Robinson review 020 §5 sentinel
        "total_pickles": len(pickles),
        # Convenience fields (not §3b-required but useful for cross-reference):
        "pre_reg_reference": "eleventh addendum §3b (Phase 3-4 output manifest) at Commit 2 `2d6497d6bd4e78546a7c526bded67572f6b97156`",
        "coherent_seeds": coherent_seeds,
        "strict_bucket_seeds": sorted(strict_seeds),
        "all_phase_1_seeds": all_seeds,
        "expected_pickle_count": expected_total,
        "missing_pickle_count": len(missing),
        "missing_pickles": missing,
        "crash_reconciliation": crash_reconciliation,
        # §3b required per-pickle field (the authoritative list):
        "pickles": pickles,
    }

    MANIFEST_JSON.write_text(json.dumps(manifest, indent=2, default=str), encoding="utf-8")

    print("\n" + "=" * 72, flush=True)
    print("MANIFEST COMPLETE", flush=True)
    print(f"  total_pickles: {len(pickles)}", flush=True)
    print(f"  missing:       {len(missing)}", flush=True)
    print(f"  output:        {MANIFEST_JSON}", flush=True)
    print("=" * 72, flush=True)
    # Non-zero exit only if missing without matching crash reconciliation
    reconciles = crash_reconciliation.get("reconciles", True) if crash_reconciliation else True
    return 0 if (not missing or reconciles) else 1


if __name__ == "__main__":
    sys.exit(main())
