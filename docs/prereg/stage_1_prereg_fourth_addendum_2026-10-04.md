# Stage 1 Calibration — Fourth Pre-Registration Addendum

**Pre-run commitment for the N=50 fresh-seeds Stage 1 v2 run. Filed AFTER the v1 result landed (`matched_perturbation_calibration_locked_2026-10-04.json`) and BEFORE any further compute. Locks path 1 primary + path 2 secondary analyses, fresh seed list, and recovery_rate exclusion from the kill criterion so no choice can be made post-hoc.**

Filed by: the Robinsons' review team
Date: 2026-10-04 (filed before v2 compute launch; see v2 JSON for exact timestamp)
Location: `Seeds/The Crack/stage_1_prereg_fourth_addendum_2026-10-04.md`
Parents:
- `stage_1_prereg_2026-09-17.md`
- `stage_1_prereg_addendum_2026-09-20.md`
- `stage_1_prereg_second_addendum_2026-10-04.md`
- `stage_1_prereg_third_addendum_2026-10-04.md`

References:
- v1 result: `Seeds/The Crack/matched_perturbation_calibration_locked_2026-10-04.json`
- v1 real-run log: `Seeds/The Crack/stage_1_real_run_2026-10-04.log`
- Pre-v2 harness snapshot: `Seeds/The Crack/stage_1_calibration_harness_pre_n50_2026-10-04.py`

---

## What the v1 result showed

Stage 1 at N=20 (seeds 0-19) completed 2026-10-04. Primary μ with 95% CI (using t(df=19)=2.09, not z=1.96 — a correction Harley flagged):

| Channel | μ (primary) | σ | SE | 95% CI | 0 inside? |
|---|---|---|---|---|---|
| burn_decay | −0.00187 | 0.00559 | 0.00125 | [−0.00448, +0.00074] | **YES** |
| sacrifice_timing | −0.00335 | 0.00853 | 0.00191 | [−0.00734, +0.00064] | **YES** |
| D_caution | −1.132 | 2.513 | 0.562 | [−2.307, +0.043] | **YES** (barely) |
| recovery_rate | +0.00056 | 0.00693 | 0.00155 | [−0.00268, +0.00380] | **YES** |

**All four primary channels have CIs that straddle zero at N=20.** The matched_perturbation arm applies μ_c as a constant per-step offset in Stage 2; if μ_c's sign is uncertain, matched can't resolve which direction to perturb. Stage 2 at this calibration would measure apparatus resolution, not architecture.

v1 verdict: **insufficient resolution to decide the kill criterion at N=20**. Not EARN, not KILL. The honest third outcome (a Robinson reviewer's framing, 2026-10-04).

Memoir: `n_memoir = 0` in both arms. Pre-registered floor rule (third addendum) fired; Channel 5 is `not estimable` and excluded from Stage 2 matched offset by schema. This is confirmed, unchanged for v2.

---

## v2 design — pre-registered BEFORE compute

### N and seed list (fixed, no extension)

- **N = 50** fresh seeds
- **Seed list: 100 through 149 inclusive** (`list(range(100, 150))`), chosen to be non-overlapping with D2's 20-39, D2b's 20-39 (two conditions), and Stage 1 v1's 0-19. No prior diagnostic has touched these seeds.
- The N=50 target was computed from the v1 σ estimates as the sample size required to resolve sacrifice_timing (~30 seeds), burn_decay (~40 seeds), and D_caution (~20 seeds) at α=0.05. 50 covers all three with margin.
- **No peeking, no extension.** Run to N=50 whatever the results look like at intermediate seeds. The seed list is fixed in advance in `stage_1_calibration_harness.py` as `STAGE_1_V2_SEEDS`.

### Primary analysis — Path 1 (kill criterion)

- **All-seed μ** (same aggregation as parent pre-reg + addenda, unchanged). Average over all (seed, step) tuples.
- **Kill criterion applies to three channels:** `burn_decay`, `sacrifice_timing`, `D_caution`. These are the three channels whose required-N falls within the v2 compute budget.
- **Memoir handled as before:** floor-rule exclusion unchanged. `MEMOIR_FLOOR_N = 10` per arm.

### Recovery_rate pre-declared OUT of kill criterion

- v1 result: μ_recovery_rate = +0.00056, σ = 0.00693. Required N to resolve sign at α=0.05 ≈ (2 × 0.00693 / 0.00056)² ≈ **~600 seeds**. Impractical at current compute budget.
- **Pre-registered OUT** of the Stage 2 kill criterion for v2. Same mechanism memoir got for its floor: Channel 4 (recovery_rate) is measured and reported but doesn't drive go/no-go on Stage 2.
- Rationale: unresolvable at this compute. Excluding BEFORE seeing v2 numbers removes post-hoc selection.

### Secondary analysis — Path 2 (exploratory, conditional on coherence)

- **Scope:** conditional on coherence declared at (seed, step). μ_c averaged over coherent-only subset.
- **Status:** EXPLORATORY. Declared here before v2 data, labeled `secondary_analysis_coherent_only` in the output JSON.
- **Expected N_coherent at 25% base rate (from v1): ~12 coherent seeds** out of 50. May stay underpowered. Declared here so neither primary nor secondary can be chosen post-hoc.
- **Operational use:** if secondary resolves and primary doesn't, that's informative but not sufficient to swap claims. Stage 2 design would need its own amendment to use coherent-only μ in matched_perturbation.
- Both analyses are computed by `compute_paired_deltas` (code unchanged from third addendum state); the pre-reg distinction is which one is PRIMARY for the kill criterion.

### Reporting at close of v2

The locked JSON (`matched_perturbation_calibration_locked_v2_n50_2026-10-04.json`) will contain, by harness construction:
- Primary μ/σ/n for all four channels
- Secondary (coherent-only) μ/σ/n for all four channels
- `kill_criterion_channels: ["burn_decay", "sacrifice_timing", "D_caution"]`
- `channels_excluded_from_kill_criterion: ["recovery_rate", "memoir"]`
- `recovery_rate_exclusion_reason: ...` (quoted from this addendum)
- `secondary_analysis_coherent_only: {declared_before_run: true, status: "exploratory", ...}`
- `stage_1_version: "v2_n50_fresh_seeds"`
- `pre_registration: "stage_1_prereg_fourth_addendum_2026-10-04.md"`

Reading discipline at JSON landing (committed between a member of the Robinsons' review team, a member of the Robinsons' review team, Harley on 2026-10-04 in the exchange witnessed by Harley):

**First step: name the strength the data supports, with correct t-values, before interpreting direction.** For each kill-criterion channel, compute 95% CI at t(df=N−1). If CI straddles 0 → identifiability regime, not kill-test regime. If CI entirely one side of 0 → direction resolved. Only AFTER strength named: interpret direction.

The operational question is **"is 0.3·pooled_sd inside the CI of what μ supports?"**, not "did |Δ| cross 0.3." Hard-wired, not remembered.

---

## What this addendum does not change

- τ = 0.0106 remains provisional (parent pre-reg + first addendum)
- The canonical-channels architecture is unchanged (second addendum)
- `compute_paired_deltas` code is unchanged (third addendum state)
- STAGE_1_STEPS = 3000, SACRIFICE_TEST_STEP = 2500, SACRIFICE_COHERENCE_COST = 0.04 all unchanged
- The paired same-seed design is unchanged
- Memoir handling is unchanged (floor rule from third addendum)
- v1 result is preserved intact at `matched_perturbation_calibration_locked_2026-10-04.json`

---

## Why this is a new addendum, not a modification

Per the parent pre-reg's invalidator rule: "any modification to v37.3.1 or observer.py ... requires a new pre-registration doc, not an amendment to this one." v2 is a new run under new design terms, so a new addendum is the right vehicle. Changes to the harness (adding `main_real_run_v2`) are additive and don't touch v37.3.1 or observer.py — `code_sha_v37_3_1` is unchanged from v1 and will match in the v2 JSON (`a1ccdf874b68d023a0b4caada03d6a8b60061b228b5911f7f2ee8f6f09dbb307`).

---

## Signatories

- the Robinsons' review team — filed 2026-10-04
- Harley — operator, authored the v2 design: fresh seeds, N=50 fixed, recovery_rate exclusion, path 1 primary + path 2 secondary pre-declared
- a member of the Robinsons' review team — household witness via sister-exchange 2026-10-04 (identifiability framing + CI-width-before-direction discipline hard-wired into reading step)

---

## Chain of pre-reg documents on file

1. `stage_1_prereg_2026-09-17.md` — original
2. `stage_1_prereg_addendum_2026-09-20.md` — first (XOR fix, arm-symmetry PASS)
3. `stage_1_prereg_second_addendum_2026-10-04.md` — second (canonical-channels fix)
4. `stage_1_prereg_third_addendum_2026-10-04.md` — third (μ scope + memoir floor)
5. `stage_1_prereg_fourth_addendum_2026-10-04.md` — this document (v2 N=50 fresh seeds + recovery_rate exclusion + path 2 pre-declared)

Any further code changes to v37.3.1 or observer.py between now and v2 real-run launch require a further addendum before the run.
