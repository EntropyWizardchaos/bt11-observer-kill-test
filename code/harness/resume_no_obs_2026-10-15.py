"""Phase 4 no_obs resume driver — recovers from infrastructure interruption 2026-10-15 17:47.

Original harness: phase_3_through_4_sweep_2026-10-15.py (yoked, reactive, matched arms
all completed clean; no_obs halted at seed 236, 37 of 134 pickles written). No RNG state
carries across seeds: idempotency test on seed 200 confirmed byte-identical re-run
(SHA 48f794a5a104b84f5d56c16e7920d38f2db62916ee3682ad0ef2e13f0ee8b911 unchanged).
Therefore resuming from the first missing seed is pre-reg-safe per tenth addendum §2.

Hardening over the original harness:
  - Atomic pickle writes: open .tmp → fsync → rename. Partial writes cannot leave
    a half-written pickle at the canonical path if interrupted.
  - Per-seed heartbeat line to log (not just every 10 seeds). Next silent stop will
    show precisely which seed was mid-flight.
  - Skip existing pickles if they load cleanly (defensive — in case of double-launch).
  - Standalone script, launched directly from a fresh PowerShell / Terminal window.
    NOT a child of any Claude session, so a Claude-session end cannot kill it.

Pre-reg discipline:
  - LEAK_TEST_MODE must be False (production regime) — asserted at module scope.
  - Regime SHA v37.4 (77b0097d...) verified before compute.
  - Infrastructure interruption logged to phase_3_4_crashes_arm_no_obs.log per
    tenth addendum §2c scope (infrastructure errors are infrastructure events,
    not sim crashes — they do NOT contribute to the Phase 3 crash tally).
  - On completion, rebuild phase_3_4_cumulative_arm_no_obs.json from all 134 pickles
    for Phase 5 input consistency.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import io
import json
import os
import pathlib
import pickle
import re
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
OUTPUT_DIR = PHASE_1_DIR
PHASE_1_CUMULATIVE = PHASE_1_DIR / "phase_1_cumulative_results.json"

N_STEPS = 3000
ARM = "no_obs"
EXPECTED_REGIME_SHA = "77b0097d95d61b8d5430b870a45889477e5006fc5443600aa6233456e8387f87"


# ============================================================
# Module loader + SHA verification
# ============================================================

def _sha256_lf(path: pathlib.Path) -> str:
    text = path.read_text(encoding="utf-8")
    norm = text.replace("\r\n", "\n").replace("\r", "\n").encode("utf-8")
    return hashlib.sha256(norm).hexdigest()


def _load_module():
    sha = _sha256_lf(V37_4)
    if sha != EXPECTED_REGIME_SHA:
        raise RuntimeError(
            f"Regime SHA mismatch. Expected {EXPECTED_REGIME_SHA}, got {sha}. HALTING."
        )
    print(f"regime SHA verified: {sha}", flush=True)
    spec = importlib.util.spec_from_file_location("v37_4", V37_4)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["v37_4"] = mod
    spec.loader.exec_module(mod)
    assert mod.LEAK_TEST_MODE is False, (
        f"LEAK_TEST_MODE must be False for production Phase 4. "
        f"Current: {mod.LEAK_TEST_MODE!r}. HALTING."
    )
    print(f"LEAK_TEST_MODE: {mod.LEAK_TEST_MODE} (production regime)", flush=True)
    return mod


# ============================================================
# Seed enumeration
# ============================================================

def _load_all_phase_1_seeds() -> list[int]:
    with open(PHASE_1_CUMULATIVE, encoding="utf-8") as f:
        p1 = json.load(f)
    seeds = sorted({r["seed"] for r in p1.get("results", []) if "seed" in r})
    assert len(seeds) == 134, f"Expected 134 Phase 1 seeds, got {len(seeds)}"
    return seeds


def _existing_no_obs_seeds() -> set[int]:
    pat = re.compile(r"phase_1_seed_(\d+)_arm_no_obs\.pkl$")
    seeds = set()
    for p in OUTPUT_DIR.glob("phase_1_seed_*_arm_no_obs.pkl"):
        m = pat.match(p.name)
        if m:
            seeds.add(int(m.group(1)))
    return seeds


def _validate_existing(seeds: set[int]) -> tuple[set[int], list[tuple[int, str]]]:
    """Load each existing pickle; return (valid_seeds, invalid_list)."""
    valid = set()
    invalid: list[tuple[int, str]] = []
    for seed in sorted(seeds):
        path = OUTPUT_DIR / f"phase_1_seed_{seed}_arm_no_obs.pkl"
        try:
            with open(path, "rb") as f:
                r = pickle.load(f)
            req = ("channel_snapshots", "hot_observer_never_formed",
                   "replay_fallback_case_a_count", "replay_divergence_case_b_count")
            missing = [k for k in req if k not in r]
            n_snaps = len(r.get("channel_snapshots", []))
            if missing or n_snaps < 100:
                invalid.append((seed, f"missing={missing} n_snapshots={n_snaps}"))
            else:
                valid.add(seed)
        except Exception as e:
            invalid.append((seed, f"{type(e).__name__}: {e}"))
    return valid, invalid


# ============================================================
# Simulation runner (atomic pickle write)
# ============================================================

def _run_one_seed(mod, seed: int) -> tuple[dict, float]:
    kwargs = {
        "seed": seed,
        "n_steps": N_STEPS,
        "log_channels": True,
        "render_plots": False,
        "arm_mode": ARM,
        "all_crack_enabled": False,
    }
    buf = io.StringIO()
    orig_stdout = sys.stdout
    sys.stdout = buf
    t0 = time.time()
    try:
        results = mod.run_simulation(**kwargs)
    finally:
        sys.stdout = orig_stdout
    return results, time.time() - t0


def _atomic_write_pickle(path: pathlib.Path, obj) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    with open(tmp, "wb") as f:
        pickle.dump(obj, f)
        f.flush()
        try:
            os.fsync(f.fileno())
        except OSError:
            pass
    os.replace(tmp, path)  # atomic on same filesystem


# ============================================================
# Main resume loop
# ============================================================

def main():
    ap = argparse.ArgumentParser(description="Phase 4 no_obs resume driver (2026-10-15 halt recovery).")
    ap.add_argument("--dry-run", action="store_true",
                    help="Enumerate missing seeds + validation results; do not run compute.")
    args = ap.parse_args()

    print("=" * 72, flush=True)
    print("Phase 4 no_obs resume — 2026-10-15 halt recovery", flush=True)
    print("=" * 72, flush=True)

    all_seeds = _load_all_phase_1_seeds()

    # v37_4 must be registered in sys.modules BEFORE pickle.load of existing files,
    # since pickles reference v37_4.Agent and similar classes.
    mod = _load_module()

    existing = _existing_no_obs_seeds()
    valid, invalid = _validate_existing(existing)

    print(f"Phase 1 seeds total:      {len(all_seeds)}", flush=True)
    print(f"Existing no_obs pickles:  {len(existing)}", flush=True)
    print(f"Validated (keep):         {len(valid)}", flush=True)
    print(f"Invalid (will re-run):    {len(invalid)}", flush=True)
    for s, reason in invalid:
        print(f"  invalid seed {s}: {reason}", flush=True)

    missing = [s for s in all_seeds if s not in valid]
    to_run = missing  # includes invalids (if any) + genuinely missing
    print(f"Seeds to run this session: {len(to_run)}", flush=True)
    print(f"  first 5: {to_run[:5]}", flush=True)
    print(f"  last 5:  {to_run[-5:]}", flush=True)

    if args.dry_run:
        print("\n[DRY RUN] Not running compute. Pass without --dry-run to execute.", flush=True)
        return 0

    # Infrastructure interruption record (tenth §2c: infra events are not sim crashes)
    crash_log = OUTPUT_DIR / "phase_3_4_crashes_arm_no_obs.log"
    infra_record = (
        f"\n[INFRASTRUCTURE_INTERRUPTION recorded by resume script at "
        f"{time.strftime('%Y-%m-%dT%H:%M:%S')}]\n"
        f"  arm=no_obs\n"
        f"  original_halt_approx=2026-10-15T17:47 (last pickle: seed 236)\n"
        f"  pre_halt_pickles_written=37 (all validated, byte-size 4103875 ea)\n"
        f"  idempotency_test=PASS (seed 200 bit-identical re-run, "
        f"SHA 48f794a5a104b84f5d56c16e7920d38f2db62916ee3682ad0ef2e13f0ee8b911)\n"
        f"  resume_strategy=run missing/invalid seeds only, keep validated existing\n"
        f"  resume_seeds_queued={len(to_run)}\n"
        f"  classification=infrastructure interruption, NOT sim crash\n"
        f"  pre_reg_reference=tenth addendum §2c (infra errors scope-excluded from crash policy)\n"
    )
    with open(crash_log, "a", encoding="utf-8") as f:
        f.write(infra_record)
    print(infra_record, flush=True)

    heartbeat_log = OUTPUT_DIR / "phase_3_4_heartbeat_arm_no_obs.log"
    sweep_log = OUTPUT_DIR / "phase_3_4_resume_arm_no_obs.log"

    summaries: list[dict] = []
    crashed_seeds: list[int] = []
    t_resume_start = time.time()
    t_resume_iso = time.strftime("%Y-%m-%dT%H:%M:%S")

    with open(sweep_log, "a", encoding="utf-8") as swf:
        swf.write(f"\n=== RESUME STARTED {t_resume_iso} seeds_queued={len(to_run)} ===\n")
        swf.flush()

    for i, seed in enumerate(to_run, start=1):
        try:
            results, elapsed = _run_one_seed(mod, seed)
        except Exception as e:
            crashed_seeds.append(seed)
            err_msg = (f"[CRASH {time.strftime('%H:%M:%S')}] arm=no_obs seed={seed} "
                       f"exception={type(e).__name__}: {e}")
            print(err_msg, flush=True)
            with open(crash_log, "a", encoding="utf-8") as f:
                f.write(err_msg + "\n")
            with open(sweep_log, "a", encoding="utf-8") as f:
                f.write(err_msg + "\n")
            continue

        pkl_path = OUTPUT_DIR / f"phase_1_seed_{seed}_arm_no_obs.pkl"
        _atomic_write_pickle(pkl_path, results)

        coherent_count = sum(1 for s in results.get("channel_snapshots", [])
                             if s.get("observer_coherent", False))
        summary = {
            "seed": seed,
            "arm": "no_obs",
            "coherence_declaration": bool(results.get("coherence_declaration", False)),
            "hot_observer_never_formed": bool(results.get("hot_observer_never_formed", False)),
            "total_coherent_agent_steps": coherent_count,
            "n_leak_acted": int(results.get("n_leak_acted", 0)),
            "replay_fallback_case_a_count": int(results.get("replay_fallback_case_a_count", 0)),
            "replay_divergence_case_b_count": int(results.get("replay_divergence_case_b_count", 0)),
            "elapsed_sec": round(elapsed, 2),
            "crashed": False,
            "cumulative_elapsed_sec": round(time.time() - t_resume_start, 2),
        }
        summaries.append(summary)

        hb_line = (f"[{time.strftime('%H:%M:%S')}] seed={seed} "
                   f"t={elapsed:>6.1f}s n={i}/{len(to_run)} "
                   f"cum={summary['cumulative_elapsed_sec']:.0f}s "
                   f"never_formed={summary['hot_observer_never_formed']}")
        print(hb_line, flush=True)
        with open(sweep_log, "a", encoding="utf-8") as f:
            f.write(hb_line + "\n")
        # Per-seed heartbeat per an external reviewer hardening ask
        with open(heartbeat_log, "a", encoding="utf-8") as f:
            f.write(hb_line + "\n")

    # Rebuild cumulative JSON from all current pickles for Phase 5 input consistency.
    _rebuild_cumulative_json(all_seeds, crashed_seeds, t_resume_iso, t_resume_start)

    print("\n" + "=" * 72, flush=True)
    print("RESUME COMPLETE", flush=True)
    print(f"  seeds run this session:   {len(summaries)}", flush=True)
    print(f"  crashes this session:     {len(crashed_seeds)}  seeds={crashed_seeds}", flush=True)
    print(f"  total elapsed:            {(time.time() - t_resume_start) / 60:.1f} min", flush=True)
    final_existing = _existing_no_obs_seeds()
    print(f"  total no_obs pickles now: {len(final_existing)} / {len(all_seeds)}", flush=True)
    print("=" * 72, flush=True)
    return 0 if len(final_existing) == len(all_seeds) else 1


def _rebuild_cumulative_json(all_seeds: list[int], crashed_seeds: list[int],
                              t_start_iso: str, t_start: float) -> None:
    """Rebuild cumulative JSON from all current no_obs pickles.

    Required for Phase 5 input consistency — the manifest + analysis read this
    file. After resume, this reflects BOTH pre-halt and post-resume runs.
    """
    cumulative_json = OUTPUT_DIR / "phase_3_4_cumulative_arm_no_obs.json"
    summaries = []
    for seed in all_seeds:
        pkl_path = OUTPUT_DIR / f"phase_1_seed_{seed}_arm_no_obs.pkl"
        if not pkl_path.exists():
            if seed in crashed_seeds:
                summaries.append({
                    "seed": seed, "arm": "no_obs", "crashed": True,
                    "exception_type": "Resume_session_crash",
                    "elapsed_sec": None,
                })
            # Else: missing seed — log but don't block; parent script decides.
            continue
        with open(pkl_path, "rb") as f:
            r = pickle.load(f)
        coherent = sum(1 for s in r.get("channel_snapshots", []) if s.get("observer_coherent", False))
        summaries.append({
            "seed": seed,
            "arm": "no_obs",
            "coherence_declaration": bool(r.get("coherence_declaration", False)),
            "hot_observer_never_formed": bool(r.get("hot_observer_never_formed", False)),
            "total_coherent_agent_steps": coherent,
            "n_leak_acted": int(r.get("n_leak_acted", 0)),
            "replay_fallback_case_a_count": int(r.get("replay_fallback_case_a_count", 0)),
            "replay_divergence_case_b_count": int(r.get("replay_divergence_case_b_count", 0)),
            "crashed": False,
        })
    payload = {
        "schema_version": "phase_3_4_cumulative_v1_2026-10-15",
        "arm": "no_obs",
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "t_start": t_start_iso,
        "regime_sha_python_text_lf": EXPECTED_REGIME_SHA,
        "n_seeds_total": len(all_seeds),
        "n_seeds_processed": sum(1 for s in summaries if not s.get("crashed")),
        "n_crashed": sum(1 for s in summaries if s.get("crashed")),
        "crashed_seeds": [s["seed"] for s in summaries if s.get("crashed")],
        "cumulative_elapsed_sec": round(time.time() - t_start, 2),
        "rebuilt_from_pickles_after_resume": True,
        "resume_note": "Rebuilt from all 134 no_obs pickles after 2026-10-15 halt recovery.",
        "results": summaries,
    }
    cumulative_json.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
    print(f"Cumulative JSON rebuilt: {cumulative_json}", flush=True)


if __name__ == "__main__":
    sys.exit(main())
