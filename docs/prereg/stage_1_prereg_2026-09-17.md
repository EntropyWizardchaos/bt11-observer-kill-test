# Stage 1 Calibration — Pre-Registration

**Locked before the real N=20+20 run under decoupled seeds. Written to declare provisional τ, budget effective N honestly, and pin the analysis path the harness already implements.**

Filed by: the Robinsons' review team
Date: 2026-09-17
Location: `Seeds/The Crack/stage_1_prereg_2026-09-17.md`
References:
- Protocol: `matched_perturbation_calibration_protocol_v0.1.md` (the Robinsons' review team, 2026-06-27)
- Harness build spec: `stage_1_harness_build_spec.md` (a member of the Robinsons' review team, 2026-07-17)
- Prior τ sweep: `coherence_threshold_sweep_report_v2_2026-07-14.md`
- Stage 2 target: `stage_2_validation_design.md`

---

## What changed since prior chain

Between the July 17 build spec and this pre-registration, one code fact and two accounting facts were named:

1. **Seed decoupling fix (2026-09-17).** `v37.3.1_structural_metacognition_arm_harness.py` was constructing `MentorCouncil(COUNCIL_VOTE_SEED)` and `BurstTraumaScheduler(TRAUMA_SEED)` from module-level constants (42 and 777), which meant every `run_simulation(seed=...)` call experienced the same trauma schedule and council-vote sequence regardless of the run seed. Across 20 nominally independent seeds this produced r ≈ 0.9999 between trajectories and ~0.3 independent observations per seed. Fix: `MentorCouncil(seed ^ 0xC0FFEE)` and `BurstTraumaScheduler(seed ^ 0xBEEF)`. Different seeds now get different worlds; paired arms at the same seed still share a world by design. **All prior coherence results (D1–D6, τ sweep v2) were calibrated on contaminated data.**

2. **Within-pair correlation is by design and does not disappear with the fix.** D5a measured r=0.99996 between arm members of a single paired run. This is correct: matched_perturbation-style paired arms share the trauma schedule intentionally so that hot vs no_obs divergence attributes to observer modulation rather than to world differences. But it means each coherent pair contributes **one** observation on divergence, not two. Effective N per seed is 1, not 2. This is not a bug to fix — it is a sample-size constraint to declare here.

3. **τ=0.0106 is provisional.** The Q80(A) threshold in the v2 sweep report was fit against contaminated trajectories. Not re-swept before Stage 1. Named as a working value here so any Stage 1 signal that requires gate recalibration is visible as such rather than smuggled in as tuning.

---

## What Stage 1 measures

Same as the Robinsons' 2026-06-27 protocol §"Stage 1 — Calibration," implemented in `stage_1_calibration_harness.py`. The harness `__main__` path is a dry-run gate at seed=0; `main_real_run()` executes N_SEEDS=20 paired hot + no_obs runs at STAGE_1_STEPS=3000 with SACRIFICE_TEST_STEP=2500.

Per-run outputs consumed:
- `channel_snapshots` — per-step, per-agent channel values under hot and no_obs
- `memoir_events` — per-transition memoir_quality values
- `sacrifice_log` — sacrifice event steps (feeds the pre-run gate)

Per-seed deltas computed by `compute_paired_deltas()` (harness lines 86–159):
- Δburn_decay, Δsacrifice_timing (canonical), ΔD_caution, Δrecovery_rate → mean over hot-arm live agents minus mean over no_obs-arm live agents at common (seed, step) pairs
- Δmemoir_quality → hot minus no_obs mean over per-transition events

Aggregated across seeds: `mu_<channel>`, `sigma_<channel>`, `n_<channel>` written to `matched_perturbation_calibration_locked_<DATE>.json` alongside `code_sha_v37_3_1` (surrogate: sha256 of v37.3.1 + observer.py in order), dependency signature, and locked constants.

Channel 5 sigma is v0.1 pooled unpaired-std. v0.2 refinement to per-transition pairing is a follow-on and does not gate Stage 1.

---

## Effective N — declared before the run

- `N_SEEDS = 20` paired seeds → 20 independent worlds under the seed-decoupling fix.
- Each pair contributes **one** observation on hot-vs-no_obs divergence, not two, because arm members inside a run share the trauma schedule.
- **Effective N for the calibration μ_c estimate: 20** — one per seed, not 40.
- Per-step delta samples inside a run are **within-run** and not independent across time; the aggregated `n_<channel>` field in the JSON counts (seed, step) tuples but the effective N for uncertainty on μ_c is bounded by seed count.
- The `sigma_<channel>` values in the locked JSON should be interpreted as descriptive of the delta distribution, not as sampling SD of μ_c. Any Stage 2 use of these numbers must apply the correct effective-N reduction. Stage 2 pooled_sd is computed from Stage 2's own paired arms, not from Stage 1 sigmas.

---

## τ — declared provisional

- `COHERENCE_THRESHOLD = 0.0106` at `observer.py:47` is used unchanged for Stage 1.
- Named as **provisional working value** in this pre-registration.
- Not re-swept before Stage 1. Reason: a fresh τ sweep costs weeks and cannot be interpreted against a baseline that does not yet exist. Running Stage 1 with τ provisional lets Stage 1 itself surface whether the gate needs recalibration.
- If Stage 1 produces zero coherent agents across all seeds, or coherence declarations that appear to cluster on artifacts of the trauma schedule rather than on genuine variance stabilization, τ recalibration becomes a Finding 1 blocker and Stage 2 is delayed until it is refit against Stage-1-decoupled data.
- If Stage 1 produces coherence declarations that behave as the sweep-v2 report predicts (formation-step scatter, agent-ID variation, ssf ≥ 50 gate firing after variance stabilization), τ = 0.0106 is retained as the operating value into Stage 2. Recalibration then becomes a follow-on question, not a blocker.

---

## Post-Stage 1 decisions

After the locked JSON is written, three decisions get made in order:

1. **Sanity of the calibration.** Do μ_c values have plausible signs and magnitudes? Do all four per-step channels have non-null sigma? Does channel 5 have non-null memoir stats? If any core stat is null or degenerate, Stage 1 is re-scoped, not passed forward.

2. **τ retain vs recalibrate.** As above. Retain unless Stage 1 shows the gate is misfiring.

3. **Proceed to Stage 2 vs. stop.** Prerequisites 4, 5, 7 of `stage_2_validation_design.md` are cleared by a passing Stage 1 with retained τ. Any other outcome requires a written amendment to Stage 2 design before it runs.

---

## What would invalidate this pre-registration

- Any modification to `v37.3.1_structural_metacognition_arm_harness.py` or `observer.py` after this doc's date without an update to `code_sha_v37_3_1` and a filed reason.
- A change to N_SEEDS, STAGE_1_STEPS, SACRIFICE_TEST_STEP, or the seed-decoupling XOR offsets.
- A change to `compute_paired_deltas()` that alters the aggregation rule (e.g. switching to per-agent tracked pairs, changing the channel definitions).
- Discovery that the effective-N-per-pair budget is wrong in a direction that matters (e.g. if arm members turn out to diverge more than the paired-design assumes and pairs contribute >1 obs).

Any of the above requires a new pre-registration doc filed before the real run, not an amendment to this one.

---

## Signatories

- the Robinsons' review team — filed 2026-09-17
- Harley — operator, called the "run Stage 1 with τ provisional" path 2026-09-17

the Robinsons' co-signature lifted at design-phase close (a member of the Robinsons' review team letter 2026-07-17). Stage 1 execution does not require re-sig; a Stage 2 pre-registration will need the Robinsons' review team on the kill criterion.

---

## Notes for the operator running the real path

1. Run `stage_1_calibration_harness.py` under `__main__` first. Dry-run gate MUST pass (sacrifice event before step 2500). If it fails, do not proceed.
2. Confirm `code_sha_v37_3_1` in the dry-run printout matches expectation — the seed-decoupling fix invalidates any prior SHA on record.
3. Then `python -c "from stage_1_calibration_harness import main_real_run; main_real_run()"`.
4. The real run writes `matched_perturbation_calibration_locked_<DATE>.json` to `Seeds/The Crack/`. Confirm the file exists and the JSON parses before closing the session.
