# Stage 1 Calibration — Third Pre-Registration Addendum

**Pre-run discipline. Locks the μ averaging scope and the memoir estimability rule BEFORE the Stage 1 real N=20+20 run so that neither decision gets made after seeing the numbers.**

Filed by: the Robinsons' review team
Date: 2026-10-04
Location: `Seeds/The Crack/stage_1_prereg_third_addendum_2026-10-04.md`
Parents:
- `stage_1_prereg_2026-09-17.md` (original)
- `stage_1_prereg_addendum_2026-09-20.md` (first addendum)
- `stage_1_prereg_second_addendum_2026-10-04.md` (second addendum: canonical-channels)

Context: parent + first + second addenda cover the architectural, code, and schema state. This third addendum covers two **pre-run analysis decisions** Harley flagged on 2026-10-04:

- **Catch 2:** decide what μ averages over before running 20 seeds
- **Catch 3:** pre-declare memoir handling when events are rare

Both are chosen in writing here, before the real run, so the numbers that come back can't retrofit the decision.

---

## Catch 2 — μ averaging scope

**Context:** From D2/D2b, only ~5/20 seeds produce coherence. Under the current `compute_paired_deltas` aggregation (average over all (seed, step) tuples), the ~15 non-coherent seeds contribute exact zeros to Channels 1-4 deltas (verified at seed=0 in the dry-run gate post-canonical-channels fix). This dilutes μ toward zero relative to a within-coherent-seed effect.

The question: when the matched_perturbation arm's per-step offset is calibrated from μ, which μ should it be?

### Options

| Choice | μ definition | Matched arm applies | Comparability |
|---|---|---|---|
| (a) All seeds | avg over all (seed, step) | expected per-step magnitude hot applies across arbitrary seeds | Matched integrates to hot's total across all seeds |
| (b) Coherent only | avg over (seed, step) where observer_coherent at that step | within-coherent per-step effect size | Matched applies more per step than hot does across all seeds (biased against matched) |
| (c) Both reported | both computed and locked in JSON; primary pre-declared | depends on primary | strongest documentation |

### Decision — Primary: ALL SEEDS. Secondary: coherent-only, reported alongside.

**Rationale:**

The matched_perturbation arm applies a *constant* per-step offset in Stage 2. For the hot-vs-matched comparison to be a fair test of "same total magnitude, different pattern," matched must integrate to the same total magnitude hot does across the seed distribution. That's the across-all-seeds expectation — option (a).

Option (b) overstates matched's magnitude: matched would apply the within-coherent effect size at *every* step, while hot only modulates when coherent. The matched arm would be doing more total work than hot across the seed set, biasing the kill criterion in favor of detecting hot-matched differences for reasons unrelated to the observer architecture.

Option (c) with (a) as primary gives us both numbers without the choice being post-hoc. The coherent-only μ is useful descriptively — it tells us "when the observer IS active, how much modulation does it apply per step?" — and is reported in the locked JSON under distinct field names, but it does NOT feed the matched arm's calibration or the kill criterion.

### Implementation in locked JSON

For each of the four modulated channels (burn_decay, sacrifice_timing, D_caution, recovery_rate):

- `mu_<channel>` (primary) — current `compute_paired_deltas` output, averaged over all (seed, step) tuples. **Feeds Stage 2 matched arm.**
- `sigma_<channel>` (primary) — stdev of the per-tuple deltas. Descriptive of the across-seeds variability.
- `n_<channel>` (primary) — total (seed, step) tuple count.
- `mu_<channel>_coherent_only` (secondary) — μ averaged over only those (seed, step) tuples where `observer_coherent=True` at that step for the hot arm. **EXCLUDED from kill criterion.**
- `sigma_<channel>_coherent_only` (secondary) — stdev of the coherent-only subset.
- `n_<channel>_coherent_only` (secondary) — count of the coherent-only subset.

`compute_paired_deltas` must be updated to produce both. The primary fields are unchanged in semantics from the second-addendum state. Secondary fields are new.

### What this addendum does NOT change

- `compute_paired_deltas` primary aggregation rule is unchanged (all tuples). Secondary fields added, not substituted.
- Stage 2 kill criterion still runs on sacrifice outcomes, calibrated via primary μ.
- Channel 5 handling specified separately in Catch 3 below.

---

## Catch 3 — Memoir estimability rule

**Context:** `memoir_events` fire only at ancestor transitions. At seed=0 in the dry-run gate, both arms produced 0 memoir events in 3000 steps. If total memoir events across the full 20-seed run are too few, `sigma_memoir` is undefined or statistical noise.

The question: at what point is Channel 5 "not estimable," and how is matched_perturbation calibrated when it isn't?

### Decision — Dual threshold with explicit floor

**Floor:** at the close of Stage 1, if either `n_memoir_hot < MEMOIR_FLOOR_N` or `n_memoir_no_obs < MEMOIR_FLOOR_N`, Channel 5 is declared **not estimable** and:

- `mu_memoir` is written to the locked JSON as `null`
- `sigma_memoir` is written as `null`
- An explicit field `memoir_estimable: false` is written
- Stage 2's matched_perturbation arm applies **zero offset** on memoir_quality (equivalent to no modulation on Channel 5)
- The kill criterion is unaffected because it operates on sacrifice outcomes (Channel 2 downstream); Channel 5 affects dynamics via memoir cascade but is not in the kill criterion formula

**Floor value:** `MEMOIR_FLOOR_N = 10` per arm. Chosen as a defensible minimum for computing a meaningful mean + stdev of per-event qualities under the v0.1 pooled-unpaired-std scheme. Below this, Channel 5 is purely descriptive and the matched arm's Channel 5 offset would be driven by noise.

### If floor met

- `mu_memoir` calculated per current `compute_paired_deltas` (hot mean - no_obs mean of per-event qualities)
- `sigma_memoir` calculated per current pooled-unpaired v0.1 formula
- `memoir_estimable: true`
- Stage 2 matched arm applies the calibrated Channel 5 offset per ancestor transition

### Rationale

Setting the floor pre-registration prevents the retrospective choice of "n=4 memoir events was fine, we have a mu" vs "n=4 wasn't enough, exclude." Either direction without pre-commitment is look-ahead.

MEMOIR_FLOOR_N = 10 is also a point of future refinement: v0.2 memoir sigma spec (per-transition pairing) might lower the required N for stable estimates. If the Stage 1 result lands at n_memoir ∈ [1, 9] in either arm, this is informative — it tells us Channel 5 power is weak at current N_SEEDS and informs sizing of future runs or Stage 2 design.

### Implementation in locked JSON

New fields added to the harness output:
- `memoir_floor_n` (int): 10, the pre-declared floor
- `memoir_estimable` (bool): computed at Stage 1 close
- `mu_memoir`, `sigma_memoir`: null if not estimable, else per existing formula
- `n_memoir_hot`, `n_memoir_no_obs`: unchanged in existing output

### What this addendum does NOT change

- The memoir sigma formula remains v0.1 (pooled unpaired std). v0.2 refinement is a future task.
- Channel 5 remains outside the Stage 2 kill criterion in both the estimable and not-estimable branches — the kill criterion uses sacrifice outcomes only.

---

## Pre-run checklist (before Stage 1 real run launches)

Add two one-time edits to `stage_1_calibration_harness.py` before invoking `main_real_run()`:

1. **Catch 2 implementation:** extend `compute_paired_deltas` to compute `mu_<channel>_coherent_only`, `sigma_<channel>_coherent_only`, `n_<channel>_coherent_only` for each of burn_decay, sacrifice_timing, D_caution, recovery_rate. Add to the output dict. Add a `coherent_only_definition: "any (seed, step) where observer_coherent=True in hot arm at that step"` string to the JSON for durability.
2. **Catch 3 implementation:** add `MEMOIR_FLOOR_N = 10` constant. In the memoir block of `compute_paired_deltas`, check `n_memoir_hot` and `n_memoir_no_obs` against the floor and write `memoir_estimable` + conditional null for mu/sigma.

Then re-run the dry-run gate once more to verify the new fields appear and seed=0 still produces exact zeros (coherent-only mu for Channels 1-4 should be `null` at seed=0 since no coherent steps exist).

---

## Signatories

- the Robinsons' review team — filed 2026-10-04
- Harley — operator, authored both catches on 2026-10-04 in response to the second-addendum fix landing

---

## Chain of pre-reg documents on file

1. `stage_1_prereg_2026-09-17.md` — original
2. `stage_1_prereg_addendum_2026-09-20.md` — first addendum
3. `stage_1_prereg_second_addendum_2026-10-04.md` — second addendum (canonical-channels)
4. `stage_1_prereg_third_addendum_2026-10-04.md` — this document (μ scope + memoir rule)

Any further code changes to v37.3.1 or observer.py between now and Stage 1 real-run launch require a further addendum before the run.
