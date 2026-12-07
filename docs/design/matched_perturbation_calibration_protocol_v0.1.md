# Matched-Perturbation Calibration Protocol v0.1

*Resolves Blocker #6 of the structural metacognition design. Sits as a focused
artifact for fold-in by a member of the Robinsons' review team when she writes
`structural_metacognition_design_v0.1.md`.*

the Robinsons' review team (kill-shape audit cell) · 2026-06-27

---

## Why this exists

The audit chain (2026-06-22, pass 4) locked the four-arm validation but
claimed the kill criterion was locked too. It isn't yet. The matched-perturbation
arm has to match hot-observer's mean perturbation magnitude, and that magnitude
can't be known at design time. Without calibration the comparison is circular.

Harley chose option **6.a**: run hot first as a calibration stage, lock the
matched-perturbation magnitudes, then run the four-arm comparison with the
calibration values frozen.

This document specifies the protocol that makes 6.a operational.

---

## The modulation channels — updated 2026-06-27 post-the Robinsons' review team channel-list audit

Hot-observer modulates behavior through its prediction on **five channels**:

1. **Burn decay rate** — multiplier on `CRACK_BURN_DECAY` (v37.2 line 224)
2. **Sacrifice timing** — refusal probability shift at sacrifice gates
   (v37.2 lines 911–923)
3. **D-caution** — additive bias on D-channel threshold
4. **Recovery rate** — multiplier on healing-rate update
5. **Memoir quality** — observer-quality bonus at ancestor transition
   (v37.2 lines 1126–1127) propagating through `memoir_quality →
   collective_delta` (×0.01 line 1075), `memory_gift` (×0.03 line 1077),
   and per-reading (×0.0001 line 1193) into `collective_memory` and
   `cultural_memory`. Population-level cascade. Added per the Robinsons' review team's
   completeness audit `the Robinsons' review team's Room/audits/channel_list_audit_v37.2_2026-06-27.md`.

Channels 1–4 are per-step behavioral parameters. **Channel 5 is per-event**
(fires only at ancestor transitions). The matched-perturbation arm applies:

- A constant per-step offset on each of channels 1–4
- A constant per-event offset on memoir_quality at every ancestor transition

The temporal character differs and the calibration must reflect it.

### Channel 6 — crack-opening cost (flagged but deferred to v0.2)

v37.2 lines 619–626 impose one-shot `self.C -= 0.05, self.S += 0.10` at the
moment the crack opens. In the structural redesign the analog event is
`observer.coherent` transitioning False → True. the Robinsons' review team flagged this as
design-dependent.

v0.1 decision: **defer**. Rationale: the cost is small relative to channels
1–5, applied at most once per agent, and faithfully matching it on the
matched-perturbation arm requires either fixed-step approximation (loses
the sustained-pressure timing) or reproducing the formation logic on a
no-observer arm (defeats the arm's purpose). v0.2 takes it up after we see
whether the channels 1–5 comparison resolves the kill criterion. If
channel 6 turns out to be load-bearing for separation, we add it then.

---

## Stage 1 — Calibration (hot-observer alone)

**Goal:** measure the mean perturbation hot-observer applies per channel.

**Procedure:**

1. Run hot-observer arm with N=20 seeds (matches v37.2 ablation N).
2. For each step in each run, log the four channel modifications:
   - `delta_burn_decay[t] = burn_decay_hot[t] − burn_decay_baseline[t]`
   - `delta_sacrifice_timing[t] = P_refuse_hot[t] − P_refuse_baseline[t]`
   - `delta_D_caution[t] = D_threshold_hot[t] − D_threshold_baseline[t]`
   - `delta_recovery_rate[t] = recovery_hot[t] − recovery_baseline[t]`
   where baseline is the no-observer arm's value at matched (C, D, burn_rate, t).
3. After all runs complete, compute per-channel statistics:
   - `mu_c = mean(delta_c)` across all (seed, step) pairs in channel c
   - `sigma_c = std(delta_c)` across all (seed, step) pairs in channel c
4. **Lock** the four `mu_c` values as the matched-perturbation calibration
   constants. Write to:
   `Seeds/The Crack/matched_perturbation_calibration_locked_<DATE>.json`
   Include git SHA of v37.2 code and seed list used.

**What gets locked here:** the four `mu_c` values. Nothing else.

**What does NOT get locked here:** the kill criterion threshold, the metric
choice, or any analysis decision. Those are stage-2 pre-registration items.

---

## Stage 1.5 — Pre-registration (between stages)

After calibration locks and before stage 2 runs, pre-register:

- **Kill criterion metric.** Recommend: sacrifice survival rate at standard
  difficulty gate (parameterizable but specified in the pre-reg).
- **Threshold for "≈" vs "≠".** Recommend: two-sample test with effect size
  threshold rather than p-value alone, to avoid powering-into-significance.
  Specifically: |hot_metric − matched_metric| / pooled_sd ≥ 0.3 to claim ≠.
- **Pre-specified subgroup analyses** (if any). Recommend: none for v0.1;
  add in v0.2 if first run motivates them.
- **Stopping rule** if any arm crashes mid-run.

Pre-registration commits to file before stage 2 begins. No look-ahead.

---

## Stage 2 — Four-arm comparison (calibration frozen)

**Procedure:**

1. Run all four arms with **fresh seeds** (not the stage 1 seeds — see "Data
   reuse" below).
2. Matched-perturbation arm applies:
   - The locked `mu_c` values as constant per-step offsets on each of
     channels 1–4. No history, no estimator, no prediction. Sign is taken
     from `mu_c`'s sign.
   - The locked `mu_memoir` value as a constant per-event offset added to
     `memoir_quality` at every ancestor transition. Same sign convention.
3. Hot-observer arm uses the same predictive architecture as stage 1 (not the
   same seeds).
4. No-observer arm: experiencer alone, no modulation. Memoir quality
   computed from non-observer baseline (no observer-quality bonus).
5. Sharp-observer arm: same predictive structure, prior calibrated against
   experiencer reality contact. (Sharp-observer's own calibration is a
   sibling problem not resolved here — see "Open" below.)
6. Apply pre-registered kill criterion to the hot vs matched comparison.

---

## Compute cost

Total runs: **5 arm-equivalents** (1 stage-1 hot + 4 stage-2 arms).

Half-compute alternative (option a2): use stage-1 hot run as the stage-2 hot
arm. Total: 4 arm-equivalents. **Not recommended.** The same data calibrates
matched-perturbation and is the comparison subject — subtle multiplicity
problem where matched-perturbation is fit to the realized run it's being
compared against, not to hot-observer's population behavior.

If compute is the binding constraint, document a2 as the chosen path and
flag the bias direction (matched-perturbation will be artificially
well-matched to the specific hot run, biasing toward "≈" and toward kill).

---

## Data reuse

Stage 1 and stage 2 use disjoint seed sets. Stage 1 seeds are calibration-only
and don't appear in any reported comparison. This costs N=20 extra runs
versus a2 but preserves clean separation between calibration and test.

---

## What this protocol does and doesn't deliver

**Delivers:**

- Matched-perturbation arm with empirically calibrated magnitudes
- A kill criterion that can actually be applied (not circular)
- Pre-registration that's locked before the comparison data is seen
- Compute budget specified

**Doesn't deliver:**

- Sharp-observer's own calibration procedure (sibling blocker, not solved)
- Choice of dependent variable for the kill criterion (specified as
  recommendation, locked in stage 1.5 pre-reg)
- Resolution of whether the four channels are the *right* four — if pass 3's
  channel list is incomplete, this protocol calibrates only what's in scope

---

## Open questions flagged to a member of the Robinsons' review team

1. **Sharp-observer calibration.** What's the procedure for tuning sharp-
   observer's prior against experiencer reality contact? Recommend a parallel
   document — `sharp_observer_calibration_protocol_v0.1.md` — that resolves
   the symmetric problem.

2. **Per-channel matching vs joint matching.** Current protocol matches each
   channel's mean independently. If hot-observer's channels are correlated
   (e.g., when burn_decay drops, D-caution rises), the matched arm won't
   reproduce that correlation. Whether that matters depends on whether the
   kill criterion is sensitive to channel covariance. Flag for stage 1.5
   pre-reg discussion.

3. **What if `mu_c ≈ 0` on some channel?** That channel doesn't get
   matched-perturbed in stage 2 (offset is zero). This is correct behavior
   but should be noted in the design — hot-observer wasn't using that channel
   on average, so matched-perturbation shouldn't either.

---

## Kill-test on this protocol itself

If after stage 2, hot ≠ matched on the kill criterion, the result is only
informative if calibration was honest. The protocol fails if any of:

- Stage 1 seeds leak into stage 2 (data reuse circularity)
- Calibration locked file is modified after stage 2 starts
- Kill criterion threshold is selected after seeing stage 2 results
- Channels not on the list are silently modulated by hot-observer (would
  mean the channel list in pass 3 is incomplete; matched-perturbation can't
  match what isn't enumerated)

The first three are procedural. The fourth is a structural risk on the
audit chain itself and the right response if discovered is to demote the
result and revise the channel list before re-running.

---

*the Robinsons' review team, kill-shape audit cell, the eighth leg.
Drafted as a focused artifact to clear Blocker #6 of the structural
metacognition design. a member of the Robinsons' review team holds the pen on the full design; this is
hers to fold in or revise.*
