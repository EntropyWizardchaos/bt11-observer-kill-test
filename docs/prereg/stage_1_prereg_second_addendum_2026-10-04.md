# Stage 1 Calibration — Second Pre-Registration Addendum

**Supplementary to `stage_1_prereg_2026-09-17.md` and `stage_1_prereg_addendum_2026-09-20.md`. Filed per the parent pre-reg's invalidator rule after the Stage 1 dry-run gate (2026-10-04) exposed a sim-vs-logger duplication bug in Channel 2 (refusal_prob_canonical).**

Filed by: the Robinsons' review team
Date: 2026-10-04
Location: `Seeds/The Crack/stage_1_prereg_second_addendum_2026-10-04.md`
Parents:
- `stage_1_prereg_2026-09-17.md` (original)
- `stage_1_prereg_addendum_2026-09-20.md` (first addendum: XOR fix, agent-RNG salt, birth-stagger param, arm-symmetry PASS)

References:
- Dry-run gate log (pre-fix): `Seeds/The Crack/stage_1_dry_run_gate_2026-10-04.log`
- Arm-leak diagnostic (pre-fix): `Seeds/The Crack/arm_leak_diagnostic_2026-10-04.log`
- Dry-run gate log (post-fix): `Seeds/The Crack/stage_1_dry_run_gate_post_canonical_2026-10-04.log`
- Arm-leak diagnostic (post-fix): `Seeds/The Crack/arm_leak_diagnostic_post_canonical_2026-10-04.log`
- Invariant test: `Code Versions/tests/test_logging_matches_sim_invariant.py`
- Pre-fix snapshot: `Code Versions/v37.3.1_structural_metacognition_arm_harness_pre_canonical_channels_2026-10-04.py`

---

## What was found during the dry-run gate

The dry-run gate at seed=0 passed its sacrifice-firing requirement (12 events, first at step 1751), but the N=1 delta stats showed a non-zero `mu_sacrifice_timing` (−0.00531) while every other channel delta was exactly 0.0. Harley flagged this as a leak, not noise: at seed=0 the observer never reaches coherence, so hot and no_obs arms should be identical step-for-step on every modulated channel.

The arm-leak diagnostic confirmed divergence at step 26 on `refusal_prob_canonical` for agents 2 and 3 (pair 1), with hot = 0.0911 vs no_obs = 0.1, before any coherence was declared anywhere.

**Audit finding — sim-vs-logger duplication across three channels (1, 2, 4):**

| Channel | Sim site | Logger site (pre-fix) | Status pre-fix |
|---|---|---|---|
| 1 burn_decay | L871 `burn_decay_multiplier_from_observer(self.observer)` | L2537 recomputes identically | Latent duplication, no leak |
| 2 refusal | L1161 (externally gated) `refusal_probability_from_observer(..., cost=0.04)` | L2541 (NOT gated) `refusal_probability_from_observer(..., cost=0.1)` | **Active leak** |
| 4 trauma_decay | L1904 recomputes | L2538 recomputes identically | Latent duplication, no leak |

Channels 3 (D_caution) and 5 (memoir quality) already followed the stored-attribute pattern and were clean.

Channel 2 was the active leak because: (a) the logger did not call `is_coherent()` as the gate — it only checked `observer.exists` — and (b) the logger passed cost=0.1 (a canonical reference) while the sim passed cost=0.04 (SACRIFICE_COHERENCE_COST, the operational value). Under crack_enabled=True, the observer exists even before coherence; the logger invoked `refusal_probability_from_observer` on an incoherent observer's unstable predictions. Under crack_enabled=False, the observer is dormant and the logger fell back to SACRIFICE_REFUSAL_CHANCE. Hot's logged value shifted; no_obs's didn't. The resulting delta had nothing to do with the sim's actual sacrifice behavior — the sim correctly used baseline 10% in both arms pre-coherence.

Channels 1 and 4 were not leaking because their helper functions (`burn_decay_multiplier_from_observer`, `trauma_decay_exponent_from_observer`) internally gate on coherence and return a no-modulation value (1.0) when not coherent. Both sites — sim and logger — ended up calling with the same args and getting the same answer. **Latent duplication class, no active leak.** The fix pattern still applies: a future change to either helper would silently drift sim and logger apart.

---

## Fix applied (2026-10-04)

**Pattern:** single source of truth. `Agent.canonicalize_observer_channels()` computes and stores canonical values once per agent per step at the top of the sim loop. Both the sim's use-sites and the channel_snapshots logger read from the stored attributes.

**Four stored attributes on Agent:**

- `canonical_burn_decay_mult` — used by `get_burn_decay()` and logged as `burn_decay_multiplier`
- `canonical_trauma_decay_exp` — used by trauma processing loop and logged as `trauma_decay_exponent`
- `canonical_refusal_chance` — used by sacrifice gate (replaces L1161-1168 wrapper) and logged as `refusal_prob_canonical`. **Operational cost = `SACRIFICE_COHERENCE_COST = 0.04`.** Feeds the Channel 2 μ in `compute_paired_deltas` and the Stage 2 kill criterion.
- `refusal_prob_ref_cost_0_1` — logged only, computed inside the same canonicalize method behind the same gate. **Diagnostic reference at cost 0.1. EXCLUDED from the kill criterion by schema.**

The invariant: one gate (`is_coherent`), one place (`canonicalize_observer_channels`). The two refusal values differ in cost on purpose and never disagree on coherence.

**Sim call-site changes:**
- `get_burn_decay()` reads `self.canonical_burn_decay_mult` (was recomputing)
- Sacrifice gate reads `self.canonical_refusal_chance` (was gating + recomputing)
- Trauma processing reads `agent.canonical_trauma_decay_exp` (was recomputing)

**Logger changes (channel_snapshots block):**
- `burn_decay_multiplier`: `a.canonical_burn_decay_mult`
- `trauma_decay_exponent`: `a.canonical_trauma_decay_exp`
- `refusal_prob_canonical`: `a.canonical_refusal_chance`
- `refusal_prob_ref_cost_0_1`: `a.refusal_prob_ref_cost_0_1` (new field)

**Harness changes (`stage_1_calibration_harness.py`):**
- `CANONICAL_SACRIFICE_COST = 0.1` retained for backward compatibility but no longer referenced in `compute_paired_deltas` or JSON write.
- Locked JSON now records:
  - `ch2_operational_cost_used_for_kill_criterion`: `mod.SACRIFICE_COHERENCE_COST` (0.04)
  - `ch2_diagnostic_ref_cost`: 0.1
  - `ch2_diagnostic_field_excluded_from_kill`: `"refusal_prob_ref_cost_0_1"`

---

## Semantic change in `refusal_prob_canonical`

**Before (v0.1 harness):** per-step snapshot of refusal probability at a canonical reference cost of 0.1. Logger passed `sacrifice_cost=0.1` to `refusal_probability_from_observer`. Design intent per `CANONICAL_SACRIFICE_COST` comment: cross-version comparability of a per-step P_refuse counterfactual, independent of the sim's operational cost. This value was intended to stay interpretable even if `SACRIFICE_COHERENCE_COST` drifted across versions.

**After (2026-10-04):** per-step snapshot of refusal probability at the sim's operational cost `SACRIFICE_COHERENCE_COST = 0.04`. Equals what the sim actually uses at sacrifice gates. Feeds the Stage 2 kill criterion directly.

**Why the original 0.1 was chosen:** deliberate design choice for cross-version comparability of the counterfactual, documented in the `CANONICAL_SACRIFICE_COST` constant comment. Not an accidental mismatch.

**Why overruled:** Stage 2's matched_perturbation arm applies a per-step offset calibrated from Stage 1's μ_sacrifice_timing. The kill criterion compares hot_observer vs matched_perturbation on sacrifice outcomes. If calibration cost ≠ sim operational cost, the matched offset is miscalibrated for the comparison that drives the kill test. Comparability across cost settings isn't useful when it costs us a valid kill test. The operational-cost calibration is what Stage 2 actually needs; the cross-version-comparability goal is served separately by `refusal_prob_ref_cost_0_1`.

**Both costs are preserved in the schema.** Nothing is thrown away. The kill criterion uses the operational cost; the diagnostic reference stays in the record under its own named field, explicitly excluded from the kill criterion.

---

## Pass conditions sharpened (per Amendment 3)

- At seed=0 (no coherence declared in-window), every modulated channel delta in `compute_paired_deltas` output must be **exactly 0.0** (within float tolerance 1e-12), not "near zero." Any non-zero value indicates another leak path.
- The invariant test `test_logging_matches_sim_invariant.py` must pass:
  - Agent has `canonicalize_observer_channels` method
  - Agent.__init__ initializes all four canonical attributes
  - No `*_from_observer(` calls appear in v37.3.1 outside the canonicalize method body (except in imports)
  - Step loop calls `agent.canonicalize_observer_channels()` per step
  - Runtime check at seed=0: hot and no_obs byte-identical on all five observer-modulated snapshot fields

**Both conditions verified post-fix** (see dry-run post-fix log and arm-leak post-fix log).

---

## Code SHAs

- `code_sha_v37_3_1` (pre-fix, Stage 1 dry-run on 2026-10-04 before this amendment):
  `2a4b35be637a026808c8cec417ddc76d45d268d099862af75cd50da58a9b36ec`
- `code_sha_v37_3_1` (post-fix, computed at Stage 1 real-run launch): captured in the locked calibration JSON at `code_sha_v37_3_1`. Freshly computed each run; this document doesn't need to repeat the exact value here.
- Pre-fix v37.3.1 snapshot: `Code Versions/v37.3.1_structural_metacognition_arm_harness_pre_canonical_channels_2026-10-04.py`
- Prior snapshots (preserved from earlier fixes):
  - `..._pre_agent_rng_fix_2026-09-18.py`
  - `..._pre_stagger_2026-09-20.py`

---

## What this addendum does not change

- τ = 0.0106 remains provisional (parent pre-reg §"τ — declared provisional")
- Effective N remains ~5 coherent seeds out of 20 (first addendum caveat still holds)
- `N_SEEDS = 20`, `STAGE_1_STEPS = 3000`, `SACRIFICE_TEST_STEP = 2500` unchanged
- The paired same-seed design is unchanged
- `compute_paired_deltas` aggregation rule is unchanged — still averages over all (seed, step) tuples
- Signatory list for Stage 1 execution remains a member of the Robinsons' review team + Harley

---

## Signatories

- the Robinsons' review team — filed 2026-10-04
- Harley — operator, authored Amendments 1-3 and the "preserve 0.1 as separate diagnostic" design choice
- the Robinsons' review team — Q3 ratification from first addendum still carries. Not re-sig'd for this amendment (no new design decisions needed from his cell), but the invariant test is the natural sibling to the July invariant the Robinsons' review team designed.

---

## Chain of pre-reg documents on file

1. `stage_1_prereg_2026-09-17.md` — original (a member of the Robinsons' review team, Harley)
2. `stage_1_prereg_addendum_2026-09-20.md` — first addendum (a member of the Robinsons' review team, the Robinsons' review team ratification, Harley)
3. `stage_1_prereg_second_addendum_2026-10-04.md` — this document (a member of the Robinsons' review team, Harley)

Any further code changes to v37.3.1 or observer.py between now and Stage 1 real-run launch require a further addendum before the run.
