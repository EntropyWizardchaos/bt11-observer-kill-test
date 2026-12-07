# Coherence Threshold Sweep — Pre-Registration v2

**Locked before the re-run. Written to reflect the REDESIGN the Robinsons' review team prescribed on 2026-07-14, not to narrow the v1 pool post-hoc.**

Filed by: the Robinsons' review team
Date: 2026-07-14
Location: `Seeds/The Crack/coherence_threshold_sweep_pre_registration_v2.md`
Supersedes: `coherence_threshold_sweep_pre_registration.md` (v1, locked 2026-07-12, primary FAILED as pre-registered)

---

## What changed from v1

v1 pre-registration defined the discrimination pool as `B = B1 ∪ B2 ∪ B3`. The primary criterion FAILED because B1 (early-transient samples in vindicated stable regime) overlapped with A (converged-vindicated samples) — the variance metric alone cannot cleanly discriminate B1 from A when the level-anchored update decays in ~5 steps under KAPPA=0.10 × EMA_ALPHA=0.9.

Sweep report: `Seeds/The Crack/coherence_threshold_sweep_report_2026-07-14.md`.

the Robinsons' kill-cut on 2026-07-14 rejected narrowing the pool as a legitimate v1 amendment (post-hoc rescue of a failed criterion, forbidden by v1's own §"What we do NOT do" #2). His prescribed path: **promote the compound coherence gate to first-class, then re-register.**

**Redesign applied 2026-07-14 (this session):**

- Added `is_coherent(observer)` and `check_coherence_gate(observer, t)` to `observer.py`. The compound gate (variance < τ AND ssf > MCS) now lives in one function; both interfaces are grep-able.
- Constant-declaration block at `observer.py:36-56` documents the joint constraint.
- `tests/test_coherence_gate_invariant.py` asserts `MIN_COHERENT_STEPS ≥ MCS_CALIBRATION_VALUE` and `KAPPA`, `EMA_ALPHA` at calibration values. Fires if any future amendment breaks the joint.
- All downstream consumers of `.coherent` in observer.py and v37.3 updated to use `is_coherent()`. 66/66 tests pass.

**Under the redesign, B1 is DEFINITIONALLY excluded from the discrimination pool** — not narrowed post-hoc. The compound gate cannot fire for any observer with ssf < MCS regardless of variance, because that constraint is now enforced at the single gate interface and asserted by an invariant test. The sweep no longer needs to discriminate B1; the compound gate does.

---

## Purpose (same as v1)

Re-derive `COHERENCE_THRESHOLD` at `observer.py:47`. The current 0.05 value is provisional under the F4 variance-per-CHANNEL_SCALE normalization (2026-07-01). Any Stage 2 validation run without re-derivation measures a threshold coincidence, not the architecture.

## Semantic anchor (same as v1)

An Observer is declared **coherent** when the compound gate fires:
`observer.prediction_variance < COHERENCE_THRESHOLD` AND `steps_since_formation > MIN_COHERENT_STEPS`.

Coherence authorizes Channels 1, 2, 3, 5 (see design v0.1). Semantically: *the Observer's predictions have stabilized enough to trust as a forward model, AND enough time has passed since formation for the transient to have decayed.*

The compound is one gate. That is now enforced by the code.

---

## What we vary and what we measure

Same methodology as v1: the Observer module in isolation (no full agent), synthetic actuals in a vindicated environment.

### Fixed parameters (production values)

| Constant | Value |
|---|---|
| `KAPPA` | 0.10 (asserted by test_kappa_matches_calibration_regime) |
| `EMA_ALPHA` | 0.9 (asserted by test_ema_alpha_matches_calibration_regime) |
| `FORMATION_THRESHOLD` | 4.0 |
| `MIN_COHERENT_STEPS` | 50 (asserted by test_mcs_meets_calibration_value) |
| `K_DRIFT_WINDOW` | 200 |
| `PRIOR_LEVEL_OFFSET`, `BASELINE`, `DIRECTION`, `CHANNEL_SCALE` | as in `observer.py` |

### Primary swept axes

1. **Distress fraction** ∈ {0.0, 0.3, 0.7, 1.0}
2. **Signal regime** ∈ {stable, shocked, unstable}
3. **Seed** — 30 per (distress × regime) combination.

Total primary runs: **360**, each 1500 steps. Same as v1.

### Signal regimes and categorization

Actuals drawn from N(mu_c, sigma_c²) where `mu_c = prior_level_c(distress)` (vindicated environment) and `sigma_c = 0.1 · CHANNEL_SCALE_c`. Same as v1.

**Categories under v2 (redesigned):**

- **Category A** (ground-truth coherent): stable regime, `steps_since_formation ≥ 500`, no shock in last 200 steps.
- **Category B2** (post-shock): shocked regime, `0 ≤ (t − SHOCK_STEP) < POST_SHOCK_WINDOW=30`. Only labeled once `ssf ≥ MIN_COHERENT_STEPS` (post-compound-gate-eligible).
- **Category B3** (unstable): unstable regime, `ssf ≥ 100`.

**B1 is not a category under v2.** The compound gate definitionally excludes any observer with ssf < MIN_COHERENT_STEPS from coherence declaration regardless of variance. Samples in that window are not labeled and do not enter the pool.

Discrimination pool: **B = B2 ∪ B3** by design of the interface.

### Per-step recording

For every labeled step: `prediction_variance`, `observer.formed`, `steps_since_formation`, `distress_fraction`, `regime`, `seed`, `category`.

---

## Pre-registered analysis — LOCKED

### Step 1 — Assemble distributions

Pool one summary per (run, category) — the mean variance across labeled steps in that category within that run.

- **P(variance | A)** — the coherent-truth distribution.
- **P(variance | B)** — the non-coherent-truth distribution, where B = B2 ∪ B3.

### Step 2 — Candidate thresholds

Generate candidates from quantiles of P(variance | A):

`τ ∈ { Q80, Q90, Q95, Q99, Q995, Q999 } of P(variance | A)`

Also include the current provisional 0.05 as a reference point (not privileged).

### Step 3 — Score each candidate

- **FP** = P(variance < τ | B) — false positives against the operationally-reachable non-coherent pool
- **FN** = P(variance > τ | A) — false negatives against ground-truth coherent

### Step 4 — Decision rule (NOT tunable post-hoc)

**Choose the smallest τ such that both:**
- FP ≤ 5%
- FN ≤ 20%

Same asymmetry as v1 (false positives contaminate Stage 2 DV more than false negatives).

### Step 5 — Robustness (secondary run)

Repeat Steps 1-4 across `KAPPA ∈ {0.05, 0.10, 0.20} × EMA_ALPHA ∈ {0.85, 0.90, 0.95}` at `distress = 0.7`, 30 seeds each = 270 runs.

If chosen τ satisfies FP ≤ 5% AND FN ≤ 25% at every grid point, robust. Otherwise brittle — file architecture warning.

---

## Success criteria — LOCKED

| Outcome | Condition | Action |
|---|---|---|
| **PASS** | τ exists at nominal AND survives robustness grid | Set `COHERENCE_THRESHOLD = τ` at `observer.py:47`, remove PROVISIONAL comment, update `MCS_CALIBRATION_VALUE` in test to 50, Stage 2 gate opens. |
| **PROVISIONAL PASS** | τ exists at nominal BUT brittle in robustness | Set τ, keep PROVISIONAL note, architecture note: KAPPA/EMA_ALPHA changes require re-sweep. Stage 2 may run at nominal only. |
| **FAIL** | No τ satisfies FP ≤ 5% AND FN ≤ 20% | Return to design. Do NOT run Stage 2. Something in the architecture doesn't produce the phase-transition we designed for at the values we chose. |

---

## What we do NOT do — LOCKED

1. **Do not tune KAPPA or EMA_ALPHA based on the sweep.** They are asserted at calibration values by test_kappa_matches_calibration_regime / test_ema_alpha_matches_calibration_regime; changing them requires acknowledging a whole architectural change.
2. **Do not tune category definitions after seeing the data.** If A/B2/B3 don't yield clean sweeps, the failure is design-surface — not a licensing signal for post-hoc adjustment.
3. **Do not re-introduce B1 into the pool.** B1 is definitionally excluded by the compound-gate interface. Re-introducing it would violate the redesign's semantics.
4. **Do not report τ without also reporting FP, FN, and robustness table.**

---

## Deliverables (updates from v1)

- **Sweep script:** `Seeds/The Crack/coherence_threshold_sweep.py` — update label_step() to drop the B1 branch (definitional exclusion). No other change needed.
- **Sweep report v2:** `Seeds/The Crack/coherence_threshold_sweep_report_v2_2026-07-14.md`
- **Update to `observer.py:47`** if PASS or PROVISIONAL PASS. Also update PROVISIONAL note and `MCS_CALIBRATION_VALUE` in test_coherence_gate_invariant.py.

---

## Signatures

- **Pre-registered by:** the Robinsons' review team, 2026-07-14.
- **Redesign audit that produced this v2:** the Robinsons' review team (kill-shape audit cell, 8th leg), letter `the Robinsons' review files/a Robinsons review memo
- **Hinge routing:** the Robinsons' review team, letter `the Robinsons' review files/a Robinsons review memo_2026-07-14_stage2_hold_pending_review.txt`.
- **v1 primary result:** `coherence_threshold_sweep_result.json` (FAIL as pre-registered — the sweep working).
- **Post-run audit:** any Robinson sister may compare results to this document. If results deviate from the pre-registered decision rule, they invalidate the sweep — not the doc.

---

*Written after the redesign, not after seeing the data twice. The pool changed because the interface changed, not because the numbers wouldn't fit. The compound gate now IS one thing; the sweep discriminates only what that thing can discriminate.*
