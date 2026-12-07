"""Phase 3 / 3' / 3'' / 4 driver — Stage 2 Crack seed.

One combined driver with --phase dispatch:
  yoked   — 40 coherent-subset seeds, half-shift k=20 trace injection
  reactive— 40 coherent-subset seeds, replay_coherence_timeline from own hot
  matched — 40 coherent-subset seeds, mu_c_dict from design doc §11
  no_obs  — ALL Phase 1 seeds (134), for canonical-surface ratification per §6b
  all     — run all four phases sequentially in the order above

Output pickles write to the same directory as Phase 1 (phase_1_output_2026-10-14/)
as phase_1_seed_<N>_arm_<arm>.pkl, matching phase_5_analysis.py's loader default.

Per-trace SHA verification against stage_2_trace_manifest_2026-10-15.json before
consumption (external-audit discipline; catches tamper/drift).

Pre-reg references:
  - Design doc stage_2_yoked_design_2026-10-05.md §12 pipeline + §Half-shift
  - Design doc §11 Matched arm μ_c values
  - Eighth addendum §6b ratification (no_obs on all Phase 1 seeds, not just coherent)
  - Fifth addendum §Yoked design + §Both-ends-coherent stratification

Regime SHA at run: 77b0097d95d61b8d5430b870a45889477e5006fc5443600aa6233456e8387f87

NOT TO BE LAUNCHED until stage_2_trace_manifest_2026-10-15.json is committed to
GitHub main. Pre-reg discipline (design doc §12): manifest commit precedes Phase 3.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import io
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
MANIFEST_JSON = CRACK_DIR / "stage_2_trace_manifest_2026-10-15.json"
CUMULATIVE_JSON = PHASE_1_DIR / "phase_1_cumulative_results.json"

# Phase 3/3'/3''/4 pickles land in the same output dir as Phase 1 so
# phase_5_analysis.py loader finds them all by (seed, arm).
OUTPUT_DIR = PHASE_1_DIR

N_STEPS = 3000
EXPECTED_REGIME_SHA = "77b0097d95d61b8d5430b870a45889477e5006fc5443600aa6233456e8387f87"

# Crash policy thresholds per tenth addendum §2:
# Phase 3/3'/3'' (coherent-subset arms, 40 seeds): >5% = >2 crashes per arm → flag
# Phase 4 (no_obs on all 134): >10% STRICT-bucket crashes (>2 of 21) → RATIFICATION CONCERN
PHASE_3_ARM_CRASH_RATE_THRESHOLD = 0.05
PHASE_4_STRICT_CRASH_RATE_THRESHOLD = 0.10

# Matched arm mu_c values per design doc §11 (from Stage 1 v2 calibration):
MU_C_DICT = {
    "burn_decay":     -0.00227,   # mu_burn_decay
    "refusal_chance": -0.00507,   # mu_sacrifice_timing (Stage 1 vocab)
    "trauma_decay":    0.0,       # recovery_rate excluded per fourth addendum
    "D_caution":      -1.657,     # mu_D_caution
}

HEARTBEAT_INTERVAL = 10
CUMULATIVE_JSON_INTERVAL = 25


# ============================================================
# Module load + verify
# ============================================================

def _load_module():
    _spec = importlib.util.spec_from_file_location("v37_4", str(V37_4))
    mod = importlib.util.module_from_spec(_spec)
    sys.modules["v37_4"] = mod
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
# Load Phase 1 state
# ============================================================

def _load_coherent_and_all_seeds():
    with open(CUMULATIVE_JSON, encoding="utf-8") as f:
        cum = json.load(f)
    coherent = sorted(r["seed"] for r in cum["results"] if r["coherence_declaration"])
    all_seeds = sorted(r["seed"] for r in cum["results"])
    # STRICT bucket per eighth addendum §6b: hot_observer_never_formed=True
    strict = {r["seed"] for r in cum["results"] if r.get("hot_observer_never_formed")}
    return coherent, all_seeds, strict


def _load_manifest():
    with open(MANIFEST_JSON, encoding="utf-8") as f:
        return json.load(f)


def _build_half_shift_pairing(coherent_seeds):
    """target_seed -> source_seed per design doc half-shift k=20."""
    k = len(coherent_seeds) // 2
    return {coherent_seeds[i]: coherent_seeds[(i + k) % len(coherent_seeds)]
            for i in range(len(coherent_seeds))}


def _load_trace_dict(source_seed, manifest):
    """Load trace pickle for source_seed, SHA-verify against manifest."""
    entry = next((e for e in manifest["entries"] if e["seed"] == source_seed), None)
    if entry is None:
        raise RuntimeError(f"source seed {source_seed} not in trace manifest")
    trace_path = CRACK_DIR / entry["trace_pickle_path"]
    disk_sha = hashlib.sha256(trace_path.read_bytes()).hexdigest()
    if disk_sha != entry["sha256"]:
        raise RuntimeError(
            f"trace SHA mismatch for seed {source_seed}:\n"
            f"  manifest: {entry['sha256']}\n"
            f"  disk:     {disk_sha}\n"
            f"Trace pickle tampered or regenerated since manifest commit — HALT."
        )
    with open(trace_path, "rb") as f:
        return pickle.load(f)


def _load_hot_pickle(seed):
    """Load Phase 1 hot results pickle for building replay_coherence_timeline."""
    path = PHASE_1_DIR / f"phase_1_seed_{seed}_arm_hot.pkl"
    with open(path, "rb") as f:
        return pickle.load(f)


# ============================================================
# Per-arm run dispatch
# ============================================================

def _run_arm(mod, seed, arm, manifest=None, pairing=None):
    """Dispatch to arm-specific run_simulation call. Returns (results, elapsed)."""
    kwargs = {
        "seed": seed,
        "n_steps": N_STEPS,
        "log_channels": True,
        "render_plots": False,
        "arm_mode": arm,
    }

    if arm == "yoked":
        source_seed = pairing[seed]
        kwargs["all_crack_enabled"] = False
        kwargs["trace_dict"] = _load_trace_dict(source_seed, manifest)
    elif arm == "reactive":
        hot = _load_hot_pickle(seed)
        timeline = {
            (s["agent_id"], s["step"]): s["observer_coherent"]
            for s in hot["channel_snapshots"]
        }
        kwargs["all_crack_enabled"] = True
        kwargs["replay_coherence_timeline"] = timeline
    elif arm == "matched":
        kwargs["all_crack_enabled"] = False
        kwargs["mu_c_dict"] = MU_C_DICT
    elif arm == "no_obs":
        kwargs["all_crack_enabled"] = False
    else:
        raise ValueError(f"Unknown arm: {arm!r}")

    buf = io.StringIO()
    orig_stdout = sys.stdout
    sys.stdout = buf
    t0 = time.time()
    try:
        results = mod.run_simulation(**kwargs)
    finally:
        sys.stdout = orig_stdout
    elapsed = time.time() - t0
    return results, elapsed


def _seed_summary(seed, arm, results, elapsed, extra=None):
    coherent_count = sum(1 for s in results.get("channel_snapshots", []) if s.get("observer_coherent", False))
    s = {
        "seed": seed,
        "arm": arm,
        "coherence_declaration": bool(results.get("coherence_declaration", False)),
        "hot_observer_never_formed": bool(results.get("hot_observer_never_formed", False)),
        "total_coherent_agent_steps": coherent_count,
        "n_leak_acted": int(results.get("n_leak_acted", 0)),
        "replay_fallback_case_a_count": int(results.get("replay_fallback_case_a_count", 0)),
        "replay_divergence_case_b_count": int(results.get("replay_divergence_case_b_count", 0)),
        "elapsed_sec": round(elapsed, 2),
    }
    if extra:
        s.update(extra)
    return s


# ============================================================
# Phase driver
# ============================================================

def _run_phase(mod, phase, coherent_seeds, all_seeds, manifest, pairing, strict_seed_set):
    """Run one full phase. Writes per-seed pickles + heartbeat log + cumulative JSON.

    Crash policy per tenth addendum §2: catch Exception around each run_simulation
    call, log + increment crash counter, continue to next seed. Crashed seeds
    excluded from Phase 5 primary metric via explicit crashed_seeds list in output.

    Returns (summaries, crashed_seeds).
    """
    arm = phase
    seeds = all_seeds if arm == "no_obs" else coherent_seeds

    print(f"\n{'=' * 72}", flush=True)
    print(f"PHASE 3-4 driver — arm={arm}  seeds={len(seeds)}", flush=True)
    print(f"{'=' * 72}", flush=True)

    summaries = []
    crashed_seeds = []
    t_start = time.time()
    t_start_iso = time.strftime("%Y-%m-%dT%H:%M:%S")

    heartbeat_log = OUTPUT_DIR / f"phase_3_4_heartbeat_arm_{arm}.log"
    cumulative_json = OUTPUT_DIR / f"phase_3_4_cumulative_arm_{arm}.json"
    crash_log = OUTPUT_DIR / f"phase_3_4_crashes_arm_{arm}.log"

    for i, seed in enumerate(seeds, start=1):
        extra = {}
        if arm == "yoked":
            extra["source_seed_half_shift"] = pairing[seed]

        try:
            results, elapsed = _run_arm(mod, seed, arm, manifest=manifest, pairing=pairing)
        except Exception as e:
            # Crash policy per tenth addendum §2: log, mark excluded, continue.
            crashed_seeds.append(seed)
            bucket_tag = ""
            if arm == "no_obs":
                if seed in strict_seed_set:
                    bucket_tag = " STRICT-bucket"
                elif seed in coherent_seeds:
                    bucket_tag = " COHERENT-bucket"
                else:
                    bucket_tag = " SUB-THRESHOLD-bucket"
            err_msg = f"[CRASH {time.strftime('%H:%M:%S')}] arm={arm} seed={seed}{bucket_tag} exception={type(e).__name__}: {e}"
            print(err_msg, flush=True)
            with open(crash_log, "a", encoding="utf-8") as f:
                f.write(err_msg + "\n")
            summaries.append({
                "seed": seed,
                "arm": arm,
                "crashed": True,
                "exception_type": type(e).__name__,
                "exception_message": str(e),
                "elapsed_sec": None,
                **extra,
            })
            continue

        # Save pickle (naming matches phase_5_analysis.py loader)
        pkl_path = OUTPUT_DIR / f"phase_1_seed_{seed}_arm_{arm}.pkl"
        with open(pkl_path, "wb") as f:
            pickle.dump(results, f)

        summary = _seed_summary(seed, arm, results, elapsed, extra)
        summary["crashed"] = False
        summary["cumulative_elapsed_sec"] = round(time.time() - t_start, 2)
        summaries.append(summary)

        marker = "COH" if summary["coherence_declaration"] else "---"
        print(
            f"  [{arm:<8}] seed {seed:>4} [{marker}] "
            f"coh_steps={summary['total_coherent_agent_steps']:>5}  "
            f"case_a={summary['replay_fallback_case_a_count']:>3}  "
            f"case_b={summary['replay_divergence_case_b_count']:>3}  "
            f"t={elapsed:>6.1f}s  "
            f"n={i}/{len(seeds)}",
            flush=True,
        )

        if i % HEARTBEAT_INTERVAL == 0:
            msg = (f"[heartbeat {time.strftime('%H:%M:%S')}] arm={arm} "
                   f"n={i}/{len(seeds)} crashes={len(crashed_seeds)} "
                   f"elapsed={time.time() - t_start:.1f}s "
                   f"mean/seed={(time.time() - t_start) / i:.1f}s")
            print(msg, flush=True)
            with open(heartbeat_log, "a", encoding="utf-8") as f:
                f.write(msg + "\n")

        if i % CUMULATIVE_JSON_INTERVAL == 0:
            payload = {
                "schema_version": "phase_3_4_cumulative_v1_2026-10-15",
                "arm": arm,
                "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
                "t_start": t_start_iso,
                "regime_sha_python_text_lf": EXPECTED_REGIME_SHA,
                "n_seeds_total": len(seeds),
                "n_seeds_processed": i,
                "n_crashed": len(crashed_seeds),
                "crashed_seeds": crashed_seeds,
                "cumulative_elapsed_sec": round(time.time() - t_start, 2),
                "results": summaries,
            }
            cumulative_json.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")

    final_payload = {
        "schema_version": "phase_3_4_cumulative_v1_2026-10-15",
        "arm": arm,
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "t_start": t_start_iso,
        "regime_sha_python_text_lf": EXPECTED_REGIME_SHA,
        "n_seeds_total": len(seeds),
        "n_seeds_processed": len(summaries),
        "n_crashed": len(crashed_seeds),
        "crashed_seeds": crashed_seeds,
        "cumulative_elapsed_sec": round(time.time() - t_start, 2),
        "results": summaries,
    }
    cumulative_json.write_text(json.dumps(final_payload, indent=2, default=str), encoding="utf-8")

    print(f"\n[{arm}] COMPLETE  n={len(summaries) - len(crashed_seeds)}/{len(seeds)}  "
          f"crashes={len(crashed_seeds)}  "
          f"elapsed={(time.time() - t_start) / 60:.1f} min", flush=True)
    return summaries, crashed_seeds


def main():
    ap = argparse.ArgumentParser(description="Phase 3-4 driver — yoked / reactive / matched / no_obs.")
    ap.add_argument("--phase", required=True,
                    choices=["yoked", "reactive", "matched", "no_obs", "all"],
                    help="Which phase to run")
    args = ap.parse_args()

    sha = _verify_regime_sha()
    print(f"regime SHA verified: {sha}", flush=True)

    mod = _load_module()
    assert mod.LEAK_TEST_MODE is False, (
        f"LEAK_TEST_MODE must be False for production Phase 3/4. "
        f"Current: {mod.LEAK_TEST_MODE!r}. HALTING."
    )
    print(f"LEAK_TEST_MODE: {mod.LEAK_TEST_MODE} (production regime)", flush=True)

    coherent_seeds, all_seeds, strict_seed_set = _load_coherent_and_all_seeds()
    print(f"coherent-subset: K={len(coherent_seeds)}", flush=True)
    print(f"all Phase 1 seeds: N={len(all_seeds)}", flush=True)
    print(f"strict-bucket (hot_observer_never_formed): N={len(strict_seed_set)}", flush=True)

    manifest = _load_manifest()
    pairing = _build_half_shift_pairing(coherent_seeds)
    print(f"half-shift pairing built (k={len(coherent_seeds) // 2})", flush=True)
    print(f"example: C[0]={coherent_seeds[0]} ← source={pairing[coherent_seeds[0]]}", flush=True)

    phases_to_run = (
        ["yoked", "reactive", "matched", "no_obs"] if args.phase == "all"
        else [args.phase]
    )

    crash_tally: dict[str, list[int]] = {}
    for p in phases_to_run:
        _, crashed = _run_phase(mod, p, coherent_seeds, all_seeds, manifest, pairing, strict_seed_set)
        crash_tally[p] = crashed

    # ============================================================
    # Build Phase 5 summary per tenth addendum §2d
    # ============================================================
    phase_3_arm_crash_counts = {
        "yoked":    len(crash_tally.get("yoked", [])),
        "reactive": len(crash_tally.get("reactive", [])),
        "matched":  len(crash_tally.get("matched", [])),
    }
    phase_4_crashed = crash_tally.get("no_obs", [])
    phase_4_strict_crashed = [s for s in phase_4_crashed if s in strict_seed_set]
    phase_4_coherent_crashed = [s for s in phase_4_crashed if s in coherent_seeds]
    phase_4_sub_threshold_crashed = [
        s for s in phase_4_crashed
        if s not in strict_seed_set and s not in coherent_seeds
    ]

    # Methodology-concern flags per tenth §2 thresholds:
    #   Phase 3/3'/3'' per-arm: > 5% of 40 = > 2 crashes → <arm>_crash_rate_exceeded
    #   Phase 4 STRICT: > 10% of 21 = > 2 crashes → ratification_concern
    flags = []
    for arm_name, count in phase_3_arm_crash_counts.items():
        if count > 2:
            flags.append(f"{arm_name}_crash_rate_exceeded")
    if len(phase_4_strict_crashed) > 2:
        flags.append("ratification_concern")

    summary = {
        "schema_version": "phase_3_4_summary_v1_2026-10-15",
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "regime_sha_python_text_lf": EXPECTED_REGIME_SHA,
        "pre_reg_reference": "tenth addendum §2 crash policy + §2d required Phase 5 output fields",
        "phases_run": phases_to_run,
        "phase_1_crash_count": 0,  # Phase 1 ran clean per cumulative JSON
        "phase_3_arm_crash_counts": phase_3_arm_crash_counts,
        "phase_3_arm_crashed_seeds": {
            arm: crash_tally.get(arm, []) for arm in ("yoked", "reactive", "matched")
        },
        "phase_4_strict_crash_count": len(phase_4_strict_crashed),
        "phase_4_strict_crashed_seeds": phase_4_strict_crashed,
        "phase_4_coherent_crash_count": len(phase_4_coherent_crashed),
        "phase_4_coherent_crashed_seeds": phase_4_coherent_crashed,
        "phase_4_sub_threshold_crash_count": len(phase_4_sub_threshold_crashed),
        "phase_4_sub_threshold_crashed_seeds": phase_4_sub_threshold_crashed,
        "methodology_concern_flags": flags,
    }

    summary_path = OUTPUT_DIR / "phase_3_4_summary_2026-10-15.json"
    summary_path.write_text(json.dumps(summary, indent=2, default=str), encoding="utf-8")

    print("\n" + "=" * 72, flush=True)
    print("DRIVER COMPLETE", flush=True)
    print(f"  phases run: {phases_to_run}", flush=True)
    print(f"  crash tally: {phase_3_arm_crash_counts} + no_obs={len(phase_4_crashed)}", flush=True)
    print(f"  methodology_concern_flags: {flags if flags else '(none)'}", flush=True)
    print(f"  summary: {summary_path}", flush=True)
    print("=" * 72, flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
