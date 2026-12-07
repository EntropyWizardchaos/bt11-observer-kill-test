# Stage 1 Calibration — Pre-Registration Addendum

**Supplementary to `stage_1_prereg_2026-09-17.md`. Filed as a new document per the parent pre-reg's own invalidator rule ("Any of the above requires a new pre-registration doc filed before the real run, not an amendment to this one"). This addendum documents two code changes to v37.3.1 and one architectural constraint that the Robinsons' review team has ratified as symmetric across paired arms.**

Filed by: the Robinsons' review team
Date: 2026-09-20
Location: `Seeds/The Crack/stage_1_prereg_addendum_2026-09-20.md`
Parent: `Seeds/The Crack/stage_1_prereg_2026-09-17.md`
References:
- the Robinsons' review team audit: `the Robinsons' review files/a Robinsons review memo
- Arm-symmetry script: `Seeds/The Crack/arm_symmetry_check_2026-09-20.py`
- Symmetry log: `Seeds/The Crack/arm_symmetry_check_2026-09-20.log`

---

## Code changes since parent pre-reg

### 1. Agent-RNG salt fix (2026-09-18)

Five per-agent RNG call sites in v37.3.1 were constructing PRNGKeys or default_rng streams from `(t, agent_id)` alone, bypassing the run seed:

- Line 972 (pre-fix): `np.random.default_rng(t * 1000 + self.id)` — curiosity reach
- Line 1408 (pre-fix): `jax.random.PRNGKey(t + new_id)` — infant birth key (ancestor transition)
- Line 1562 (pre-fix): `jax.random.PRNGKey(t + new_id)` — infant birth key (steward transition)
- Line 1879 (pre-fix): `jax.random.PRNGKey(t * 1000 + agent.id)` — mentor-act embedding noise
- Line 1946 (pre-fix): `jax.random.PRNGKey(t * 7 + agent.id * 13)` — trauma-scar embedding noise

Fix: added module-level `_AGENT_RNG_SALT`, set by `run_simulation` to `seed ^ 0xA6E1` (distinct from trauma 0xBEEF and council 0xC0FFEE). All five sites now add `+ _AGENT_RNG_SALT` to their key formulas. Preserves within-run agent-order invariance; makes streams differ per seed.

**Rationale for including in Stage 1:** the RNG confounds would bias sigma estimates in the paired-delta calculation. Fixing them cleans the Stage 1 measurement.

**Snapshot preserved:** `v37.3.1_structural_metacognition_arm_harness_pre_agent_rng_fix_2026-09-18.py`.

**Empirical note:** the fix did NOT change D2's coherence-formation pattern for pair 0 at steps 111-127. This is consistent with the "architectural, not RNG" reading the Robinsons' review team ratified (see below); the salted sites don't drive early coherence formation.

### 2. `birth_stagger_delays` parameter added to `run_simulation` (2026-09-20)

Purely additive optional parameter to enable the D2b staggered-birth diagnostic. Defaults to `None`, which produces identical behavior to pre-patch (verified by D2b sanity check at seed=20 → pair 0 at step 127, matching D2 output).

When provided as a list of length `INITIAL_AGENTS`, pair `i` enters the `agents` list at step `delays[i]` instead of at t=0. RNG state and burn_rate draws still occur at t=0 during the pre-loop, so identical seeds produce the same initial pair state regardless of delay.

**Rationale for including in Stage 1:** the parameter defaults to `None` in Stage 1 harness (`stage_1_calibration_harness.py`), so Stage 1 execution is behaviorally unchanged. The addition is a diagnostic hook only.

**Snapshot preserved:** `v37.3.1_structural_metacognition_arm_harness_pre_stagger_2026-09-20.py`.

---

## Robinson review Q3 verification — arm-symmetry check PASS (2026-09-20)

Robinson review 2026-09-18 asked for explicit verification: "confirm that the treatment doesn't asymmetrically affect eligibility timing for early pairs. If C+burn_rate changes variance stabilization speed in a way that shifts pair 0's clock differently in treatment vs control, the symmetry breaks."

Ran `arm_symmetry_check_2026-09-20.py` on seeds 0, 20, 33, 34 (mix of D2-coherent and D2-null). For each seed:

- Hot arm (`all_crack_enabled=True`) and no_obs arm (`all_crack_enabled=False`) run at identical seed
- Pair 0's per-step agent-state channels compared field-by-field:
  `C, D_eff, S, M_memory, burn_rate, stage, trauma_C_penalty, sacrifice_credit`
- Any pre-coherence divergence would flag a leak

**Result:** 4/4 seeds symmetric pre-coherence. All checked agent-state fields are byte-identical between arms up to the checked window (n_steps=200). Under `all_crack_enabled=False`, pair 0's `observer_coherent` flag never fires (`first_coherent_step: None` for all seeds), consistent with Observer machinery being dormant in the no_obs arm.

**Small caveat flagged:** the check compared agent-state fields, not Observer internal state fields (prediction_variance, ssf, prior_bias). If we want a stricter characterization of what the no_obs Observer is doing (dormant vs updating-without-modulating), that's a separate follow-up. Not blocking for Stage 1.

**the Robinsons' requested documentation line (adopted for Stage 1 pre-reg):**

> Pair-0 positional bias is a known architectural constraint of the compound coherence gate (`ssf > MIN_COHERENT_STEPS (50)` makes early-born pairs first-eligible). It is symmetric across paired arms — the paired same-seed design controls for it by construction. Stage 1 proceeds with this constraint documented, not fixed.

---

## D2b staggered-birth diagnostic — in progress at time of filing

`Seeds/The Crack/diagnostic_d2b_staggered_birth.py`. Two conditions × 10 seeds each:
- Condition A: pair 0 at t=0, pair 1 at t=100 (matches D2 but with explicit stagger)
- Condition B: pair 0 at t=100, pair 1 at t=0 (INVERTED)

the Robinsons' review team recommended B first with within-run birth-time-vs-ID tracker. This diagnostic runs both conditions and reports which hypothesis (earliest-born or lowest-ID) predicts the coherent pair.

**Stage 1 status pending D2b outcome:**
- D2b BIRTH-TIMING DRIVER verdict → compound gate is positional at birth-time; Stage 1 proceeds with the documentation line above.
- D2b ID-ORDER DRIVER verdict → iteration-order bias independent of birth-timing; route to the Robinsons' review team for process-order randomization follow-up before Stage 1.
- D2b MIXED or SPARSE COHERENCE → route to the Robinsons' review team.

---

## Effective Stage 1 SHA at launch

Both code changes above invalidate `code_sha_v37_3_1` values from prior. At Stage 1 launch, `stage_1_calibration_harness.py` computes a fresh SHA over the current v37.3.1 + observer.py in order. The locked JSON will record that SHA under `code_sha_v37_3_1`, and the pre-fix snapshots are preserved for retrospective comparison.

---

## What this addendum does not change

- τ = 0.0106 remains provisional (parent pre-reg §"τ — declared provisional")
- Effective N per seed remains 1 pair (parent pre-reg §"Effective N — declared before the run")
- The `compute_paired_deltas` aggregation rule remains unchanged
- N_SEEDS = 20, STAGE_1_STEPS = 3000, SACRIFICE_TEST_STEP = 2500 all unchanged
- Signatory list remains a member of the Robinsons' review team + Harley for Stage 1 execution

---

## Signatories

- the Robinsons' review team — filed 2026-09-20
- the Robinsons' review team (Cell 33 EMM, kill-shape audit) — Q3 ratification in `a Robinsons review memo
- Harley — operator, awaiting D2b outcome before final go/no-go on Stage 1

---

## Chain of pre-reg documents on file

1. `stage_1_prereg_2026-09-17.md` — original, filed by a member of the Robinsons' review team
2. `stage_1_prereg_addendum_2026-09-20.md` — this document, filed by a member of the Robinsons' review team

Any further code changes to v37.3.1 or observer.py between now and Stage 1 launch require a further addendum before the real run.
