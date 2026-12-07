"""Phase 1 — HOT ONLY sweep per eighth addendum §Phase 1 (line 418) + a member of the Robinsons' review team 044.

Launch params (confirmed a member of the Robinsons' review team 044, 2026-10-14):
- Phase 1 scope: hot arm only (yoked/reactive/matched/no_obs run in subsequent phases)
- Seed pool: start at 200, scan ascending
- Stopping: K=40 coherent-declared seeds OR N=250 cap (seeds 200-449)
- Per-seed: 3000 steps, log_channels=True, trace_buffer captured for Phase 3
- LEAK_TEST_MODE=False (asserted at module load — hard halt if True)
- Output: phase_1_seed_<N>_arm_hot.pkl in phase_1_output_2026-10-14/
- Safety nets: wall-clock heartbeat every 10 seeds + cumulative-JSON every 25 seeds

Pre-reg references:
- Eighth addendum §Phase 1 (line 418): "hot runs starting at seed 200, stopping rule (K=40 coherent, cap 250)"
- Ninth addendum: Phase-1-launch SHA locked at 77b0097d...
- Fifth addendum §6: K>=40 coherence stopping rule, N=250 seed cap

v37.4 SHA at launch: 77b0097d95d61b8d5430b870a45889477e5006fc5443600aa6233456e8387f87
"""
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
OUTPUT_DIR = CRACK_DIR / "phase_1_output_2026-10-14"
OUTPUT_DIR.mkdir(exist_ok=True)

CUMULATIVE_JSON = OUTPUT_DIR / "phase_1_cumulative_results.json"
HEARTBEAT_LOG = OUTPUT_DIR / "phase_1_heartbeat.log"

SEED_START = 200
SEED_CAP_N = 250
K_COHERENT_TARGET = 40
N_STEPS = 3000
HEARTBEAT_INTERVAL = 10
CUMULATIVE_JSON_INTERVAL = 25

EXPECTED_REGIME_SHA = "77b0097d95d61b8d5430b870a45889477e5006fc5443600aa6233456e8387f87"


# ============================================================
# Load + verify module
# ============================================================

def _load_module():
    _spec = importlib.util.spec_from_file_location("v37_4", str(V37_4))
    mod = importlib.util.module_from_spec(_spec)
    # Register in sys.modules BEFORE exec_module so pickle can resolve
    # the Agent class's __module__='v37_4' at serialize/deserialize time.
    # Without this, pickle.dump raises PicklingError on Agent instances.
    sys.modules["v37_4"] = mod
    _spec.loader.exec_module(mod)
    return mod


def _verify_regime_sha():
    """Compute Python-text LF SHA and confirm matches ninth-addendum regime."""
    text = V37_4.read_text(encoding="utf-8").replace("\r\n", "\n").replace("\r", "\n")
    sha = hashlib.sha256(text.encode("utf-8")).hexdigest()
    if sha != EXPECTED_REGIME_SHA:
        raise RuntimeError(
            f"v37.4 SHA mismatch — regime drift detected.\n"
            f"  expected: {EXPECTED_REGIME_SHA}\n"
            f"  actual:   {sha}\n"
            f"Halting before compute wastes."
        )
    return sha


# ============================================================
# Per-seed hot run
# ============================================================

def _run_hot(mod, seed):
    """Run one hot sim on seed with trace capture. Returns results dict + elapsed."""
    buf = io.StringIO()
    orig = sys.stdout
    sys.stdout = buf
    trace_buffer: dict = {}
    t0 = time.time()
    try:
        results = mod.run_simulation(
            seed=seed,
            all_crack_enabled=True,
            n_steps=N_STEPS,
            arm_mode="hot",
            log_channels=True,
            render_plots=False,
            trace_buffer=trace_buffer,
        )
    finally:
        sys.stdout = orig
    elapsed = time.time() - t0
    return results, elapsed


def _seed_summary(seed, results, elapsed):
    """Build summary dict for one seed (for cumulative JSON + heartbeat)."""
    max_coh = max(
        (getattr(a.observer, "coherent_steps", 0) for a in results["final_agents"]),
        default=0,
    )
    coherent_count_this_seed = sum(
        1 for s in results.get("channel_snapshots", [])
        if s.get("observer_coherent", False)
    )
    return {
        "seed": seed,
        "coherence_declaration": bool(results.get("coherence_declaration", False)),
        "hot_observer_never_formed": bool(results.get("hot_observer_never_formed", False)),
        "max_coherent_steps_any_agent": int(max_coh),
        "total_coherent_agent_steps": coherent_count_this_seed,
        "n_leak_acted": int(results.get("n_leak_acted", 0)),
        "elapsed_sec": round(elapsed, 2),
    }


# ============================================================
# Cumulative JSON writer
# ============================================================

def _write_cumulative(summaries, coherent_count, seeds_processed, elapsed_total, t_start_iso):
    payload = {
        "schema_version": "phase_1_cumulative_v1_2026-10-14",
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "t_start": t_start_iso,
        "regime_sha_python_text_lf": EXPECTED_REGIME_SHA,
        "seed_start": SEED_START,
        "seed_cap_n": SEED_CAP_N,
        "k_coherent_target": K_COHERENT_TARGET,
        "n_steps_per_seed": N_STEPS,
        "seeds_processed": seeds_processed,
        "cumulative_coherent_count": coherent_count,
        "cumulative_elapsed_sec": round(elapsed_total, 2),
        "mean_sec_per_seed": round(elapsed_total / seeds_processed, 2) if seeds_processed else 0.0,
        "results": summaries,
    }
    CUMULATIVE_JSON.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")


# ============================================================
# Main
# ============================================================

def main():
    print("=" * 72, flush=True)
    print("PHASE 1 — HOT ONLY sweep (eighth addendum §Phase 1 + a member of the Robinsons' review team 044)", flush=True)
    print("=" * 72, flush=True)

    sha = _verify_regime_sha()
    print(f"regime SHA verified: {sha}", flush=True)

    mod = _load_module()
    assert mod.LEAK_TEST_MODE is False, (
        f"LEAK_TEST_MODE must be False for production Phase 1 compute. "
        f"Current: {mod.LEAK_TEST_MODE!r}. HALTING."
    )
    print(f"LEAK_TEST_MODE: {mod.LEAK_TEST_MODE} (production regime)", flush=True)

    print(f"\nSeed range: {SEED_START} → {SEED_START + SEED_CAP_N - 1} (cap {SEED_CAP_N})", flush=True)
    print(f"Stopping: K={K_COHERENT_TARGET} coherent-declared OR cap reached", flush=True)
    print(f"Per-seed: {N_STEPS} steps, log_channels=True, trace_buffer captured", flush=True)
    print(f"Output: {OUTPUT_DIR}", flush=True)
    print("", flush=True)

    coherent_count = 0
    seeds_processed = 0
    summaries: list[dict] = []
    t_start = time.time()
    t_start_iso = time.strftime("%Y-%m-%dT%H:%M:%S")

    for seed in range(SEED_START, SEED_START + SEED_CAP_N):
        results, elapsed = _run_hot(mod, seed)
        summary = _seed_summary(seed, results, elapsed)

        # Save per-seed pickle
        pkl_path = OUTPUT_DIR / f"phase_1_seed_{seed}_arm_hot.pkl"
        with open(pkl_path, "wb") as f:
            pickle.dump(results, f)

        seeds_processed += 1
        if summary["coherence_declaration"]:
            coherent_count += 1

        summary["cumulative_coherent_count"] = coherent_count
        summary["cumulative_elapsed_sec"] = round(time.time() - t_start, 2)
        summaries.append(summary)

        # Line-per-seed progress — one short line, easy to grep
        marker = "COH" if summary["coherence_declaration"] else "---"
        print(
            f"  seed {seed:>4} [{marker}] "
            f"max_coh={summary['max_coherent_steps_any_agent']:>4}  "
            f"total_coh_steps={summary['total_coherent_agent_steps']:>5}  "
            f"never_formed={summary['hot_observer_never_formed']!s:<5}  "
            f"t={elapsed:>5.1f}s  "
            f"K={coherent_count}/{K_COHERENT_TARGET}  "
            f"n={seeds_processed}/{SEED_CAP_N}",
            flush=True,
        )

        # Heartbeat
        if seeds_processed % HEARTBEAT_INTERVAL == 0:
            msg = (f"[heartbeat {time.strftime('%H:%M:%S')}] "
                   f"n={seeds_processed} K={coherent_count}/{K_COHERENT_TARGET} "
                   f"elapsed={time.time() - t_start:.1f}s "
                   f"mean/seed={((time.time() - t_start) / seeds_processed):.1f}s")
            print(msg, flush=True)
            with open(HEARTBEAT_LOG, "a", encoding="utf-8") as f:
                f.write(msg + "\n")

        # Cumulative JSON write
        if seeds_processed % CUMULATIVE_JSON_INTERVAL == 0:
            _write_cumulative(summaries, coherent_count, seeds_processed, time.time() - t_start, t_start_iso)
            print(f"  [cumulative JSON written: {seeds_processed} seeds]", flush=True)

        # Stopping rule
        if coherent_count >= K_COHERENT_TARGET:
            print(f"\n*** STOP: K={K_COHERENT_TARGET} coherent-declared reached at seed {seed} ***", flush=True)
            break
    else:
        print(f"\n*** STOP: N={SEED_CAP_N} cap reached without K={K_COHERENT_TARGET} coherent ***", flush=True)

    # Final cumulative write (always, regardless of interval)
    _write_cumulative(summaries, coherent_count, seeds_processed, time.time() - t_start, t_start_iso)

    print("\n" + "=" * 72, flush=True)
    print(f"PHASE 1 COMPLETE", flush=True)
    print(f"  seeds processed: {seeds_processed}", flush=True)
    print(f"  coherent-declared: {coherent_count}", flush=True)
    print(f"  total elapsed: {(time.time() - t_start) / 60:.1f} min", flush=True)
    print(f"  output: {OUTPUT_DIR}", flush=True)
    print(f"  cumulative JSON: {CUMULATIVE_JSON}", flush=True)
    print("=" * 72, flush=True)

    return 0 if coherent_count >= K_COHERENT_TARGET else 1


if __name__ == "__main__":
    sys.exit(main())
