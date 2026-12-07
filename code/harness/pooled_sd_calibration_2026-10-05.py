"""Pooled SD Calibration for Stage 2 primary outcome metric threshold.

Computes pooled SD across no_obs seeds for three candidate outcome metrics
so the fifth pre-reg addendum can lock a concrete 0.3*pooled_sd threshold.

Primary (Harley 2026-10-05):        cumulative burn-rate excess integral
Secondary:                          terminal mean C
Exploratory (iff base rate 20-80%): population survival

Guardrails (Harley 2026-10-05):
  - no_obs arm ONLY (control arm; computing variance here reveals nothing
    about the architectural effect)
  - Does NOT read any hot-arm outcome
  - Seeds 100-149 (same as Stage 1 v2 no_obs; outcome data NOT previously
    computed - the v2 JSON only contains channel-delta mu/sigma, not these
    terminal-state quantities)
  - Stage 2 compute will run on fresh seeds 200-249 per Harley's second
    guardrail - keeps the test seeds clean of any outcome known at pre-reg
    time.
"""
from __future__ import annotations
import importlib.util
import io
import json
import statistics
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

CODE_VERSIONS = Path(
    r"CODE_VERSIONS_DIR"
)
V37_3_1 = CODE_VERSIONS / "v37.3.1_structural_metacognition_arm_harness.py"
sys.path.insert(0, str(CODE_VERSIONS))

_spec = importlib.util.spec_from_file_location("v37_3_1", str(V37_3_1))
mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mod)

BURN_RATE_BASELINE = mod.BURN_RATE_BASELINE
INITIAL_AGENTS = mod.INITIAL_AGENTS
STAGE_1_STEPS = 3000
SEEDS = list(range(100, 150))

OUT_PATH = Path(
    r"CRACK_DIR\pooled_sd_calibration_2026-10-05.json"
)


def run_no_obs(seed):
    """Run one no_obs-arm simulation; return per-seed outcome tuple.

    Returns:
        burn_excess_integral: sum over all channel_snapshots of
                              max(0, actual_burn_rate - BURN_RATE_BASELINE)
        terminal_mean_C:      mean C across final agents (NaN if none)
        final_pop_count:      len(final_agents) at run end
    """
    _buf = io.StringIO()
    _orig = sys.stdout
    sys.stdout = _buf
    try:
        res = mod.run_simulation(
            seed=seed,
            all_crack_enabled=False,
            n_steps=STAGE_1_STEPS,
            log_channels=True,
            render_plots=False,
        )
    finally:
        sys.stdout = _orig

    integral = 0.0
    for snap in res["channel_snapshots"]:
        excess = snap["actual_burn_rate"] - BURN_RATE_BASELINE
        if excess > 0:
            integral += excess

    final_agents = res["final_agents"]
    if final_agents:
        terminal_C = sum(a.C for a in final_agents) / len(final_agents)
    else:
        terminal_C = float("nan")

    final_pop = len(final_agents)
    return integral, terminal_C, final_pop


def stats(name, xs):
    mu = statistics.mean(xs)
    sd = statistics.stdev(xs) if len(xs) > 1 else 0.0
    return {
        "metric": name,
        "mean": mu,
        "stdev": sd,
        "n": len(xs),
        "threshold_0_3_sd": 0.3 * sd,
        "per_seed": xs,
    }


def main():
    integrals = []
    terminal_Cs = []
    final_pops = []
    for i, seed in enumerate(SEEDS):
        print(f"[SD calib] Seed {seed} ({i+1}/{len(SEEDS)}): no_obs run...", flush=True)
        integral, tC, pop = run_no_obs(seed)
        integrals.append(integral)
        terminal_Cs.append(tC)
        final_pops.append(pop)
        print(
            f"    burn_excess_integral={integral:.3f}  terminal_C={tC:.4f}  final_pop={pop}",
            flush=True,
        )

    out = {
        "date": "2026-10-05",
        "purpose": "Compute 0.3*pooled_sd thresholds for Stage 2 primary + secondary + exploratory outcomes. Fresh fifth pre-reg addendum will cite these concrete numbers.",
        "guardrail_1": "no_obs arm only (control arm). Does not read any hot-arm outcomes.",
        "guardrail_2": "Stage 2 compute WILL use fresh seeds 200-249 (not these 100-149) to keep test seeds clean of pre-reg-time outcome visibility.",
        "seeds": SEEDS,
        "n_seeds": len(SEEDS),
        "sim_steps": STAGE_1_STEPS,
        "burn_rate_baseline": BURN_RATE_BASELINE,
        "initial_agents": INITIAL_AGENTS,
        "candidates": {
            "primary_burn_excess_integral": stats("burn_excess_integral", integrals),
            "secondary_terminal_mean_C": stats("terminal_mean_C", terminal_Cs),
            "exploratory_final_population": stats("final_population", final_pops),
        },
    }
    OUT_PATH.write_text(json.dumps(out, indent=2))
    print(f"\nWrote: {OUT_PATH}", flush=True)
    print(f"\n[Summary]")
    for key, s in out["candidates"].items():
        print(
            f"  {key}: mean={s['mean']:.4f}  sd={s['stdev']:.4f}  threshold(0.3*sd)={s['threshold_0_3_sd']:.4f}",
            flush=True,
        )


if __name__ == "__main__":
    main()
