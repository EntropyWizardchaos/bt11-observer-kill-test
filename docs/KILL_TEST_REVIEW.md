# The Crack — Kill-Test Review (independent reproduction)

Reviewer: an external assistant (executor). Written 2026-12-06 (America/Denver). All numbers below are from files in this folder or from scripts in `repro_review/`, which I ran myself. Nothing in iCloud was modified.

---

## 1. What the test is, in plain words

The Crack is the experiment that followed on from the BT-11 "Killing My Own Hypotheses" plan (Sep 25 2026), which called for 4 arms and a kill rule of |hot − matched| / pooled_sd < 0.3. Thirteen pre-registration addenda (Sep 17 to Oct 19) reshaped that plan into a sharper and narrower test.

**The question.** When a simulated agent's "observer" has formed and cohered, does steering its burn-decay from the observer's *predictions* change outcomes more than:
- (a) the same amount of steering transplanted from a different world (**yoked**), or
- (b) the same steering computed from the agent's *current* state rather than its predicted state (**reactive**)?

The reactive arm keeps the timing identical and matches the dose.

**What was locked, and where:**

| Item | Locked value | Source |
|---|---|---|
| Regime | v37.4 at SHA `77b0097d…` (2 initial agents, 3000 steps) | 9th addendum §1 |
| Primary metric | per-seed burn integral, paired hot−yoked (hv) and hot−reactive (hr) | 5th §3, 8th §4c |
| Threshold | 0.3 × σ_pooled = 0.3 × 339.49 = **±101.85**. σ comes from no_obs seeds 100–149 in `pooled_sd_calibration_2026-10-05.json` | 5th §3 |
| Decision | Claim **SUPPORTED** only if both 95% CIs lie entirely below −101.85 (intersection-union). TOST equivalence region is ±101.85. Verdict comes from a 16-cell lookup table | 8th §4c-d, 11th §1b |
| n | Seeds 200, 201, … in order, stopping at 40 coherence-declared seeds (cap 250) | 5th §6–7 |
| Analysis script | `phase_5_analysis.py` SHA-locked at `b93fe5c2…` | 11th §4 |

So the 0.3 multiplier from the Sep 25 plan survived. The metric changed (sacrifice survival became burn integral), and the key comparison changed (hot vs matched became hot vs yoked plus hot vs reactive). All of these changes were filed before Phase 1 compute began on Oct 14. The 5th addendum is dated Oct 5–6 and the 8th Oct 9.

## 2. Was it run? Yes, completely.

**Phase 1** (`phase_1_cumulative_results.json`):
- 134 hot seeds (200–333) were run before 40 coherent seeds were found.
- Each seed also has a no_obs run.

**Phases 3–4:**
- 40 runs each for yoked, reactive and matched.
- 97 no_obs seeds were re-run after an infrastructure halt at seed 236. See `phase_3_4_resume_arm_no_obs.log` and `no_obs_missing_seeds_2026-10-15.json`.

**Phase 5:** `phase_1_output_2026-10-14/phase_5_analysis_20261016_051648.json`. Its timestamp is 2026-10-16 05:16, which by the filename stamp looks like Denver local time.

**Pickle counts on disk:** hot 134, no_obs 134, yoked 40, reactive 40, matched 40 (388 total). All 254 Phase 3–4 pickles match the manifest SHA-256 (my check: 254 OK, 0 bad, 0 missing).

## 3. Verdict against the 0.3 threshold

### Harley's result (Phase 5 JSON; 12th addendum §4)
- hv = −36.03, 95% CI [−72.52, +0.46] → WITHIN_THRESHOLD
- hr = −5.45, 95% CI [−12.58, +1.69] → WITHIN_THRESHOLD
- These use n = 39, the reactive dose-valid seeds; seed 273 is excluded.
- Lookup result: `architecture_claim_verdict = EQUIVALENCE_REJECTED`.
- The 12th addendum §3 says this label means "claim rejected; equivalence demonstrated."
- The 13th addendum (after the external auditor's code audit) then downgraded the meaning to: **"mechanically rejected under a metric that could not read prediction content; the claim is UNTESTED on burn_integral in this regime."**

### My reproduction
1. **Bit-for-bit reproduction of Phase 5.**
   - I ran the unmodified SHA-locked `phase_5_analysis.py` (SHA check passes) on the downloaded pickles (`repro_review/run_p5.py`).
   - The output `repro_review/phase_5_repro.json` matches the original JSON in every field except the timestamp.
   - The pickles reference `v37_4.Agent`, `observer.Observer` and jax arrays. My loader stubs these classes; none of them feed the metric.
2. **Rebuilt the exact Phase 1 regime and re-simulated.**
   - The BT-11 download contains `v37.4_structural_metacognition_stage_2.py` at SHA `dbbdc6bd…` and `stage_2_hooks.py` at `092c8442…`.
   - Applying The Crack's `v37_4_task_d_reactive_arm_patch.py` and `v37_4_task_f_snapshot_schema_patch.py` to a copy gives **v37.4 = `77b0097d…`** (the locked Phase-1 SHA) and **hooks = `66528da2…`** (the manifest SHA).
   - I re-simulated 5 runs from scratch on Linux: seed 200 hot, seed 200 no_obs, seed 250 no_obs (one of the resumed seeds), seed 268 hot and seed 268 reactive.
   - Every one is **bit-identical** to Harley's Windows pickles (max |Δburn| = 0.0 over 14,500 records). The resumed no_obs seeds therefore introduce no bias, and the data are deterministic and portable.
3. **The observer test suite now runs.**
   - With the full Code Versions folder plus jax installed: **72 passed, 0 failed** (`repro_review/cv/tests`).
   - My earlier "6 failed" result came from copying observer.py out of its folder, not from a real problem.

**Verdict: I agree with the mechanical result.** Both legs land WITHIN ±101.85 and the pre-registered rule says "not supported". It is robust to every variant I tried (`repro_review/independent.py`):

| Variant | hv (hot−yoked) | hr (hot−reactive) | Verdict |
|---|---|---|---|
| As run (raw integral, z = 1.96, n = 39) | −36.0 [−72.5, +0.5] | −5.4 [−12.6, +1.7] | WITHIN / WITHIN |
| t(38) critical value instead of 1.96 | [−73.7, +1.7] | [−12.8, +1.9] | WITHIN / WITHIN |
| 90% CI (8th §4d's TOST wording) | WITHIN | WITHIN | same |
| **Pre-registered "excess over 0.08" metric** (see §5) | −17.0 [−28.8, −5.2] | −2.1 [−5.1, +1.0] | WITHIN / WITHIN |
| Only the 26 seeds where modulation can act | −80.6 [−123.9, −37.3] STRADDLES | −8.2 [−18.8, +2.5] WITHIN | still EQUIVALENCE_REJECTED (matches 13th §6c) |

Two extra comparisons are not part of the locked primary analysis and are descriptive only.

**Hot vs no_obs.** Does the observer do anything at all?
- On the raw metric: −141.6, 95% CI [−175.4, −107.8]. That is beyond the threshold, so the observer clearly lowers burn.
- On the pre-registered excess metric: −42.6 [−53.2, −32.0], which is WITHIN.
- So "the observer does something" is real, and how big it looks depends on the baseline.

**Hot vs matched** (the comparison in the old Sep 25 rule).
- The direction is the *wrong* way for the hypothesis: the constant-offset matched arm burns *less* than hot.
- Raw: +92.2 [+55.0, +129.4], d = 0.27, CI straddles 0.3. Under the Sep 25 rule this is INCONCLUSIVE.
- Excess: +30.7 [+8.5, +52.9], d ≈ 0.09, CI upper bound ≈ 0.16 < 0.3. Under the Sep 25 rule this is KILL.
- Caveat: the old rule used sacrifice survival and a bootstrap CI. I did not compute that metric because it was replaced before any data existed.

## 4. Strongest points of the method
- **Pre-registration was real.**
  - The metric, threshold, arms, n and stopping rule were fixed before outcome data existed.
  - The stopping rule depends only on the coherence declaration, never on the outcome.
  - The regime and the analysis script were SHA-locked and self-verified at run time.
  - The negative result was accepted rather than rescued ("Don't move the threshold"; 11th §1d).
- **Reproducible to the bit.** That includes the simulation itself across OS and machine, which is rare.
- **Good control design on paper.** Reactive holds coherence timing identical (replay) and matches dose within ±10%. Strict ratification (observer never cohered, so hot must equal no_obs) gave 0 failures across all 94 seeds the code puts in that bucket.
- **Self-correction after the outcome.** The 12th and 13th addenda (prompted by external review) publicly found the flaws I would have raised, labelled them as corrigenda, and changed no rule. The oracle follow-up was paused instead of being run on a broken metric (`oracle_test_design_2026-10-17.md`, regrounding banner).

## 5. Weakest points (a skeptical reviewer's list)

**1. The metric could not see the thing being tested.** This is the decisive flaw, found by the external auditor (13th §1); I confirmed it.
- Burn only changes in adults, and the multiplier is ≤ 1, so it compounds burn down to the 0.02 floor.
- In my check, the median share of adult-coherent hot records sitting at the floor is **96.7%** (lowest 51%, across 27 seeds).
- Good predictions, bad predictions and reactive values all end on the same floor (seed 268: hot 1320.58 vs reactive 1320.57).
- So hr ≈ 0 was close to guaranteed by construction. It is not evidence that prediction is useless.

**2. Threshold and metric don't match (my finding; not raised in any addendum I searched).**
- The 5th addendum §3 and 8th §4 define the metric as Σ max(0, burn − 0.08), and σ = 339.49 was calibrated on exactly that.
- But `phase_5_analysis.py::_burn_integral` is called with its default `baseline=0.0`, so it sums *raw* burn. Its docstring says it "matches regression_test _fingerprint", but that function uses 0.08.
- On the calibration pickle (`no_obs_trajectories_100_149.pkl`), raw σ = 479.9, which would make the threshold 143.97. On Phase-1 no_obs (v37.4, n = 134): raw σ = 440.0, excess σ = 317.9.
- This doesn't change the primary verdict (see the table above). It does matter for any secondary claim such as hot vs no_obs, which passes on raw and fails on excess.
- Related: σ was calibrated on v37.3.1, not on the v37.4 test regime, though the two σ values are similar.

**3. Yoked is a cross-seed transplant, not a timing control** (13th §4). The dose matches but the recipients don't, so hv = −36 can't be read as "timing matters".

**4. The coherence declaration let in 13 of 40 seeds where modulation can never act.** I confirmed the list: 203, 210, 239, 254, 269, 271, 289, 305, 312, 319, 323, 330, 333. Every one has zero adult-coherent records and hot = no_obs exactly. These exact zeros shrink the mean and the SD and push the CIs toward WITHIN.

**5. Paired agents are clones.** Max difference between agent 0 and agent 1 (and 2 and 3) is 0.0 on all 40 seeds. This is harmless for the seed-level primary metric but halves the effective N for any per-agent statistic.

**6. Multiple comparisons and forking paths.**
- The primary metric is clean (intersection-union, locked in advance).
- But the post-outcome exploration has many comparisons and no correction:
  - 8 moderator correlations in `for_external_auditor_2026-10-19.md`, where "unfiltered vs reactive, r = −0.425" is singled out;
  - block decompositions, per-event splits, the n = 26 restriction.
- Treat all of these as hypothesis-generating only.

**7. Small documentation errors.**
- The 12th §4a table gives SEMs of 18.045 and 3.529; the JSON (and the CIs) imply 18.62 and 3.64.
- The JSON field `phase_3_4_manifest_verification = FAIL_WITH_LIST` is a path-join bug. It was correctly flagged in the 12th §1, and the integrity is clean (I verified it independently).
- "Strict" means 94 seeds in the code but 21 seeds in the 12th addendum and the manifest.
- The 12th's label "equivalence demonstrated" overstated the result; the 13th fixed this.

**8. Regime fragility.** With INITIAL_AGENTS = 2, 3000 steps and adulthood at step 1749, there is only a ~1,250-step window in which the mechanism can act at all. Born agents never reach it.

## 6. Bottom line
- **The test ran, and the pre-registered rule fired exactly as written.** Hot was not distinguishable from reactive or yoked by 0.3σ, and I reproduce that bit-for-bit.
- **But it is not a valid kill of the idea.** The metric saturates at the floor, so it could not register prediction quality. Harley's own 13th addendum reaches the same conclusion ("UNTESTED, not disproven"), and I concur.
- What *is* established: in this regime the observer lowers burn compared with no observer, and a dumb constant offset (matched) lowers it at least as much.

## 7. What remains / what's missing
- Nothing essential is missing for reproduction.
- Items I did not find in the download:
  - the Stage 1.5 JSON lock, `pre_registration_stage2_<DATE>.json`, referenced in `stage_2_validation_design.md`. It looks superseded by the 5th addendum.
  - the `the Robinsons' review files/…` and `the Robinsons' review files/…` mail files cited as audit sources (for example `a Robinsons review memo They only matter for auditing the review trail.
- A valid next test would need a new pre-registration with:
  - a non-saturating channel (or a per-window/time-shape primary metric, per a Robinson reviewer's §4 in the oracle doc);
  - coherence declared on *adult* coherent steps;
  - a within-seed time-shifted yoke;
  - the burn baseline used consistently in both calibration and analysis.

## Files produced (all in `the_crack/repro_review/`)
- `load.py`: stub unpickler.
- `run_p5.py` and `phase_5_repro.json`: locked-script reproduction.
- `independent.py` and `per_seed_independent.json`: both metrics, all arm contrasts, saturation and clone checks.
- `resim.py` and `resim_*.out`: from-scratch re-simulations.
- `cv/`: a *copy* of BT-11 Code Versions with the Task D and Task F patches applied (v37.4 → `77b0097d…`), plus its tests (72 passed).
