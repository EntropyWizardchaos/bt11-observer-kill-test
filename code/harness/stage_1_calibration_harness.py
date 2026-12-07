"""Stage 1 Calibration Harness — v0.1.

Loads v37.3.1 via importlib, runs paired-same-seed hot + no_obs arms,
computes per-channel deltas per (seed, step), writes locked calibration
JSON with content-hash surrogate for git SHA.

Per stage_1_harness_build_spec.md + Robinson review 2026-07-17 ratification amendments:
  - Field name: code_sha_v37_3_1 (not git_sha_v37_3) — surrogate scheme.
  - Hash covers v37.3.1 + observer.py in named order (sha_files_in_order).
  - SACRIFICE_TEST_STEP = 2500 (locked in JSON, Stage 2 must match).
  - Dry-run gate must verify sacrifice event before SACRIFICE_TEST_STEP.

Baseline method (a): paired same-seed. the Robinsons' review team ratified in letter 012.
Each seed produces two runs (hot arm all crack_enabled=True; no_obs arm
all crack_enabled=False). Same seed → same trauma sequence.
"""
from __future__ import annotations

import importlib.util
import json
import math
import sys
import io
import hashlib
import statistics
from pathlib import Path
from datetime import date

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


# ---------------------------------------------------------------------------
# Locate v37.3.1 + observer, load via importlib (module name has periods)
# ---------------------------------------------------------------------------
CODE_VERSIONS = Path(
    r"CODE_VERSIONS_DIR"
)
V37_3_1 = CODE_VERSIONS / "v37.3.1_structural_metacognition_arm_harness.py"
OBSERVER = CODE_VERSIONS / "observer.py"

# So `from observer import ...` works inside v37.3.1
sys.path.insert(0, str(CODE_VERSIONS))

_spec = importlib.util.spec_from_file_location("v37_3_1", str(V37_3_1))
mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mod)


# ---------------------------------------------------------------------------
# Stage 1 constants — LOCKED per stage_1_harness_build_spec.md
# ---------------------------------------------------------------------------
N_SEEDS = 20
STAGE_1_STEPS = 3000            # Robinson review 2026-07-17 provisionally ratified
SACRIFICE_TEST_STEP = 2500      # Robinson review 2026-07-17 amendment (audit fix S6)
MEMOIR_FLOOR_N = 10             # Third addendum 2026-10-04 Catch 3:
                                # if n_memoir_hot < MEMOIR_FLOOR_N OR
                                # n_memoir_no_obs < MEMOIR_FLOOR_N at Stage 1
                                # close, Channel 5 is 'not estimable' and
                                # Stage 2 matched applies zero memoir offset.

# Fourth addendum 2026-10-04: Stage 1 v2 constants for the N=50 fresh-seeds run.
# N=20 at seeds 0-19 returned insufficient resolution; v2 runs 50 fresh seeds
# (100-149, non-overlapping with any prior diagnostic) to avoid optional-stopping
# shape. recovery_rate pre-declared OUT of kill criterion (same handling as
# memoir got for its floor rule). Path 1 primary + Path 2 secondary both locked
# in the fourth pre-reg addendum before this run.
STAGE_1_V2_N = 50
STAGE_1_V2_SEEDS = list(range(100, 150))
STAGE_1_V2_KILL_CRITERION_CHANNELS = ['burn_decay', 'sacrifice_timing', 'D_caution']
STAGE_1_V2_CHANNELS_EXCLUDED_FROM_KILL = ['recovery_rate', 'memoir']
# 2026-10-04: v37.3.1's canonicalize_observer_channels writes TWO refusal
# fields to channel_snapshots:
#   refusal_prob_canonical     — at SACRIFICE_COHERENCE_COST (0.04), USED BY KILL CRITERION
#   refusal_prob_ref_cost_0_1  — at cost=0.1, DIAGNOSTIC ONLY, excluded from kill criterion
# See stage_1_prereg_second_addendum_2026-10-04.md for the semantic change.
# Legacy CANONICAL_SACRIFICE_COST constant retained for backward-compat with
# any old reader; no longer used in compute_paired_deltas or JSON write.
CANONICAL_SACRIFICE_COST = 0.1  # legacy, see note above

# Files whose content hashes together form the code-state SHA surrogate.
# Order matters — documented in JSON as sha_files_in_order.
CODE_HASH_FILES = [V37_3_1, OBSERVER]


# ---------------------------------------------------------------------------
# Arm runner — call-site stdout redirection keeps run_simulation() clean
# ---------------------------------------------------------------------------
def run_arm_silently(seed, all_crack_enabled, n_steps=STAGE_1_STEPS):
    """Run one arm under redirected stdout. Returns results dict."""
    _saved = sys.stdout
    sys.stdout = io.StringIO()
    try:
        return mod.run_simulation(
            seed=seed,
            all_crack_enabled=all_crack_enabled,
            n_steps=n_steps,
            log_channels=True,
            render_plots=False,
        )
    finally:
        sys.stdout = _saved


# ---------------------------------------------------------------------------
# Paired delta computation
# ---------------------------------------------------------------------------
def compute_paired_deltas(hot_runs, no_obs_runs):
    """For each (seed, step), average channel value across live agents in
    each arm, take hot - no_obs. Aggregate over all (seed, step) pairs.
    Channel 5 (memoir): mean quality delta across per-transition events."""
    # Primary (per third addendum 2026-10-04 Catch 2): all (seed, step) tuples.
    delta_burn_decay = []
    delta_sacrifice_timing = []
    delta_D_caution = []
    delta_recovery_rate = []

    # Secondary: coherent-only subset. Pair (seed, step) counts in these lists
    # ONLY IF any hot-arm snapshot at that step has observer_coherent=True.
    # EXCLUDED from kill criterion per third addendum.
    delta_burn_decay_coh = []
    delta_sacrifice_timing_coh = []
    delta_D_caution_coh = []
    delta_recovery_rate_coh = []

    for hot, no_obs in zip(hot_runs, no_obs_runs):
        hot_by_step = {}
        no_by_step = {}
        for snap in hot['channel_snapshots']:
            hot_by_step.setdefault(snap['step'], []).append(snap)
        for snap in no_obs['channel_snapshots']:
            no_by_step.setdefault(snap['step'], []).append(snap)
        common_steps = sorted(set(hot_by_step) & set(no_by_step))
        for step in common_steps:
            h = hot_by_step[step]
            n = no_by_step[step]
            if not h or not n:
                continue
            d_burn = (statistics.mean(s['burn_decay_multiplier'] for s in h) -
                      statistics.mean(s['burn_decay_multiplier'] for s in n))
            d_sac = (statistics.mean(s['refusal_prob_canonical'] for s in h) -
                     statistics.mean(s['refusal_prob_canonical'] for s in n))
            d_dcaut = (statistics.mean(s['D_caution'] for s in h) -
                       statistics.mean(s['D_caution'] for s in n))
            d_rec = (statistics.mean(s['trauma_decay_exponent'] for s in h) -
                     statistics.mean(s['trauma_decay_exponent'] for s in n))
            delta_burn_decay.append(d_burn)
            delta_sacrifice_timing.append(d_sac)
            delta_D_caution.append(d_dcaut)
            delta_recovery_rate.append(d_rec)
            # Coherent-only: this (seed, step) qualifies if any hot snapshot has
            # observer_coherent=True at that step.
            if any(s.get('observer_coherent') for s in h):
                delta_burn_decay_coh.append(d_burn)
                delta_sacrifice_timing_coh.append(d_sac)
                delta_D_caution_coh.append(d_dcaut)
                delta_recovery_rate_coh.append(d_rec)

    def _stats(vals, label):
        if not vals:
            return {f'mu_{label}': None, f'sigma_{label}': None, f'n_{label}': 0}
        return {
            f'mu_{label}': statistics.mean(vals),
            f'sigma_{label}': statistics.stdev(vals) if len(vals) > 1 else 0.0,
            f'n_{label}': len(vals),
        }

    out = {}
    # Primary
    out.update(_stats(delta_burn_decay, 'burn_decay'))
    out.update(_stats(delta_sacrifice_timing, 'sacrifice_timing'))
    out.update(_stats(delta_D_caution, 'D_caution'))
    out.update(_stats(delta_recovery_rate, 'recovery_rate'))
    # Secondary (coherent-only, excluded from kill criterion)
    out.update(_stats(delta_burn_decay_coh, 'burn_decay_coherent_only'))
    out.update(_stats(delta_sacrifice_timing_coh, 'sacrifice_timing_coherent_only'))
    out.update(_stats(delta_D_caution_coh, 'D_caution_coherent_only'))
    out.update(_stats(delta_recovery_rate_coh, 'recovery_rate_coherent_only'))
    out['coherent_only_definition'] = (
        'Per third addendum 2026-10-04 Catch 2: coherent-only subset includes '
        '(seed, step) tuples where at least one hot-arm snapshot at that step '
        'has observer_coherent=True. EXCLUDED from kill criterion.'
    )

    # Channel 5 — per-transition memoir quality.
    # Third addendum 2026-10-04 Catch 3: pre-declared floor of MEMOIR_FLOOR_N
    # events per arm. Below floor, Channel 5 is 'not estimable' and Stage 2
    # matched applies zero memoir offset. Kill criterion is on sacrifice
    # outcomes (Channel 2) and is unaffected by memoir estimability.
    hot_qualities = [e['quality'] for r in hot_runs for e in r['memoir_events']]
    no_qualities = [e['quality'] for r in no_obs_runs for e in r['memoir_events']]
    out['n_memoir_hot'] = len(hot_qualities)
    out['n_memoir_no_obs'] = len(no_qualities)
    out['memoir_floor_n'] = MEMOIR_FLOOR_N
    floor_met = (len(hot_qualities) >= MEMOIR_FLOOR_N and
                 len(no_qualities) >= MEMOIR_FLOOR_N)
    out['memoir_estimable'] = floor_met
    if floor_met:
        out['mu_memoir'] = statistics.mean(hot_qualities) - statistics.mean(no_qualities)
        # v0.1: pooled std of the two populations (unpaired); v0.2 refines to per-transition pairing
        out['sigma_memoir'] = math.sqrt(
            (statistics.stdev(hot_qualities) ** 2 if len(hot_qualities) > 1 else 0.0) +
            (statistics.stdev(no_qualities) ** 2 if len(no_qualities) > 1 else 0.0)
        )
    else:
        # Below floor: null the point estimates; Stage 2 matched will apply 0 offset.
        out['mu_memoir'] = None
        out['sigma_memoir'] = None

    return out


# ---------------------------------------------------------------------------
# Hashes (SHA surrogates for the git-repo-free environment)
# ---------------------------------------------------------------------------
def code_content_hash(paths):
    """SHA-256 of the concatenated bytes of `paths` in given order.
    Robinson review 2026-07-17 amendment: covers v37.3.1 + observer.py, since
    observer.py carries τ=0.0106 and the compound gate — any change
    invalidates the calibration just as much as v37.3.1 changes."""
    h = hashlib.sha256()
    for p in paths:
        with open(p, 'rb') as f:
            for chunk in iter(lambda: f.read(65536), b''):
                h.update(chunk)
    return h.hexdigest()


def dependency_lockfile_hash():
    """No requirements.txt in this env. Surrogate: hash of lang + major
    deps versions. Documents the actual runtime under which Stage 1 ran."""
    import jax
    import numpy as np
    try:
        import pytest
        pytest_ver = pytest.__version__
    except ImportError:
        pytest_ver = "not-installed"
    signature = (
        f"python:{sys.version.split()[0]}"
        f"|jax:{jax.__version__}"
        f"|numpy:{np.__version__}"
        f"|pytest:{pytest_ver}"
    )
    return {
        "hash": hashlib.sha256(signature.encode('utf-8')).hexdigest(),
        "scheme": "sha256_of_language_and_major_deps_signature",
        "signature": signature,
    }


# ---------------------------------------------------------------------------
# Dry-run gate (review-required)
# ---------------------------------------------------------------------------
def verify_sacrifice_gate(hot_runs, sacrifice_test_step=SACRIFICE_TEST_STEP):
    """At least one sacrifice event in hot arm must fire before
    SACRIFICE_TEST_STEP. Else STOP — DV undefined."""
    hits = []
    for i, r in enumerate(hot_runs):
        for entry in r.get('sacrifice_log', []):
            # sacrifice_log entries may be dicts (post-v37.3.1) or tuples (legacy)
            if isinstance(entry, dict):
                step = entry.get('step')
            elif isinstance(entry, (list, tuple)) and entry:
                step = entry[0] if isinstance(entry[0], int) else None
            else:
                step = None
            if step is not None and step < sacrifice_test_step:
                hits.append((i, step))
    passed = len(hits) > 0
    if passed:
        return True, f"{len(hits)} sacrifice event(s) before step {sacrifice_test_step}: first at seed_idx={hits[0][0]}, step={hits[0][1]}"
    return False, f"no sacrifice event before step {sacrifice_test_step} across {len(hot_runs)} hot run(s)"


# ---------------------------------------------------------------------------
# Dry-run pair (N=1)
# ---------------------------------------------------------------------------
def dry_run_pair(seed=0, n_steps=STAGE_1_STEPS):
    """One paired hot+no_obs run at given seed."""
    print(f"[dry-run] seed={seed} n_steps={n_steps} hot arm...")
    hot = run_arm_silently(seed, all_crack_enabled=True, n_steps=n_steps)
    print(f"[dry-run] seed={seed} n_steps={n_steps} no_obs arm...")
    no_obs = run_arm_silently(seed, all_crack_enabled=False, n_steps=n_steps)
    return hot, no_obs


# ---------------------------------------------------------------------------
# Real N=20+20 run — writes locked JSON
# ---------------------------------------------------------------------------
def main_real_run():
    """N=20+20 real run. Should ONLY be called after dry-run gate passes
    AND after harness code review by the Robinsons' review team or another audit voice."""
    seeds = list(range(N_SEEDS))
    hot_runs = []
    no_obs_runs = []
    for s in seeds:
        print(f"[real run] Seed {s}/{N_SEEDS - 1}: hot arm...")
        hot_runs.append(run_arm_silently(s, all_crack_enabled=True))
        print(f"[real run] Seed {s}/{N_SEEDS - 1}: no_obs arm...")
        no_obs_runs.append(run_arm_silently(s, all_crack_enabled=False))

    passed, reason = verify_sacrifice_gate(hot_runs)
    if not passed:
        print(f"REAL-RUN GATE FAILED: {reason}")
        print("Aborting before JSON lock.")
        sys.exit(2)

    stats = compute_paired_deltas(hot_runs, no_obs_runs)
    dep_info = dependency_lockfile_hash()
    calibration = {
        "date": str(date.today()),
        "code_sha_v37_3_1": code_content_hash(CODE_HASH_FILES),
        "sha_files_in_order": [str(p.name) for p in CODE_HASH_FILES],
        "sha_scheme": "sha256_content_surrogate",
        "dependency_lockfile_hash": dep_info["hash"],
        "dependency_lockfile_scheme": dep_info["scheme"],
        "dependency_lockfile_signature": dep_info["signature"],
        "sim_length_steps": STAGE_1_STEPS,
        "sacrifice_test_step": SACRIFICE_TEST_STEP,
        "baseline_definition_method": "paired_same_seed",
        "baseline_tolerance_epsilon": None,
        "seed_list_hot": seeds,
        "seed_list_no_observer": seeds,
        "ch2_operational_cost_used_for_kill_criterion": float(mod.SACRIFICE_COHERENCE_COST),
        "ch2_diagnostic_ref_cost": 0.1,
        "ch2_diagnostic_field_excluded_from_kill": "refusal_prob_ref_cost_0_1",
        **stats,
    }
    out = Path(r"CRACK_DIR") / f"matched_perturbation_calibration_locked_{date.today()}.json"
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(calibration, f, indent=2, default=str)
    print(f"Wrote calibration JSON: {out}")
    print(f"code_sha_v37_3_1: {calibration['code_sha_v37_3_1']}")
    return calibration


# ---------------------------------------------------------------------------
# Stage 1 v2 — N=50 fresh seeds (100-149). Fourth addendum 2026-10-04.
# ---------------------------------------------------------------------------
def main_real_run_v2():
    """N=50 fresh-seeds real run. Pre-registered in fourth addendum
    2026-10-04. Seeds 100-149 chosen to be non-overlapping with any prior
    diagnostic (D2 used 20-39, D2b used 20-39, Stage 1 v1 used 0-19). The
    recovery_rate channel is excluded from the kill criterion by pre-reg,
    along with memoir (per the floor rule).

    Writes to a differently-named JSON than main_real_run so v1 result
    is preserved in the record.
    """
    seeds = list(STAGE_1_V2_SEEDS)
    assert len(seeds) == STAGE_1_V2_N, f"seed-list length mismatch: {len(seeds)} vs {STAGE_1_V2_N}"
    hot_runs = []
    no_obs_runs = []
    for s in seeds:
        print(f"[real run v2] Seed {s} ({seeds.index(s) + 1}/{STAGE_1_V2_N}): hot arm...")
        hot_runs.append(run_arm_silently(s, all_crack_enabled=True))
        print(f"[real run v2] Seed {s} ({seeds.index(s) + 1}/{STAGE_1_V2_N}): no_obs arm...")
        no_obs_runs.append(run_arm_silently(s, all_crack_enabled=False))

    passed, reason = verify_sacrifice_gate(hot_runs)
    if not passed:
        print(f"REAL-RUN V2 GATE FAILED: {reason}")
        print("Aborting before JSON lock.")
        sys.exit(2)

    stats = compute_paired_deltas(hot_runs, no_obs_runs)
    dep_info = dependency_lockfile_hash()
    calibration = {
        "date": str(date.today()),
        "stage_1_version": "v2_n50_fresh_seeds",
        "pre_registration": "stage_1_prereg_fourth_addendum_2026-10-04.md",
        "code_sha_v37_3_1": code_content_hash(CODE_HASH_FILES),
        "sha_files_in_order": [str(p.name) for p in CODE_HASH_FILES],
        "sha_scheme": "sha256_content_surrogate",
        "dependency_lockfile_hash": dep_info["hash"],
        "dependency_lockfile_scheme": dep_info["scheme"],
        "dependency_lockfile_signature": dep_info["signature"],
        "sim_length_steps": STAGE_1_STEPS,
        "sacrifice_test_step": SACRIFICE_TEST_STEP,
        "baseline_definition_method": "paired_same_seed",
        "baseline_tolerance_epsilon": None,
        "seed_list_hot": seeds,
        "seed_list_no_observer": seeds,
        "ch2_operational_cost_used_for_kill_criterion": float(mod.SACRIFICE_COHERENCE_COST),
        "ch2_diagnostic_ref_cost": 0.1,
        "ch2_diagnostic_field_excluded_from_kill": "refusal_prob_ref_cost_0_1",
        "kill_criterion_channels": STAGE_1_V2_KILL_CRITERION_CHANNELS,
        "channels_excluded_from_kill_criterion": STAGE_1_V2_CHANNELS_EXCLUDED_FROM_KILL,
        "recovery_rate_exclusion_reason": (
            "Fourth addendum 2026-10-04: v1 run yielded μ_recovery_rate=+0.00056, "
            "σ=0.00693. Required N to resolve sign at α=0.05 ≈ 600 seeds — impractical. "
            "Pre-registered OUT of kill criterion before this v2 run."
        ),
        "secondary_analysis_coherent_only": {
            "declared_before_run": True,
            "status": "exploratory",
            "scope": "conditional on observer coherence declared at the (seed, step)",
            "expected_n_coherent_seeds_at_25pct_base_rate": 12,
            "note": "May stay underpowered. Declared here so neither primary nor secondary can be chosen post-hoc."
        },
        **stats,
    }
    out = Path(r"CRACK_DIR") / f"matched_perturbation_calibration_locked_v2_n50_{date.today()}.json"
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(calibration, f, indent=2, default=str)
    print(f"Wrote v2 calibration JSON: {out}")
    print(f"code_sha_v37_3_1: {calibration['code_sha_v37_3_1']}")
    return calibration


# ---------------------------------------------------------------------------
# Entry: dry-run gate only. Real run is manual.
# ---------------------------------------------------------------------------
if __name__ == '__main__':
    print("=" * 74)
    print("STAGE 1 CALIBRATION HARNESS — DRY-RUN GATE")
    print("=" * 74)
    print(f"  STAGE_1_STEPS       = {STAGE_1_STEPS}")
    print(f"  SACRIFICE_TEST_STEP = {SACRIFICE_TEST_STEP}")
    print(f"  N_SEEDS             = {N_SEEDS} (dry-run uses seed=0 only)")
    print()

    hot, no_obs = dry_run_pair(seed=0)

    print("\n--- Sacrifice gate ---")
    passed, reason = verify_sacrifice_gate([hot])
    print(f"  {'PASS' if passed else 'FAIL'} — {reason}")

    print("\n--- Snapshot counts ---")
    print(f"  Hot   channel_snapshots: {len(hot['channel_snapshots'])} rows")
    print(f"  Hot   memoir_events:     {len(hot['memoir_events'])}")
    print(f"  Hot   sacrifice_log:     {len(hot.get('sacrifice_log', []))}")
    print(f"  Hot   final_agents:      {len(hot['final_agents'])}")
    print(f"  NoObs channel_snapshots: {len(no_obs['channel_snapshots'])} rows")
    print(f"  NoObs memoir_events:     {len(no_obs['memoir_events'])}")
    print(f"  NoObs sacrifice_log:     {len(no_obs.get('sacrifice_log', []))}")
    print(f"  NoObs final_agents:      {len(no_obs['final_agents'])}")

    if not passed:
        print("\n*** STOP: sacrifice gate failed. Do NOT proceed to real run. ***")
        sys.exit(1)

    # Test delta computation on N=1
    print("\n--- N=1 delta stats (sanity check) ---")
    deltas = compute_paired_deltas([hot], [no_obs])
    for k, v in deltas.items():
        print(f"  {k}: {v}")

    print("\n--- Hashes (for locked JSON) ---")
    print(f"  code_sha_v37_3_1:     {code_content_hash(CODE_HASH_FILES)}")
    dep_info = dependency_lockfile_hash()
    print(f"  deps signature:       {dep_info['signature']}")
    print(f"  deps hash:            {dep_info['hash']}")

    print("\n" + "=" * 74)
    print("Dry-run gate PASSED. Real run (N=20+20) NOT auto-started.")
    print("To execute the real run and lock the JSON:")
    print("  python -c \"from stage_1_calibration_harness import main_real_run; main_real_run()\"")
    print("=" * 74)
