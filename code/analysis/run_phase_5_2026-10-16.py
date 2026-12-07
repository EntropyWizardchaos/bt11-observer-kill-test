"""Wrapper to run phase_5_analysis.py with v37_4 pre-loaded.

Does NOT modify phase_5_analysis.py (SHA b93fe5c2 stays locked). The wrapper
sets up sys.modules["v37_4"] so pickle.load can resolve class references, then
calls analyze_phase_1_output directly. Pre-reg SHA assertion still fires;
mismatch aborts with exit 2 before any analysis runs.

Pre-reg references:
  - phase_5_analysis.py locked at Commit 1 `481c90c` (SHA b93fe5c2...)
  - phase_3_4_output_manifest_2026-10-15.json committed at Commit 3 `724942d`
  - Eleventh addendum committed at Commit 2 `2d6497d`
"""
from __future__ import annotations

import importlib.util
import json
import pathlib
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

CRACK_DIR = pathlib.Path(r"CRACK_DIR")
PHASE_1_DIR = CRACK_DIR / "phase_1_output_2026-10-14"
PHASE_5_SCRIPT = CRACK_DIR / "phase_5_analysis.py"
SHA_LOCK = CRACK_DIR / "phase_5_analysis_sha_lock_2026-10-15.json"
MANIFEST = CRACK_DIR / "phase_3_4_output_manifest_2026-10-15.json"
CUMULATIVE = PHASE_1_DIR / "phase_1_cumulative_results.json"

V37_4_PATH = pathlib.Path(
    r"LOCAL_USER_DIR\iCloudDrive\Seeds\Birth Tree 11\Jiminy Core"
    r"\AI Life Cycle\Society\Code Versions"
    r"\v37.4_structural_metacognition_stage_2.py"
)


def _load_module(name: str, path: pathlib.Path):
    sys.path.insert(0, str(path.parent))
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def main() -> int:
    print("=" * 72, flush=True)
    print("Phase 5 analysis — Crack seed Stage 2", flush=True)
    print("=" * 72, flush=True)

    # 1. Load v37_4 into sys.modules so pickle.load can resolve classes.
    mod_v37 = _load_module("v37_4", V37_4_PATH)
    assert mod_v37.LEAK_TEST_MODE is False, (
        f"LEAK_TEST_MODE must be False for production Phase 5. "
        f"Current: {mod_v37.LEAK_TEST_MODE!r}. HALTING."
    )
    print(f"v37_4 loaded, LEAK_TEST_MODE={mod_v37.LEAK_TEST_MODE}", flush=True)

    # 2. Load phase_5_analysis module (do NOT run __main__ block).
    mod_p5 = _load_module("phase_5_analysis", PHASE_5_SCRIPT)

    # 3. §4b pre-reg SHA assertion (duplicates __main__ discipline).
    sha_res = mod_p5.verify_self_sha(PHASE_5_SCRIPT, SHA_LOCK)
    if sha_res["lock_file_present"]:
        if sha_res["match"] is False:
            print(f"SHA mismatch — script modified since pre-reg lock.", file=sys.stderr)
            print(f"  locked:   {sha_res['locked']}", file=sys.stderr)
            print(f"  observed: {sha_res['observed']}", file=sys.stderr)
            print(f"Pre-reg §4d: output is VOID. Aborting.", file=sys.stderr)
            return 2
        print(f"SHA locked:   {sha_res['locked']}", flush=True)
        print(f"SHA observed: {sha_res['observed']}", flush=True)
        print(f"SHA match:    {sha_res['match']}", flush=True)
    else:
        print(f"WARNING: SHA lock file not present at {SHA_LOCK}", file=sys.stderr)

    # 4. Load seed pool from Phase 1 cumulative (134 seeds).
    with open(CUMULATIVE, encoding="utf-8") as f:
        cum = json.load(f)
    seed_pool = sorted({r["seed"] for r in cum["results"] if "seed" in r})
    print(f"seed pool: N={len(seed_pool)}  range {seed_pool[0]}-{seed_pool[-1]}", flush=True)

    # 5. Fire analysis — mechanical dict-lookup on (hv_verdict, hr_verdict)
    #    produces architecture_claim_verdict per eleventh §1f.
    #
    # Tolerant loader: Phase 1 compute was asymmetric. Hot and no_obs ran on
    # all 134 seeds; yoked/reactive/matched ran only on the 40 coherent-subset
    # per fifth-addendum design. The 94 non-coherent seeds have no yoked /
    # reactive / matched pickles, which is correct. Return empty dict for
    # missing arms; downstream per-arm computations (dose, moderator, fallback)
    # treat .get("channel_snapshots", []) → [] correctly, and these seeds are
    # filtered OUT of primary metric via the COHERENCE-DECLARED bucket check
    # in Pass 3, so empty dicts never contaminate the hv/hr computation.
    def tolerant_loader(output_dir: pathlib.Path, seed: int, arm: str) -> dict:
        path = output_dir / f"phase_1_seed_{seed}_arm_{arm}.pkl"
        if not path.exists():
            return {}
        return mod_p5._default_loader(output_dir, seed, arm)

    print("\n" + "-" * 72, flush=True)
    print("Running analysis…", flush=True)
    print("-" * 72, flush=True)
    rpt = mod_p5.analyze_phase_1_output(
        output_dir=PHASE_1_DIR,
        seed_pool=seed_pool,
        loader=tolerant_loader,
        manifest_path=MANIFEST,
        sha_lock_path=SHA_LOCK,
        script_path=PHASE_5_SCRIPT,
    )

    # 6. Print the verdict + top-level §1f fields.
    print("\n" + "=" * 72, flush=True)
    print("PHASE 5 VERDICT", flush=True)
    print("=" * 72, flush=True)
    print(f"\nphase_5_analysis_sha_match:        {rpt['phase_5_analysis_sha_match']}", flush=True)
    print(f"phase_3_4_manifest_verification:   {rpt['phase_3_4_manifest_verification']}", flush=True)
    print(f"declared_seeds (coherence):        {len(rpt['declared_seeds'])}", flush=True)
    print(f"reactive_valid_seeds (dose gated): {len(rpt['reactive_valid_seeds'])}", flush=True)
    print(f"strict ratification fails:         {len(rpt['strict_ratification']['strict_fail_seeds'])}", flush=True)
    print(f"f_zero:                            {rpt.get('f_zero')}", flush=True)
    print(f"f_zero_decomposition:              {rpt.get('f_zero_decomposition')}", flush=True)

    if rpt.get("architecture_claim_verdict") not in ("INSUFFICIENT_DATA", None):
        print(f"\nhv  (hot − yoked):", flush=True)
        print(f"  mean:         {rpt['hv_mean']:+.4f}", flush=True)
        print(f"  SEM:          {rpt['hv_sem']:.4f}", flush=True)
        print(f"  paired SD:    {rpt['paired_sd_hv']:.4f}", flush=True)
        print(f"  CI 95%:       [{rpt['hv_ci_95'][0]:+.4f}, {rpt['hv_ci_95'][1]:+.4f}]", flush=True)
        print(f"  verdict:      {rpt['hv_verdict']}", flush=True)
        print(f"  MDE at SD:    {rpt['mde_observed_at_paired_sd_hv']:.4f}", flush=True)

        print(f"\nhr  (hot − reactive):", flush=True)
        print(f"  mean:         {rpt['hr_mean']:+.4f}", flush=True)
        print(f"  SEM:          {rpt['hr_sem']:.4f}", flush=True)
        print(f"  paired SD:    {rpt['paired_sd_hr']:.4f}", flush=True)
        print(f"  CI 95%:       [{rpt['hr_ci_95'][0]:+.4f}, {rpt['hr_ci_95'][1]:+.4f}]", flush=True)
        print(f"  verdict:      {rpt['hr_verdict']}", flush=True)
        print(f"  MDE at SD:    {rpt['mde_observed_at_paired_sd_hr']:.4f}", flush=True)

        print(f"\n*** architecture_claim_verdict: {rpt['architecture_claim_verdict']} ***", flush=True)
        print(f"    feedback_matters_specific_subcase: "
              f"{rpt['architecture_claim_feedback_matters_specific_subcase']}", flush=True)
    else:
        print(f"\narchitecture_claim_verdict: INSUFFICIENT_DATA", flush=True)

    print("\n--- Moderator (§2b + §2d) ---", flush=True)
    mp = rpt.get("moderator_pooled", {})
    print(f"  unfiltered mean_abs_gap: {mp.get('unfiltered_mean_abs_gap')}  "
          f"(ninth §3a baseline 130.93)", flush=True)
    print(f"  filtered mean_abs_gap:   {mp.get('filtered_mean_abs_gap')}", flush=True)
    print(f"  zero-actual excluded:    {mp.get('zero_actual_excluded_count_pooled')}", flush=True)
    mr = rpt.get("moderator_reader_safety", {})
    print(f"  retained_n_cov:          {mr.get('moderator_retained_n_cov'):.4f}" if mr.get("moderator_retained_n_cov") is not None else "", flush=True)
    print(f"  reader_safety flags:     {mr.get('flags')}", flush=True)

    print("\n--- Flagged seeds ---", flush=True)
    print(f"  Case A flags: {rpt.get('flagged_seeds_case_a')}", flush=True)
    print(f"  Case B flags: {rpt.get('flagged_seeds_case_b')}", flush=True)

    print("\n" + "=" * 72, flush=True)
    print(f"Full report written next to output dir.", flush=True)
    print("=" * 72, flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
