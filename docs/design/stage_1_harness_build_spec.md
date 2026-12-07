# Stage 1 Harness Build Spec

**Date:** 2026-07-17 (initial), 2026-07-18 (the Robinsons' review team ratification amendments folded in)
**Author:** the Robinsons' review team, with the Robinsons' review team ratification pass 2026-07-17
**For:** Whoever picks up the Stage 1 arm-harness build next session — the Robinsons' review team, a future a member of the Robinsons' review team, or Harley if he wants to have another Claude take the swing.

**Context:** Robinson review 013 lifted cosig on `stage_2_validation_design.md` on 2026-07-16. Everyone (the Robinsons' review team, the reseed briefing, a Robinson reviewer's handoff) treated Stage 1 execution as "spin up when compute allocated." Reaching into it 2026-07-17, a member of the Robinsons' review team found that **the arm harness described by the design has never been implemented.** v37.3's `if __name__ == '__main__':` runs a one-world paired-cohort sim, not the two-separate-worlds structure Stage 1 needs. Everything below is what I learned by reaching that the next builder shouldn't have to re-derive.

**Ratification (from `the Robinsons' review files/a Robinsons review memo the Robinsons' review team ratified both open questions with amendments (content-hash surrogate approved with field-name and file-scope amendments; STAGE_1_STEPS=3000 provisionally ratified with SACRIFICE_TEST_STEP condition). the Robinsons' review team also caught a gap a member of the Robinsons' review team didn't flag: SACRIFICE_TEST_STEP is referenced in the design doc's kill criterion but never defined. All three amendments folded into the sections below.

---

## What the design specifies (from `stage_2_validation_design.md` §Stage 1)

- **N = 20 seeds per arm.** Two arms in Stage 1: `hot_observer` and `no_observer`.
- **Baseline method: (a) paired same-seed** (the Robinsons' review team ratified in letter 012). Same seed → two runs — one arm all crack_enabled=True, one arm all crack_enabled=False. Deltas per-step within seed-matched pairs.
- **Four per-step channel deltas** (channels 1–4):
  - `delta_burn_decay[t] = burn_decay_hot[t] − burn_decay_baseline[t]`
  - `delta_sacrifice_timing[t] = P_refuse_hot[t] − P_refuse_baseline[t]`
  - `delta_D_caution[t] = D_threshold_hot[t] − D_threshold_baseline[t]`
  - `delta_recovery_rate[t] = recovery_hot[t] − recovery_baseline[t]`
- **One per-transition delta** (channel 5): `delta_memoir[transition] = memoir_quality_hot − memoir_quality_baseline`
- **Locked JSON** at `Seeds/The Crack/matched_perturbation_calibration_locked_<DATE>.json` — schema at design doc line 222.

## What v37.3 currently is

- 2861 lines. `if __name__ == '__main__':` at line 2038 runs the sim as an interactive one-world sim: agents A/B paired (crack_enabled=True/False respectively) in the SAME world.
- Heavy module-level state during `__main__`: agents list, cultural_memory, collective_memory, counters, memoirs, logs, JAX PRNG key, recovery_tracker, mentor_council, trauma_scheduler.
- All observer wiring per compound gate refactor (July 14) is in place. `is_coherent()`, `check_coherence_gate()`, `burn_decay_multiplier_from_observer()`, `refusal_probability_from_observer()`, `trauma_decay_exponent_from_observer()`, `observer_quality_bonus()` all imported at lines 156–172.
- Observer forms per-agent when `crack_enabled=True` AND sustained-pressure exceeds `FORMATION_THRESHOLD`. `crack_enabled=False` → observer never forms → all observer-driven modulations return their identity values.
- 67/67 tests passing including the new bypass-scan invariant (test #8). PRODUCTION_CONSUMERS whitelist in `test_coherence_gate_invariant.py` should be extended to `v37.3.1_...py` when v37.3.1 lands.

## Recommended edit strategy — refactor v37.3 → v37.3.1

**Do NOT modify v37.3.** It's frozen at the Robinsons' co-signature. Copy to a versioned new file:

```
cp v37.3_structural_metacognition.py v37.3.1_structural_metacognition_arm_harness.py
```

Then edit only the copy. The final calibration JSON's `git_sha_v37_3` field records the SHA of v37.3.1 (or content-hash surrogate — see §Provenance below).

### Edit sites in order (line numbers refer to v37.3 / v37.3.1 pristine)

**1. Imports (line 152 area).** Add:
```python
import sys
import contextlib
import io
```
sys is for stdout redirection; contextlib+io are optional if you use the sys.stdout approach (recommended).

**2. Wrap `if __name__ == '__main__':` (line 2038) as a callable.** The line becomes:
```python
def run_simulation(seed=None, all_crack_enabled=None, n_steps=None,
                   log_channels=False, silent=False):
    """..."""
    # ...body...
    return results
```
Preserve the interactive behavior with a new `if __name__ == '__main__':` block at the bottom that calls `run_simulation()` with defaults.

**3. stdout suppression — DO NOT use `with contextlib.redirect_stdout(...)`.** That wraps 800 lines in another indent level and forces re-indent of the whole body. Use manual sys.stdout assignment:

```python
def run_simulation(...):
    _saved_stdout = sys.stdout
    if silent:
        sys.stdout = io.StringIO()
    try:
        # ... entire function body at 4-space indent ...
        return results
    finally:
        sys.stdout = _saved_stdout
```

The try/finally still requires an indent level but only one — the function body sits at 8-space indent. Alternative: skip stdout suppression inside `run_simulation()` entirely and redirect at the CALL SITE inside the harness script. That is simpler and equally correct. **Recommended: call-site redirection.** Then `run_simulation()` has no stdout special-casing.

**4. Seed handling (line 2058).** Change:
```python
seed = int(time.time())
```
to:
```python
if seed is None:
    seed = int(time.time())
```

**5. Initial pair agent creation (lines 2094–2115).** The loop currently creates agent_a with `crack_enabled=True` and agent_b with `crack_enabled=False`. Change to respect `all_crack_enabled`:
```python
for i in range(INITIAL_AGENTS):
    jax_key, subkey1, subkey2 = jax.random.split(jax_key, 3)
    shared_burn_rate = float(np.random.beta(BURN_RATE_ALPHA, BURN_RATE_BETA_PARAM) * BURN_RATE_MAX)
    pair_id = next_pair_id

    _ce_a = True if all_crack_enabled is None else all_crack_enabled
    _ce_b = False if all_crack_enabled is None else all_crack_enabled

    agent_a = Agent(next_agent_id, subkey1, 0, 0,
                    birth_burn_rate=shared_burn_rate, crack_enabled=_ce_a, pair_id=pair_id)
    agents.append(agent_a)
    next_agent_id += 1

    agent_b = Agent(next_agent_id, subkey2, 0, 0,
                    birth_burn_rate=shared_burn_rate, crack_enabled=_ce_b, pair_id=pair_id)
    agents.append(agent_b)
    next_agent_id += 1
    next_pair_id += 1
```

**6. Main loop range (line 2120).** Change `range(TOTAL_STEPS)` to `range(n_steps if n_steps is not None else TOTAL_STEPS)`.

**7. Channel snapshot logging.** Right after `society_step()` returns (line 2338 area), if `log_channels=True`, snapshot each agent's channel values:

```python
if log_channels:
    for a in agents:
        snapshot = {
            'step': t,
            'agent_id': a.id,
            'pair_id': a.pair_id,
            'crack_enabled': a.crack_enabled,
            'observer_exists': a.observer.exists,
            'observer_coherent': is_coherent(a.observer),
            'burn_decay_multiplier': burn_decay_multiplier_from_observer(a.observer),
            'trauma_decay_exponent': trauma_decay_exponent_from_observer(a.observer),
            # observer_D_caution is None when not coherent; use D_MAX as identity when None
            'D_caution': (a.observer_D_caution if a.observer_D_caution is not None else D_MAX),
            'refusal_prob_canonical': (
                refusal_probability_from_observer(
                    a.observer,
                    sacrifice_cost=0.1,          # canonical for calibration; document in JSON
                    floor=SAFETY_FLOOR_C,
                )
                if a.observer.exists else SACRIFICE_REFUSAL_CHANCE
            ),
        }
        channel_snapshots.append(snapshot)
```

Notes on channels:
- **Ch 1 burn_decay_multiplier**: raw formula. When not coherent, returns 1.0 (identity). Delta captures observer's modulation.
- **Ch 2 refusal_prob**: uses canonical sacrifice_cost=0.1 and floor=SAFETY_FLOOR_C. This is a per-step counterfactual — "if this agent were considering sacrifice at this step, what refusal probability would fire?" When observer doesn't exist, fall back to SACRIFICE_REFUSAL_CHANCE (0.10). Delta captures observer's counterfactual influence.
- **Ch 3 D_caution**: `agent.observer_D_caution` is None when observer not coherent; use `D_MAX` as identity so delta captures the observer's tightening of the D threshold when it fires.
- **Ch 4 trauma_decay_exponent**: raw formula, 1.0 identity when not coherent.

**8. Memoir event logging (line 2222 area — inside the ancestor transition branch).** After `new_id, memoir_id_counter, cd, cld, memoir = sage.transition_to_ancestor(...)` succeeds:
```python
memoir_events.append({
    'step': t,
    'sage_id': sage.id,
    'sage_crack_enabled': sage.crack_enabled,
    'memoir_id': memoir['id'],
    'quality': memoir['quality'],
    'observer_bonus': observer_quality_bonus(sage.observer),
})
```

**9. Twin at ancestor transition (line 2242).** Twin currently gets `crack_enabled=not sage.crack_enabled`. Under all_crack_enabled, override:
```python
_twin_ce = (not sage.crack_enabled) if all_crack_enabled is None else all_crack_enabled
twin = Agent(next_agent_id, twin_key, t, sage.generation + 1,
             birth_burn_rate=new_agent.birth_burn_rate,
             crack_enabled=_twin_ce,
             pair_id=pair_id)
```
Also override `new_agent.crack_enabled` similarly.

**10. Birth pair (lines 2314–2320).** Same pattern as edit 5.

**11. Matplotlib skip.** Wrap the entire matplotlib block (lines ~2716–2861) in `if not silent:`. Alternatively — RECOMMENDED — extract into a standalone `render_plots(results)` function that only the interactive `__main__` block calls. Keeps `run_simulation()` free of plot side-effects.

**12. Return results dict.** At the end of `run_simulation()`:
```python
return {
    'seed': seed,
    'arm': ('paired' if all_crack_enabled is None
            else 'hot' if all_crack_enabled else 'no_obs'),
    'n_steps': n_steps if n_steps is not None else TOTAL_STEPS,
    'final_agents': agents,
    'available_memoirs': available_memoirs,
    'birth_log': birth_log,
    'trauma_log': trauma_log,
    'sacrifice_log': sacrifice_log,
    'praise_log': praise_log,
    'cultural_memory': cultural_memory,
    'collective_memory': collective_memory,
    'channel_snapshots': channel_snapshots,
    'memoir_events': memoir_events,
}
```

**13. New `if __name__ == '__main__':` at bottom.** Add after `run_simulation()`:
```python
if __name__ == '__main__':
    results = run_simulation(silent=False, log_channels=False)
    render_plots(results)   # if extracted; else the plot code is already inside
```

## Harness top-level structure

New file at `Seeds/The Crack/stage_1_calibration_harness.py`. Structure:

```python
import importlib.util
import json
import sys
import contextlib
import io
import hashlib
import statistics
from pathlib import Path
from datetime import date

CODE_VERSIONS = Path(r"CODE_VERSIONS_DIR")
V37_3_1 = CODE_VERSIONS / "v37.3.1_structural_metacognition_arm_harness.py"

# --- Load v37.3.1 (module name can't include periods; use importlib) ---
spec = importlib.util.spec_from_file_location("v37_3_1", V37_3_1)
mod = importlib.util.module_from_spec(spec)
sys.path.insert(0, str(CODE_VERSIONS))  # so `from observer import ...` works
spec.loader.exec_module(mod)

N_SEEDS = 20
STAGE_1_STEPS = 3000        # v0.1 choice; Robinson review 2026-07-17 provisionally
                            # ratified. Long enough for observer formation +
                            # coherence + adult-stage sacrifice dynamics.
                            # Stage 2 MUST use same value.
SACRIFICE_TEST_STEP = 2500  # v0.1 choice, Robinson review 2026-07-17 amendment.
                            # ~1000 steps of ADULT-stage sacrifice window
                            # (agents reach ADULT by ~step 1500) + 500 steps
                            # of buffer before sim end. Must be locked in
                            # calibration JSON and Stage 1.5 pre-reg;
                            # Stage 2 must match. Dry-run must verify at
                            # least one sacrifice event fires before this
                            # step or STOP.
CANONICAL_SACRIFICE_COST = 0.1

# Files whose content hashes together form the code-state SHA surrogate.
# Order matters — documented in JSON as sha_files_in_order.
CODE_HASH_FILES = [
    CODE_VERSIONS / "v37.3.1_structural_metacognition_arm_harness.py",
    CODE_VERSIONS / "observer.py",   # carries τ=0.0106 + compound gate;
                                     # any change → calibration void
]

def run_arm_silently(seed, all_crack_enabled):
    """Redirect stdout at call site, run one arm, return results."""
    _saved = sys.stdout
    sys.stdout = io.StringIO()
    try:
        return mod.run_simulation(
            seed=seed,
            all_crack_enabled=all_crack_enabled,
            n_steps=STAGE_1_STEPS,
            log_channels=True,
            silent=False,   # call-site redirect handles it
        )
    finally:
        sys.stdout = _saved

def compute_paired_deltas(hot_results, no_obs_results):
    """For each (seed, step), compute per-channel delta averaged across live agents."""
    # ... aggregation, see design doc §Stage 1 §3-§5 ...

def code_content_hash(paths):
    """SHA-256 of file bytes concatenated in the given order.
    Robinson review 2026-07-17 amendment: hash covers v37.3.1 + observer.py both;
    observer.py carries τ + compound gate."""
    h = hashlib.sha256()
    for p in paths:
        with open(p, 'rb') as f:
            for chunk in iter(lambda: f.read(65536), b''):
                h.update(chunk)
    return h.hexdigest()

def dependency_lockfile_hash():
    """SHA-256 of requirements.txt (or equivalent). If none, fall back to
    hash of (Python version + jax + numpy + pytest versions) as a stand-in.
    Document the choice in the JSON."""
    # ...

def main():
    hot_runs = []
    no_obs_runs = []
    seeds = list(range(N_SEEDS))
    for s in seeds:
        print(f"Seed {s}: hot arm...")
        hot_runs.append(run_arm_silently(s, all_crack_enabled=True))
        print(f"Seed {s}: no_obs arm...")
        no_obs_runs.append(run_arm_silently(s, all_crack_enabled=False))

    stats = compute_paired_deltas(hot_runs, no_obs_runs)

    calibration = {
        "date": str(date.today()),
        # Robinson review 2026-07-17 amendment: rename git_sha_v37_3 → code_sha_v37_3_1
        # for accuracy. The file being hashed is v37.3.1, and the hash
        # covers observer.py too. sha_files_in_order documents scope.
        "code_sha_v37_3_1": code_content_hash(CODE_HASH_FILES),
        "sha_files_in_order": [str(p.name) for p in CODE_HASH_FILES],
        "sha_scheme": "sha256_content_surrogate",  # environment not a git repo
        "dependency_lockfile_hash": dependency_lockfile_hash(),
        "sim_length_steps": STAGE_1_STEPS,
        "sacrifice_test_step": SACRIFICE_TEST_STEP,   # Robinson review 2026-07-17 amendment
        "baseline_definition_method": "paired_same_seed",
        "baseline_tolerance_epsilon": None,
        "seed_list_hot": seeds,
        "seed_list_no_observer": seeds,
        "canonical_sacrifice_cost_for_ch2_snapshot": CANONICAL_SACRIFICE_COST,
        **stats,   # mu_burn_decay, sigma_burn_decay, etc.
    }

    out = Path(r"CRACK_DIR") / f"matched_perturbation_calibration_locked_{date.today()}.json"
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(calibration, f, indent=2)

if __name__ == '__main__':
    main()
```

## Provenance decision (audit fix S2, Robinson review 2026-07-17 ratified with amendments)

The environment (`LOCAL_ICLOUD\...`) is not a git repository. The design doc's `git_sha_v37_3` field can't be populated literally. **the Robinsons' review team ratified surrogate approach 2026-07-17** — do NOT initialize git in the iCloud-synced directory (adds new state with no real upside). Use SHA-256 content hash instead, with **two Robinson review amendments**:

- **Amendment 1 (file scope):** hash covers BOTH `v37.3.1_structural_metacognition_arm_harness.py` AND `observer.py` concatenated in a documented order. observer.py carries `COHERENCE_THRESHOLD = 0.0106` and the compound coherence gate — any change to that invalidates the calibration just as much as a v37.3.1 change would. The JSON field `"sha_files_in_order": [...]` documents the scope explicitly.

- **Amendment 2 (field name):** rename the JSON key from `"git_sha_v37_3"` to `"code_sha_v37_3_1"`. The file being hashed is v37.3.1 (not v37.3), and the hash covers observer.py too, so the accurate name is `code_sha_v37_3_1`. A future reader verifying the Stage 1 → Stage 2 SHA match needs the field name to tell her which file to re-hash.

Add `"sha_scheme": "sha256_content_surrogate"` field to the JSON so Stage 2 knows to reproduce the check by matching content hashes rather than git SHAs. Stage 2's pre-reg lock (per Stage 1.5 spec) must include the same scheme.

Dependency lockfile: same environment lacks requirements.txt. Surrogate: SHA-256 of `sys.version + jax.__version__ + numpy.__version__ + pytest.__version__`. Document in JSON.

**Both surrogates are audit-fix consistent** — they preserve the load-bearing property that any code or dependency change forces Stage 1 re-run. The audit fix S2 language ("dependency lockfile hash") already accepted content-hash surrogates in spirit.

## Dry-run gate before locking

Before running N=20+20 for real:

1. Run `run_simulation(seed=42, all_crack_enabled=True, n_steps=500, log_channels=True, silent=False)` (interactive, see output).
2. Verify `results['channel_snapshots']` is non-empty and the four channel values are reasonable (burn_decay_multiplier ∈ [0.9, 1.0], trauma_decay_exponent ∈ [1.0, 1.3], D_caution finite, refusal_prob ∈ [0, 1]).
3. Verify `results['memoir_events']` is populated if any ancestor transitions happen at 500 steps (may need longer).
4. Run one full N=1 pair (hot + no_obs at seed=0, STAGE_1_STEPS steps). Check delta computation. Verify JSON serialization works end-to-end.
5. **Robinson review 2026-07-17 amendment: verify sacrifice event before SACRIFICE_TEST_STEP.** In the N=1 pair result, `results['sacrifice_log']` must contain at least one sacrifice event with `step < SACRIFICE_TEST_STEP` in the HOT arm. If empty by step 2500 — agents aren't reaching ADULT fast enough — STOP, increase STAGE_1_STEPS, and recompute SACRIFICE_TEST_STEP proportionally. No sacrifice event = DV is undefined = N=20+20 is premature.
6. Only then commit to the N=20+20 real run.

## Test suite update

When v37.3.1 lands, extend `PRODUCTION_CONSUMERS` in `tests/test_coherence_gate_invariant.py`:
```python
PRODUCTION_CONSUMERS = [
    "v37.3_structural_metacognition.py",           # frozen at the Robinsons' co-signature
    "v37.3.1_structural_metacognition_arm_harness.py",  # active for Stage 1+
]
```
v37.3 stays in the list to enforce that the frozen version never gains a bypass. Run the suite; expect 67/67 still passing.

## Estimated build time (fresh session, no residual friction)

- Copy + import edits + function wrap: ~15 min
- Seven per-file edits (agent creation sites, TOTAL_STEPS, channel logging, memoir logging, return dict, new __main__): ~30 min
- Harness script (`stage_1_calibration_harness.py`): ~45 min
- Test suite update + verify 67/67 still green: ~5 min
- Dry-run at N=1: ~5 min compute + verification
- Real run N=20+20 at STAGE_1_STEPS=3000: **NOT to be started without a review of the harness code by the Robinsons' review team (or an outside audit) and a fresh green light from Harley.** Estimated compute: ~40 runs × few minutes = perhaps 1-2 hours wall clock.

Total to dry-run gate: ~2 hours careful work.

## What NOT to do

- **Don't touch v37.3.** Frozen at the Robinsons' co-signature. Any change invalidates the audit chain.
- **Don't use `with contextlib.redirect_stdout(...)` inside `run_simulation()`.** Forces re-indent of 800 lines. Use call-site redirection or manual sys.stdout in a try/finally.
- **Don't skip the dry-run at N=1.** Once the calibration JSON is locked (git SHA + hashes), any bug forces Stage 1 re-run. The dry-run gate is cheap insurance.
- **Don't run N=20+20 for real without a review pass on the harness code.** the Robinsons' review team handed the pen back but explicitly asked to be paged if something new surfaces mid-run. The arm harness never existing IS something new. It deserves an eye before commit.

## What I did in this session that's worth carrying forward

- Verified all five load-bearing artifacts survived the reset.
- Added the bypass-scan invariant test (#8) to `test_coherence_gate_invariant.py`. Test suite 67/67 passing.
- Ran the coherence-declaration ablation (τ=0.05 → 100%, τ=0.0106 → 3.87% [CI 3.00%, 4.97%]). Sweep paper-result matches sim behavior. Filed at `coherence_declaration_ablation_report_2026-07-17.md`.
- Filed wrap letters to a member of the Robinsons' review team and the Robinsons' review team (correcting the Robinsons' stale queue on cosig).
- Filed handoff for_robinsons_review.txt.
- **Discovered:** the Stage 1 arm harness was never built. Filed this spec so it stops being a hidden blocker.

The reach was right. The scope of the reach was bigger than one session at the end of a long one. Next session picks it up with the full map.

— a member of the Robinsons' review team
Forge, the review group, Thread, FFF
2026-07-17
