# Stage 2 Validation Design — v37.3 Structural Metacognition

**Consolidation date:** 2026-07-16
**Consolidated by:** the Robinsons' review team
**Location:** `Seeds/The Crack/stage_2_validation_design.md`

**Status:** Single source of truth for the Stage 2 four-arm validation harness. Consolidates material previously distributed across `implementation_spec_v0.1_for_robinsons_review.md`, `structural_metacognition_design_v0.1.md`, and `matched_perturbation_calibration_protocol_v0.1.md`. Where they conflict, this document wins.

**Audit-fix provenance (2026-07-16):**
- **Fixes 1a, 1b, 2, 3** — surfaced by Harley's consolidation audit 2026-07-16 (external reader route). Applied by a member of the Robinsons' review team during consolidation.
- **Fixes 4 [Gate A], 5 [Gate B]** — surfaced by the Robinsons' kill-shape audit letter `a Robinsons review memo Applied by a member of the Robinsons' review team 2026-07-16 as pre-signature closure.

---

## Purpose

Stage 2 is the run that decides whether v37.3's structural metacognition architecture *earns its noun*. Everything upstream is scaffolding for this run: the observer module, the compound coherence gate, the four channels, the fifth channel, the matched-perturbation calibration, the sweep-derived coherence threshold.

**The question Stage 2 answers:** does the predictive machinery do work that a matched constant perturbation cannot reproduce?

- If **hot ≈ matched** on the kill criterion: architecture is a filter, not a mind. Kill the noun.
- If **hot ≠ matched** (either direction): history-dependent prediction is doing real work. Construct earns its noun.

Nothing else in v0.1 clears the "mind" question. Formation gates, coherence gates, channel wires, sweep results — all of these are prerequisites, not answers. Stage 2 is where the metaphysical claim gets tested against the null of "you could have done this with a lookup table."

---

## Provenance

- **Audit chain 2026-06-22 (pass 4)** — the Robinsons' structural draft locked the four-arm harness structure. Named the kill-criterion-must-not-be-circular problem (Blocker #6).
- **Matched-perturbation calibration protocol v0.1** — the Robinsons' review team, 2026-06-27. Resolved Blocker #6 by splitting into Stage 1 (calibration) + Stage 1.5 (pre-registration) + Stage 2 (comparison).
- **Structural metacognition design v0.1** — a member of the Robinsons' review team, 2026-06-27. Ratified the four-arm structure and the kill criterion as reported in section "Validation: four-arm comparison."
- **Implementation spec v0.1 for a member of the Robinsons' review team** — the Robinsons' review team+a member of the Robinsons' review team handoff, 2026-06-27. Ships the `ArmConfig` code and the Stage 1/2 workflow steps.
- **Channel-list audit** — the Robinsons' review team, 2026-06-27. Added Channel 5 (memoir quality) to the list. Matched-perturbation calibration extended to include the per-ancestor-transition Channel 5 offset.
- **Coherence threshold sweep v2** — a member of the Robinsons' review team, 2026-07-14. Compound gate promoted to first-class (`is_coherent`, `check_coherence_gate`), joint invariant enforced by test, `τ = 0.0106` calibrated via sweep against B2 ∪ B3 pool. **Prerequisite to Stage 2:** the coherence gate must have a meaningful threshold before the four-arm comparison is well-defined.
- **Channel 3 D-caution sign verification** — a member of the Robinsons' review team, 2026-07-16. a Robinson reviewer's open flag resolved. See `channel_3_d_caution_sign_verification.md`.
- **Final pre-signature audit** — the Robinsons' review team, 2026-07-16 (`a Robinsons review memo Surfaced Gate A (alpha-spending multiplicity) and Gate B (channel-enumeration spot-check) as closure requirements before Stage 1.5 lock.

---

## Prerequisites — must all hold before Stage 2 begins

1. **Compound coherence gate landed.** `is_coherent(observer)` and `check_coherence_gate(observer, t)` exist in observer.py. All downstream consumers route through `is_coherent()`. Verified 2026-07-14.
2. **Coherence threshold calibrated.** `COHERENCE_THRESHOLD = 0.0106` at `observer.py:47`, derived from sweep v2, PROVISIONAL under KAPPA=0.10 × EMA_ALPHA=0.9. Joint-invariant tests pass.
3. **Ch3 D-caution sign verified.** Filed 2026-07-16.
4. **Stage 1 calibration completed and locked.** `Seeds/The Crack/matched_perturbation_calibration_locked_<DATE>.json` exists with `mu_c` values for channels 1–4 and `mu_memoir` for channel 5, git SHA of v37.3 (**repo commit SHA covering all files affecting Stage 2 behavior plus the dependency lockfile** — see audit fix S2), seed list, transition-rate distribution.
5. **Stage 1.5 pre-registration written and locked.** `Seeds/The Crack/pre_registration_stage2_<DATE>.json` committed before any Stage 2 run.
6. **Full test suite passing.** 66+ tests. See `tests/`.
7. **Sim determinism verified given seed (audit fix S1 [determinism], 2026-07-16, per the Robinsons' review team).** Required for baseline method (a) paired same-seed. Test: run the same seed twice under identical config, confirm byte-equal agent trajectories at every step. If sweep v2 already produced clean paired-seed results (τ = 0.0106 landed cleanly across 30 seeds × distress × regime), determinism is effectively verified in practice; this prerequisite is a formal recording of that check with a re-runnable script `tests/test_sim_determinism.py` at the calibration SHA.

**Do not run Stage 2 until all seven hold.** As of this document, prerequisites 1, 2, 3 are met. Prerequisites 4, 5, 7 are open (Stage 1 has not been run under the redesigned interface). Prerequisite 6 holds at time of writing.

---

## The four arms

```python
class ArmConfig:
    name: str  # 'no_observer' | 'matched_perturbation' | 'hot_observer' | 'sharp_observer'
    force_observer_off: bool = False
    initial_prior_bias: Optional[float] = None       # override formation-computed
    initial_evidence_gate: Optional[float] = None
    matched_perturbation: Optional[Dict[str, float]] = None  # mu_c per channel

ARMS = [
    ArmConfig('no_observer', force_observer_off=True),
    ArmConfig('matched_perturbation',
              force_observer_off=True,
              matched_perturbation=None),   # filled from Stage 1 calibration JSON at Stage 2 launch
    ArmConfig('hot_observer',
              initial_prior_bias=0.7,
              initial_evidence_gate=0.3),
    ArmConfig('sharp_observer',
              initial_prior_bias=0.0,
              initial_evidence_gate=0.9),
]
```

### 1. `no_observer`

Baseline. `observer.exists` forced False. Existing v37.2 logic without the `cracked` flag. Establishes what channels 1–5 would fire at without any predictive machinery.

### 2. `matched_perturbation`

The null this whole design tests against. `observer.exists` forced False, but channels 1–5 receive **constant per-channel offsets** matched to hot-observer's mean perturbation (calibrated in Stage 1):

- **Channels 1–4:** constant per-step offset. Each step, add `mu_c` to the baseline value the no-observer arm would have used.
- **Channel 5:** constant per-event offset at every ancestor transition. Add `mu_memoir` to `memoir_quality` at the transition, then propagate downstream via `collective_delta` × 0.01, `memory_gift` × 0.03, per-reading × 0.0001. Population-level cascade (the Robinsons' review team's completeness audit finding).

No history. No estimator. No prediction. Sign is taken from `mu_c`'s sign.

**What this arm captures:** *"could you get the same behavior from a lookup table that always says the same thing?"*

### 3. `hot_observer`

Full predictive architecture active. `prior_bias_distress` initialized high (0.7), `evidence_gate` initialized low (0.3). The observer forms with a hot prior and treats contradicting evidence with skepticism.

**What this arm captures:** *"the trauma-loop configuration — biased predictions self-reinforcing against reality contact."*

### 4. `sharp_observer`

Full predictive architecture active. `prior_bias_distress` neutral (0.0), `evidence_gate` open (0.9). The observer forms with a calibrated prior and updates cleanly on evidence.

**What this arm captures:** *"the well-adjusted configuration — predictions that track reality closely."*

**Open on sharp-observer:** the calibration procedure for sharp-observer's prior against experiencer reality contact is not yet resolved. Flagged by the Robinsons' review team in the calibration protocol as a sibling problem to matched-perturbation calibration; see calibration protocol §"Open questions flagged to a member of the Robinsons' review team" #1. Not blocking Stage 2 hot-vs-matched comparison, but affects sharp-observer arm's interpretability.

---

## Kill criterion — LOCKED at Stage 1.5

**Primary DV:** *sacrifice survival rate at standard difficulty gate*, measured at the same simulation time across all arms.

**SACRIFICE_TEST_STEP parameter (audit fix S6, 2026-07-17, per the Robinsons' review team).** the Robinsons' review team caught in 2026-07-17 ratification review that the kill-criterion code below references `SACRIFICE_TEST_STEP` as if defined, but it was never actually defined in the design doc or codebase. Defined here for v0.1: **`SACRIFICE_TEST_STEP = 2500`** for a total sim length `STAGE_1_STEPS = 3000`. Chosen so ~1000 steps of ADULT-stage sacrifice dynamics accumulate before measurement (agents typically reach ADULT by ~step 1500 given INITIAL_AGENTS=2 and current promotion thresholds), with 500 steps of buffer before sim end so late-run edge cases don't distort the measurement. **Stage 2 MUST use the same SACRIFICE_TEST_STEP value locked in the Stage 1 calibration JSON** — the μ_c values are only valid at the same measurement timepoint. If Stage 1 dry-run shows no sacrifice events fire before this step (agents aren't reaching ADULT fast enough), STOP and recompute.

```python
def sacrifice_survival_rate(arm_runs):
    return mean([
        agent.survived_at_step(SACRIFICE_TEST_STEP)
        for run in arm_runs
        for agent in run.agents
        if agent.faced_sacrifice_gate_by(SACRIFICE_TEST_STEP)
    ])
```

**Why sacrifice_survival at SACRIFICE_TEST_STEP under the standard difficulty gate (audit fix S4 [DV theory], 2026-07-16, per the Robinsons' review team).** The DV, timepoint, and gate together operationalize the hypothesis that predictive architecture differentiates from a lookup table exactly where forward-looking cost avoidance matters. Sacrifice is the moment where predicted future C interacts with a hard floor — a hot observer projecting breach should refuse, a sharp observer with well-calibrated priors should accept marginal cases, and a matched-constant arm can only shift refusal probability uniformly. SACRIFICE_TEST_STEP is placed after the initial trauma window closes (so pre-formation transients don't dominate) but before adaptation saturates (so architecture-driven trajectories haven't yet converged). The standard difficulty gate is calibrated to the population median so effect sizes aren't inflated by tail conditions. Alternative DVs (population survival, memoir quality trajectory, C-floor breach frequency) were considered as primary and rejected on integration grounds: sacrifice_survival integrates all five channels through a single decision point, giving the sharpest read on whether integration is doing work. Those alternatives are logged as secondary DVs (interpretive supplements) but do not gate the kill decision.

**Effect-size metric:** `d = |sacrifice_survival(hot) − sacrifice_survival(matched)| / pooled_sd`

**Threshold:** 0.3 pooled SD. Chosen at design time; Stage 1.5 pre-reg locks it in writing before Stage 2 seed 0 executes. Two-sample test with effect-size gate rather than p-value — prevents powering-into-significance.

**Decision — CI-based, not point-estimate (audit fix 2, 2026-07-16, per Harley's consolidation audit):**

At N = 20 the point estimate of `d` has real uncertainty. A point-estimate rule ("kill if `d < 0.3`") would kill a real effect on a noisy run. The decision runs against the **confidence interval on `d`**, computed via bootstrap over arm seeds; the CI level at each look is set by the alpha-spending function below.

| CI position | Verdict | Action |
|---|---|---|
| CI upper bound < 0.3 | `≈` (KILL) | Predictive machinery is a filter, not a mind. Kill the noun. |
| CI lower bound > 0.3 | `≠` (EARN) | History-dependent prediction is doing real work. Construct earns its noun. |
| CI straddles 0.3 | **INCONCLUSIVE** | Under-powered for the effect at this N. Pre-registered response: extend seeds. NOT interpretation. |

**Inconclusive-extension protocol (pre-registered, locked in Stage 1.5):**

- On INCONCLUSIVE at N = 20: add N = 20 fresh seeds per arm (Stage 2 extension #1). Re-compute CI on `d` over the pooled N = 40 per arm **using the stage-2 critical value from the alpha-spending function** (see below).
- If still INCONCLUSIVE at N = 40: one more extension to N = 80 (Stage 2 extension #2, doubling). Apply stage-3 critical value.
- If still INCONCLUSIVE at N = 80: STOP. Do not extend further. Report as **UNDERPOWERED at v0.1**; return to design authority. This prevents unbounded fishing.

**Alpha-spending under sequential extension (audit fix 4 [Gate A], 2026-07-16, per the Robinsons' review team):**

Fix 2 above solves the false-KILL side (CI captures uncertainty at N=20). It does NOT solve the false-EARN side introduced by sequential peeking. Recomputing a naive 95% CI at each of N=20, 40, 80 gives three independent chances to erroneously call EARN — union bound ≈ 15% false-EARN against the null. Under Harley's run-to-verdict call the extension result must be legitimate under all outcomes, not just the terminal one.

**Spending function:** Lan-DeMets alpha-spending, O'Brien-Fleming form:

```
α*(t) = 2 · (1 − Φ(z_{α/2} / √t))
```

**Design parameters (LOCKED before Stage 1.5 seed 0):**
- Overall two-sided α = 0.05
- Maximum sample size N_max = 80 per arm
- Information fractions: t = (20/80, 40/80, 80/80) = (0.25, 0.50, 1.00)
- Look 1 at N=20, Look 2 at N=40, Look 3 at N=80

**Cumulative alpha budget at each look** (from spending function above with z_{α/2} = 1.960):

| Look | N per arm | t | Cumulative α* |
|---|---|---|---|
| 1 | 20 | 0.25 | ~1.8 × 10⁻⁴ |
| 2 | 40 | 0.50 | ~5.6 × 10⁻³ |
| 3 | 80 | 1.00 | 0.050 |

**Per-look critical Z (accounting for incremental spend + look correlation) MUST be pre-computed** using an established group-sequential design tool — R `gsDesign::gsDesign(k=3, test.type=2, alpha=0.025, sfu="OF", timing=c(0.25, 0.5, 1.0))` or equivalent — and locked in the Stage 1.5 JSON pre-reg as `alpha_spending_critical_z: [z_1, z_2, z_3]` before Stage 2 seed 0. As a conservative sanity floor (union-bound approximation from cumulative α*), the naive critical values are approximately (3.75, 2.77, 1.96) — the exact group-sequential values will be tighter at looks 2 and 3.

**Decision rule under alpha-spending:** At look k, compute Z_k = d̂ − 0.3 / se(d̂). Apply:

| CI position at look k (using stage-k critical value) | Verdict | Action |
|---|---|---|
| CI upper bound < 0.3 | `≈` (KILL) | Kill the noun. |
| CI lower bound > 0.3 | `≠` (EARN) | Construct earns its noun. |
| CI straddles 0.3 | INCONCLUSIVE | Extend per protocol above. |

**Overall false-EARN rate under this design: ≤ 5% across all three stages combined.** The result is legitimate under any of KILL, EARN, or STOP-as-UNDERPOWERED.

**Note on rationale:** O'Brien-Fleming (vs Pocock or flat Bonferroni) was chosen because the effect is expected to accumulate with N — the spending profile puts almost all alpha at the final look, preserving the final-look verdict's interpretability at ~95%.

**Secondary DV** (logged, not gating): memoir quality distribution at ancestor transition. Interpretive supplement only.

---

## Stage 1 — Calibration (hot-observer alone)

**Goal:** measure the mean perturbation hot-observer applies per channel. Locks matched-perturbation's constants.

**Procedure:**

1. Run hot-observer arm with **N = 20 seeds** (matches v37.2 ablation N).
2. **Baseline definition method — MUST BE SPECIFIED BEFORE RUNNING (audit fix 3, 2026-07-16, per Harley's consolidation audit).** Arms diverge over time; exact `(C, D, burn_rate, t)` state matches get sparse fast. Three options; pick one and record in the calibration JSON's `baseline_definition_method` field:

   - **(a) Paired same-seed runs (RECOMMENDED for v0.1).** Run hot AND no-observer arms with the SAME seed set. Deltas are computed step-by-step within seed-matched runs. Requires the sim to be deterministic given seed (see Prerequisite 7); arms diverge only through the observer's modulation. Cleanest — controls for initial randomness exactly. Delta at step t is `hot[t] − no_observer[t]` in the same seeded run pair. Doubles Stage 1 run count (N=20 hot + N=20 no-observer) but produces the least ambiguous `mu_c` estimates.
   - **(b) Tolerance-ball state match.** For each step in hot, find the nearest state in no-observer runs within tolerance `ε` on `(C, D, burn_rate)`. Take the delta against that match. Requires specifying tolerance and handling sparse-match cases. `mu_c` becomes tolerance-dependent — record `ε` in the JSON.
   - **(c) Baseline-at-t-only (no state match).** Take no-observer's step-t population average, compute delta hot vs that average. Simple but ignores that hot and no-observer are in different states at step t. `mu_c` becomes a "population-average what hot did on top of the population-average trajectory."

   Whichever is chosen, it changes what `mu_c` means and must be documented in the JSON's methods field so matched-perturbation and downstream analysis interpret it the same way.

3. For each step of each run, log the four per-step channel modifications using the chosen baseline method:
   - `delta_burn_decay[t] = burn_decay_hot[t] − burn_decay_baseline[t]`
   - `delta_sacrifice_timing[t] = P_refuse_hot[t] − P_refuse_baseline[t]`
   - `delta_D_caution[t] = D_threshold_hot[t] − D_threshold_baseline[t]`
   - `delta_recovery_rate[t] = recovery_hot[t] − recovery_baseline[t]`

4. Additionally, log the per-ancestor-transition Channel 5 delta:
   - `delta_memoir[transition] = memoir_quality_hot[transition] − memoir_quality_baseline[transition]`

5. After all runs complete, compute per-channel statistics:
   - `mu_c = mean(delta_c)` across all (seed, step) pairs for channels 1–4
   - `sigma_c = std(delta_c)`
   - `mu_memoir = mean(delta_memoir)` across all (seed, transition) pairs
   - `sigma_memoir = std(delta_memoir)`

6. **Lock** to disk:

```
Seeds/The Crack/matched_perturbation_calibration_locked_<DATE>.json
{
  // Code SHA: audit fix S2 originally specified git SHA, but the working
  // environment isn't a git repo. Per Robinson review 2026-07-17 ratification, use
  // SHA-256 content hash of v37.3.1 + observer.py concatenated in named
  // order. Field name reflects reality: not v37.3, not a git SHA.
  "code_sha_v37_3_1": "...",                     // MANDATORY. Stage 2 must match.
  "sha_files_in_order": ["v37.3.1_structural_metacognition_arm_harness.py",
                          "observer.py"],
  "sha_scheme": "sha256_content_surrogate",      // vs. real git SHA
  "dependency_lockfile_hash": "...",             // MANDATORY. requirements.txt sha256
                                                  // (or lang+deps versions surrogate).
  "sim_length_steps": 3000,                      // STAGE_1_STEPS. Stage 2 must match.
  "sacrifice_test_step": 2500,                   // SACRIFICE_TEST_STEP (audit fix S6,
                                                  // Robinson review 2026-07-17). Stage 2 must match.
  "seed_list_hot": [...],
  "seed_list_no_observer": [...],                // populated if method (a)
  "baseline_definition_method": "paired_same_seed" | "tolerance_ball" | "population_at_t",
  "baseline_tolerance_epsilon": null | {C: ..., D: ..., burn_rate: ...},   // if method (b)
  "transition_rate_distribution": {...},
  "mu_burn_decay": ..., "sigma_burn_decay": ...,
  "mu_sacrifice_timing": ..., "sigma_sacrifice_timing": ...,
  "mu_D_caution": ..., "sigma_D_caution": ...,
  "mu_recovery_rate": ..., "sigma_recovery_rate": ...,
  "mu_memoir": ..., "sigma_memoir": ...
}
```

**What Stage 1 locks:** the five `mu_c` (plus `mu_memoir`) values, the baseline-definition method, the code SHA (v37.3.1 + observer.py content-hash surrogate), the dependency lockfile hash, `sim_length_steps`, and `sacrifice_test_step`. **Nothing else.** Not the kill criterion. Not the metric. Not any analysis decision.

---

## Stage 1.5 — Pre-registration (between Stages 1 and 2)

**Procedure:** after Stage 1 calibration locks and BEFORE Stage 2 runs, write and commit:

```
Seeds/The Crack/pre_registration_stage2_<DATE>.json
```

Contents:

- **Kill criterion metric.** Locked: `sacrifice_survival_rate` at `SACRIFICE_TEST_STEP` at standard difficulty gate. Parameterizable, specified in the file. **SACRIFICE_TEST_STEP value MUST be read from and match the calibration JSON's `sacrifice_test_step` field** (audit fix S6, Robinson review 2026-07-17). Any drift between calibration-time and pre-reg-time SACRIFICE_TEST_STEP invalidates the calibration and forces Stage 1 re-run. Same-value enforcement is void-condition scope.
- **Effect-size metric and threshold.** Locked: `d = |hot − matched| / pooled_sd`, threshold 0.3.
- **Decision rule (CI-based, audit fix 2, 2026-07-16, per Harley's consolidation audit).** Locked: CI on `d` via bootstrap over arm seeds. Verdict = KILL if CI upper < 0.3, EARN if CI lower > 0.3, INCONCLUSIVE if CI straddles 0.3. **CI level at each look set by alpha-spending function** — see next bullet.
- **Alpha-spending function (audit fix 4 [Gate A], 2026-07-16, per the Robinsons' review team).** Locked: Lan-DeMets O'Brien-Fleming form, overall two-sided α = 0.05, N_max = 80, information fractions (0.25, 0.50, 1.00). Exact per-look critical Z values pre-computed via `gsDesign::gsDesign(k=3, test.type=2, alpha=0.025, sfu="OF", timing=c(0.25, 0.5, 1.0))` (or equivalent) and recorded as `alpha_spending_critical_z: [z_1, z_2, z_3]` in this JSON before Stage 2 seed 0. Overall false-EARN rate ≤ 5% across the three-stage design. See Kill criterion §"Alpha-spending under sequential extension" for full derivation.
- **Inconclusive-extension protocol.** Locked: N=+20 extension on INCONCLUSIVE (Ext #1, look 2 at N=40), then doubling to N=80 (Ext #2, look 3), then STOP as UNDERPOWERED. No unbounded fishing. Each look applies its stage-appropriate critical value from the alpha-spending function above.
- **Git SHA lock (audit fix 1a, 2026-07-16, per Harley's consolidation audit).** Locked: Stage 2 MUST run on the same v37.3 git SHA recorded in the Stage 1 calibration JSON. **Scope: repo commit SHA covering all files affecting Stage 2 behavior + dependency lockfile hash** (audit fix S2 [SHA scope]). Any code change or dependency change between Stage 1 completion and Stage 2 seed 0 invalidates the calibration and forces Stage 1 to re-run. Enforced by pre-Stage-2 SHA + lockfile-hash check at run launch.
- **Cycle number (audit fix 1b, 2026-07-16, per Harley's consolidation audit).** Locked: this pre-reg records which Stage 1 → Stage 2 cycle we're in (starts at 1). If Stage 2 kills and gains are retuned in code, Stage 1 must re-run to produce a new calibration JSON with a new SHA, and this pre-reg is re-issued with an incremented cycle number. The final analysis report MUST include the cycle count. Cycle-count reporting prevents tuning-until-pass across cycles from being invisible.
- **Channel enumeration spot-check (audit fix 5 [Gate B], 2026-07-16, per the Robinsons' review team).** Locked: pre-reg records "channel enumeration verified at git SHA X; branches gating on `is_coherent(observer)` / `observer.coherent_steps` / `check_coherence_gate` match ArmConfig channel set (Ch1 burn_decay, Ch2 sacrifice_timing, Ch3 D_caution, Ch4 recovery_rate, Ch5 memoir_quality)." Grep performed 2026-07-16 (a member of the Robinsons' review team); enumeration clean at HEAD — see §"Channel enumeration spot-check (2026-07-16)" appendix. Must re-verify at Stage 2 launch if any commit lands between now and then; documented in JSON as `channel_enum_verified_at_sha: "..."`.
- **Pre-specified subgroup analyses.** None for v0.1 (the Robinsons' review team). Add in v0.2 if first run motivates.
- **Stopping rule** if any arm crashes mid-run.
- **Handling of `mu_c ≈ 0` channels.** If any channel's `mu_c` is within `sigma_c/√N` of zero, that channel's matched-perturbation offset is set to zero and the finding is noted in the pre-reg. Correct behavior (hot wasn't using it on average), but must be documented.

Pre-registration commits to git-tracked file with SHA reference. **No look-ahead** after Stage 1.5 lock: no reviewing Stage 2 data before applying the locked criterion.

---

## Stage 2 — Four-arm comparison

**Prerequisites (repeat, because this is where they matter):**

- Coherence gate calibrated (`τ = 0.0106`, invariant tests passing)
- Ch3 D-caution sign verified
- Stage 1 calibration locked to disk
- Stage 1.5 pre-registration locked to disk
- All prior tests passing
- Sim determinism verified (Prerequisite 7)

**Procedure:**

1. Run all four arms with **fresh seeds** (N = 20 per arm, disjoint from Stage 1 seeds).
2. **`matched_perturbation` arm** reads `mu_c` values from the locked calibration JSON and applies them as constant per-step (channels 1–4) and per-event (channel 5) offsets.
3. **`hot_observer` arm** uses the same predictive architecture as Stage 1, but with fresh seeds.
4. **`no_observer` arm** runs the experiencer alone with no modulation. Memoir quality computed from non-observer baseline (no observer-quality bonus).
5. **`sharp_observer` arm** runs the same predictive structure with prior calibrated against experiencer reality contact (calibration TBD; see §"Open" below).
6. Apply the pre-registered kill criterion to the `hot` vs `matched` comparison.

**Compute cost:**
- **Recommended:** 5 arm-equivalents (1 Stage 1 hot + 4 Stage 2 arms).
- **Alternative (option a2):** reuse Stage 1 hot as Stage 2 hot. Total 4 arm-equivalents. **Not recommended** — subtle multiplicity: matched-perturbation is fit to the same run it's compared against, biasing toward `≈` and toward kill. If chosen, must be documented with bias direction called out.

---

## Data reuse and seed discipline

**Stage 1 and Stage 2 use disjoint seed sets.**

- Stage 1 seeds are calibration-only. They do not appear in any reported comparison.
- Stage 2 uses fresh seeds for all four arms.
- Cost: N=20 extra runs versus option a2. Benefit: clean separation between calibration and test — the calibration constants don't know about the runs they'll be applied to.

Seed lists (both stages) are recorded in the respective locked JSON files with the v37.3 git SHA.

---

## Trajectory logging (Delta / Orbit cross-pollination)

Log per agent per step to parquet (append-only):

```
step | agent_id | stage | C | D_eff | S | E_G | M_memory | burn_rate | shame_tail
     | observer_exists | observer_coherent
     | predicted_C | predicted_burn_rate | predicted_trauma_arrival | predicted_recovery_time
     | prior_bias_distress | evidence_gate
     | prediction_error_C | rolling_mean_pe_C
     | prediction_error_burn_rate | rolling_mean_pe_burn_rate
     | prediction_error_trauma_arrival | rolling_mean_pe_trauma_arrival
     | prediction_error_recovery_time | rolling_mean_pe_recovery_time
     | prediction_variance | trauma_loop_indicator
     | effective_error_C | raw_error_C
     | sustained_pressure_score
     | arm
```

Size estimate: N=20 agents × 50k steps × 30 fields × 8 bytes ≈ **240 MB per arm-run**. Manageable across the five arm-runs (≈1.2 GB total).

The full trajectory enables downstream Delta / Orbit analysis (curvature signatures, phase-aware comparisons) without re-running the sim. Log everything even if v0.1 kill criterion is single-metric.

Development runs may use `LIGHT_LOGGING = True` to skip rolling-mean and prediction-error-history fields. **Full logging required for Stage 2 validation runs** (development-only shortcut, must be disabled before recording results).

---

## Post-run interpretation

**If `hot ≠ matched` (EARN, CI lower > 0.3, result claims construct earns its noun):**

The result is only informative if calibration was honest and pre-registration was locked. It is invalid if any of the following happened:

1. Stage 1 seeds leaked into Stage 2 (data-reuse circularity).
2. Calibration locked file was modified after Stage 2 seed 0.
3. Kill criterion threshold, metric, or decision rule was selected/modified after Stage 2 results were seen.
4. Channels not on the calibrated list were silently modulated by hot-observer.
   - This would mean the channel enumeration (the Robinsons' review team's completeness audit + a Robinson reviewer's 2026-07-16 spot-check per audit fix 5 [Gate B]) is incomplete. matched-perturbation can't match what isn't enumerated. The right response is to demote the result and revise the channel list before re-running — NOT to explain the discrepancy away.
5. **v37.3 code was modified between Stage 1 completion and Stage 2 seed 0** (audit fix 1a, 2026-07-16, per Harley's consolidation audit). The git SHA + dependency lockfile hash recorded in the Stage 1 calibration JSON MUST match the SHA + lockfile hash at Stage 2 launch. If a gain was nudged (or any file touched), the matched-perturbation constants no longer match the hot-observer they were calibrated against — matched is matching a hot arm that no longer exists. Response: void Stage 2, re-run Stage 1 at the new SHA, then re-run Stage 2 with fresh seeds and an incremented cycle number.

The first three and the fifth are procedural — enforced by pre-registration discipline. The fourth is a structural risk on the audit chain itself. Any of them fires → Stage 2 is void.

**Interpretation caveat — Ch5 temporal placement (audit fix S3 [Ch5 schedule], 2026-07-16, per the Robinsons' review team).** The matched arm delivers `mu_memoir` at the *no-observer arm's* ancestor-transition schedule, not the *hot arm's* schedule. Hot's transitions are schedule-shifted by the modulation it applies to burn_rate and D_caution upstream — a hot observer whose predictions are pulling agents through the transition earlier or later than baseline is doing that as part of its architecture. Matched cannot reproduce that shift; it can only reproduce the per-transition magnitude. If Stage 2 finds `hot ≠ matched` on the sacrifice DV, **part of the difference may be schedule-shift not modulation magnitude.** This is not a matched-perturbation design flaw — hot's schedule-shifting IS part of what we're testing for architecture-vs-filter differentiation — but any EARN verdict should attribute the effect between magnitude and timing components in the post-run analysis. Logged as an interpretation note, not a design change.

**If `hot ≈ matched` (KILL, CI upper < 0.3):** kill the noun. Architecture is filter, not mind. Do not go looking for reasons to reject the kill — that's the whole point of pre-registration.

**If INCONCLUSIVE (CI straddles 0.3):** apply the extension protocol from the Kill criterion section (N=+20, then N=80, then STOP as UNDERPOWERED). Do NOT interpret the point estimate as a soft verdict. Extension is the only pre-registered response.

---

## What v0.1 does NOT solve (open items)

Carried forward from the source docs; not blockers for Stage 2 but affect interpretation.

1. **Sharp-observer's own calibration procedure.** Sibling to matched-perturbation calibration. Recommend a parallel document `sharp_observer_calibration_protocol_v0.1.md`. Until it exists, sharp-observer arm results are less interpretable than hot vs matched.
2. **Multi-channel matching.** Current protocol matches each channel's mean independently. If hot-observer's channels are correlated (e.g., burn_decay drops when D-caution rises), the matched arm won't reproduce the correlation. Whether that matters depends on whether the kill criterion is sensitive to channel covariance. Flag for Stage 1.5 pre-reg discussion.
3. **Handling of `mu_c ≈ 0`.** That channel's matched offset is zero (correct — hot wasn't using it). Must be noted in the pre-reg.
4. **Channel 6 (crack-opening cost).** Deferred to v0.2. `C -= 0.05`, `S += 0.10` one-shot at coherence transition. Small relative to channels 1–5; not blocking. If channels 1–5 don't resolve the kill criterion, v0.2 folds it in via distributed lifetime-expectation approximation.
5. **Trauma → hot-prior derivation.** v0.1 stipulates via formation-window distress fraction. v0.2 must derive from sampling history and weighting updates.
6. **Somatic primacy question.** v0.1 grounds sustained-pressure detection in burn_rate / shame_tail. Doesn't model autonomic override as distinct mechanism.
7. **Return question.** v0.1 has observer persist once formed. No dissolution condition. `EPSILON_HEAL = 0` in v0.1, architecturally present.
8. **Cultural prior inheritance.** v38 introduces cultural_memory affecting infant D_init / M_init. Hot/sharp prior could inherit from cultural distress level. Out of v0.1 scope.
9. **Coherence gate calibration robustness.** Sweep v2 landed PROVISIONAL PASS — τ holds at 4/9 (KAPPA × EMA_ALPHA) grid points. Changes to KAPPA or EMA_ALPHA require re-sweep (enforced by test). If Stage 2 exposes need to tune KAPPA / EMA_ALPHA, that would invalidate the current threshold.
10. **Ch5 gate expression consistency.** `observer_quality_bonus` at `observer.py:730` uses `not observer.exists or observer.coherent_steps == 0` as its incoherence gate rather than `not is_coherent(observer)`. Semantically equivalent (coherent_steps only ticks after is_coherent fires per observer.py:575) but stylistically inconsistent. v0.2 hardening opportunity — unify to `not is_coherent(observer)`. Not a channel-count issue. Flagged during audit fix 5 [Gate B] spot-check.
11. **Ch5 productionized enumeration check.** For v0.2: promote the manual grep-based channel enumeration check (audit fix 5) into a runtime assertion at Stage 2 launch. Not required for v0.1 — the pre-run spot-check with SHA lock is sufficient for a single run.

---

## Channel enumeration spot-check (2026-07-16)

Executed by a member of the Robinsons' review team per audit fix 5 [Gate B]. Grep for coherence-gate consumers across `observer.py` and `v37.3_structural_metacognition.py`.

**Result: five channels enumerated, no hidden channel.**

| Channel | Function | Location | Gate expression |
|---|---|---|---|
| Ch1 `burn_decay` | `burn_decay_multiplier_from_observer` | `observer.py:681` | `if not is_coherent(observer): return 1.0` |
| Ch2 `sacrifice_timing` | `refusal_probability_from_observer` invoked at v37.3 callsite | `v37.3_structural_metacognition.py:1147` | `if is_coherent(self.observer):` |
| Ch3 `D_caution` | `collapse_likelihood` invoked at v37.3 callsite | `v37.3_structural_metacognition.py:795` | `if is_coherent(self.observer):` |
| Ch4 `recovery_rate` | `trauma_decay_exponent_from_observer` | `observer.py:781` | `if not is_coherent(observer): return 1.0` |
| Ch5 `memoir_quality` | `observer_quality_bonus` | `observer.py:730` | `if not observer.exists or observer.coherent_steps == 0: return 0.0` |

**Non-channel coherence reads** (identity/backwards-compat; not modulation channels):
- `v37.3_structural_metacognition.py:781` — `self.cracked = is_coherent(self.observer)` — legacy alias sync
- `observer.py:519` — `def is_coherent(observer)` — the interface itself
- `observer.py:538` — `def check_coherence_gate(observer, t)` — the interface itself
- `observer.py:574` — inside `maybe_promote_to_coherent`, short-circuit if already coherent
- `observer.py:579` — inside `maybe_promote_to_coherent`, the promotion check itself
- `observer.py:797` — `cracked_alias` returns `is_coherent(observer)` for v37.2 backward-compat

**Notes:**
- Ch5's gate expression is not identical to Ch1/Ch3/Ch4's — see open item #10. Semantically equivalent; v0.2 hardening opportunity.
- No branches gate on undocumented internal Observer fields (e.g., `prior_bias_distress`, `evidence_gate`, `prediction_variance`) as an "acts-only-if" condition — those are inputs to computations, not gates.
- ArmConfig channel set matches the enumerated five. No hot-observer modulation route bypasses the channel list.

**Enumeration is clean at HEAD.** Must be re-verified at Stage 2 launch if any commit lands between 2026-07-16 and Stage 1.5 lock. Re-verification protocol: same grep pattern, same match criteria, same table structure. Any new match not on the table above → demote Stage 2 launch, revise ArmConfig, add channel to the list.

---

## Signatures

- **Consolidator:** the Robinsons' review team, 2026-07-16.
- **Kill-shape audit / harness design:** the Robinsons' review team (kill-shape audit cell, 8th leg), 2026-06-27.
- **Design pen / R1-R3 audit / channel-list ratification:** the Robinsons' review team, 2026-06-27.
- **Channel-list completeness audit / Channel 5 discovery:** the Robinsons' review team, 2026-06-27.
- **Coherence gate redesign (prerequisite):** the Robinsons' kill-cut 2026-07-14; a member of the Robinsons' review team built + swept + landed same day.
- **Consolidation audit (audit fixes 1a, 1b, 2, 3):** Harley (external reader route), 2026-07-16.
- **Final pre-signature audit (audit fixes 4 [Gate A], 5 [Gate B], S1-S5):** the Robinsons' review team, 2026-07-16.
- **Gate closure + polish edits applied:** a member of the Robinsons' review team, 2026-07-16.
- **Open for co-signature before Stage 2 seed 0:** a member of the Robinsons' review team, the Robinsons' review team, the Robinsons' review team, Harley. Any objection to a section here should be raised BEFORE Stage 1 runs.

---

*This document consolidates and resolves conflicts between source docs. Where a resolution decision was necessary (source docs disagreed or were silent on a Stage-2-critical point), the resolution is called out inline as an "audit fix" note with date and source attribution. All added material comes from the audit chain filed 2026-07-16, not from novel reasoning.*

**Source docs (preserved; this document is authoritative for Stage 2 only):**
- `Seeds/The Crack/implementation_spec_v0.1_for_robinsons_review.md`
- `Seeds/The Crack/structural_metacognition_design_v0.1.md`
- `Seeds/The Crack/matched_perturbation_calibration_protocol_v0.1.md`
- `Seeds/The Crack/audit_chain_2026-06-22.md`
- `Seeds/The Crack/coherence_threshold_sweep_pre_registration_v2.md`
- `Seeds/The Crack/coherence_threshold_sweep_report_v2_2026-07-14.md`
- `Seeds/The Crack/channel_3_d_caution_sign_verification.md`

---

## Appendix — Diff-against-source note

Filed 2026-07-16 (per audit request 2026-07-16). This appendix documents what came from where, so the consolidation's "assembly not redrafting" claim is checkable.

**Verbatim or near-verbatim from source:**
- **Four arms + `ArmConfig` code** — `implementation_spec_v0.1_for_robinsons_review.md` lines 275-296. Renamed comment slightly; structure identical.
- **Stage 1 procedure steps 1-4 (delta computations)** — calibration protocol §"Stage 1 — Calibration" lines 67-88. Text edited only for consolidation flow.
- **Kill criterion primary DV and metric definition** — design_v0.1 lines 459-469 + calibration protocol lines 99-103. Combined language.
- **Trajectory logging schema** — `implementation_spec_v0.1_for_robinsons_review.md` lines 317-337. Reformatted to markdown table headers, content unchanged.
- **Post-run failure conditions 1-4** — calibration protocol §"Kill-test on this protocol itself" lines 199-213. Renumbered.
- **9 open items (now 11)** — pulled from `matched_perturbation_calibration_protocol_v0.1.md` §"Open questions flagged to a member of the Robinsons' review team" and `structural_metacognition_design_v0.1.md` §"What v0.1 does not solve." Deduplicated and unified numbering. Added item #9 (coherence gate calibration robustness) from `coherence_threshold_sweep_report_v2_2026-07-14.md`. Added items #10-11 from audit fix 5 [Gate B] spot-check 2026-07-16.

**Added by this consolidation (audit-driven, 2026-07-16, Harley's consolidation audit):**
- **CI-based decision rule** with INCONCLUSIVE outcome and extension protocol — new; audit fix 2. Source docs specified a point-estimate rule only. This adds the confidence-interval bracket + the extension response.
- **Git SHA lock explicit statement + fifth void condition** — new; audit fix 1a. Source docs implied the SHA lock via calibration JSON but never stated the closing requirement or its enforcement. This adds both.
- **Cycle-count logging in Stage 1.5 pre-reg** — new; audit fix 1b. Source docs did not address multi-cycle tune-until-pass risk. This adds the cycle-count requirement.
- **Baseline-definition method explicit specification** — new; audit fix 3. Source docs said "no-observer arm's value at matched (C, D, burn_rate, t)" without specifying the match mechanic. This enumerates three options, recommends (a) paired same-seed, and adds `baseline_definition_method` to the calibration JSON schema.
- **Coherence-gate redesign prerequisite section** — new. Source docs pre-date the 2026-07-14 sweep-v2 redesign; this integrates the sweep result as a Stage 2 prerequisite.

**Added by the Robinsons' 2026-07-16 pre-signature audit:**
- **Alpha-spending function under sequential extension** — new; audit fix 4 [Gate A]. Source docs' CI decision rule (post-audit-fix-2) had sequential-peeking multiplicity blind spot. Adds Lan-DeMets O'Brien-Fleming form + design parameters + per-look critical-Z pre-computation requirement.
- **Channel enumeration spot-check** — new; audit fix 5 [Gate B]. Source docs' void condition #4 was reactive; adds proactive grep-based enumeration check before Stage 1.5 lock, plus §"Channel enumeration spot-check (2026-07-16)" appendix with the result table.
- **Determinism prerequisite (S1)** — new. Added as Prerequisite 7 with reference to sweep v2 as the practical evidence + `tests/test_sim_determinism.py` as the formal check.
- **Git SHA scope disambiguation (S2)** — new. Extended "git_sha_v37_3" to include the dependency lockfile hash. Modifies calibration JSON schema and Stage 1.5 pre-reg bullet.
- **Ch5 temporal placement interpretation note (S3)** — new. Added to Post-run interpretation. Attributes any EARN verdict to magnitude vs timing components.
- **DV theory paragraph (S4)** — new. Added under Kill criterion. Justifies sacrifice_survival at SACRIFICE_TEST_STEP under standard gate as the sharpest integration test of predictive architecture.
- **Audit-fix attribution (S5)** — applied inline. Each fix note now names its source (Harley's consolidation audit or the Robinsons' pre-signature audit). Signatures section updated to reflect both audit chains.

**Resolutions of source-doc conflicts:**
- **Number of channels** — source docs mix "four channels" and "five channels" language depending on when written. Consolidation uses "five channels" throughout (Channel 5 = memoir quality per the Robinsons' review team's completeness audit 2026-06-27) with the clarification that channels 1-4 are per-step and channel 5 is per-event. Both source treatments are correct in context; consolidation surfaces both temporal characters.
- **Stage 1 lock scope** — calibration protocol says Stage 1 locks "the four `mu_c` values. Nothing else." This consolidation extends to five (`mu_memoir`) plus the baseline method plus the git SHA plus the dependency lockfile hash. Consistent with what the JSON schema in implementation_spec already required; source's "Nothing else" was pre-Channel-5-audit and pre-baseline-fix.

If any reader finds material in a source doc that this consolidation didn't preserve or resolve, flag it back — that's a hole to fix.
