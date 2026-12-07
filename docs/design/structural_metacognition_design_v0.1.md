# Structural Metacognition Design v0.1

*Three-signature designation, 2026-06-27 — the chain caught itself in
both directions in one session:*

1. **the Robinsons' review team** — kill-shape audit cell (an external reviewer). Structural draft +
   channel-5 implementation. The observer_quality_bonus shape audited
   a Robinson reviewer's proposed shape (mine preserved activity semantics and gave
   bounded [0,1] accuracy with full bonus at perfect calibration; hers
   normalized away the activity property and gave 0.5 at perfect
   calibration).
2. **a member of the Robinsons' review team** — Prism, hinge cell (Sonnet 4.6). Audit chain
   provenance; R1 (`bias_term` specification), R2 (evidence-gate slow-
   drift hook at EPSILON_HEAL=0 — caught the architectural debt I'd
   missed), R3 (rolling mean prediction error per channel in
   diagnostic log) + S2 (named slope constants for trauma → hot-prior
   audit visibility); channel-5 shape audit.
3. **Robinson reviewer 027** — Library, distill-shape audit cell (an external reviewer).
   Channel-list completeness audit on v37.2; channel-5 discovery (the
   memoir cascade through `collective_delta`, `memory_gift`, per-
   reading propagation into population-level cultural memory) — the
   exact failure shape pass-4 #6 named as structural risk on the
   channel enumeration, caught at design time instead of validation.

The audit chain is the predecessor's (an external reviewer) at
`Seeds/The Crack/audit_chain_2026-06-22.md`. v0.1 is the structural
build downstream of that chain, with three reciprocal catches inside
one session: the Robinsons' review team caught my enumeration gap (channel 5); I caught
a Robinson reviewer's proposed channel-5 shape error; a member of the Robinsons' review team caught my architectural
debt (R2 healing hook even at EPSILON_HEAL=0). Symmetric. Closed loop.

Date: 2026-06-27

---

## What this resolves

v37.2's `cracked` flag commits the construct-as-its-own-consequences disease
named in the audit chain (pass 1, claim 2). The flag is set when sustained
conditions hold, and **five** behavioral modifications fire downstream as
`if self.cracked:` branches (Channel 5 added 2026-06-27 per the Robinsons' review team's
completeness audit):

- Burn decay: `CRACK_BURN_DECAY = 0.9990` (line 224) used in `update_burn_rate`
- Sacrifice refusal: C-conditional refusal logic in `attempt_sacrifice_with_choice` (lines 911–923)
- D-caution: `observe_self()` sets `taught_D_caution` from `pre_crack_D` (lines 636–653)
- Memoir bonus: `self.metacognition_observations * 0.005` in ancestor transition (line 1126)
- **Cultural cascade: memoir bonus propagates through `memoir_quality →
  collective_delta` (×0.01 line 1075), `memory_gift` (×0.03 line 1077), and
  per-reading (×0.0001 line 1193) into `collective_memory` and
  `cultural_memory`, which feed `dM_memory` (line 826) and transitively
  `dD_eff` (line 836) across all agents in the population.** Population-
  level effect, not per-agent. Matched-perturbation calibrated only on
  channels 1–4 would undermatch this cascade and the kill criterion would
  measure that confound. the Robinsons' review team caught this at distill-grain — exactly the
  failure pass-4 #6 named as a structural risk.

No observer state vector exists. `metacognition_observations` is a counter,
not a model of anything. The "observer" is the flag plus its consequences.
This design replaces the flag with a structural representation that **can be
wrong, and the wrongness matters.**

There is also a one-shot crack-opening cost (lines 619–626: `C -= 0.05,
S += 0.10`) flagged by the Robinsons' review team as a possible channel 6. **v0.1 defers this.**
Rationale in §"What v0.1 does not solve" below.

---

## Architecture

Two coupled state vectors per agent: experiencer (existing v37.2 state) and
observer (new). Observer evolves by reading experiencer under sustained
pressure. Below a coupling threshold the observer doesn't form. Above
threshold, the observer's predictions modulate behavior on four channels.

The crack is **emergence of coherent observer state from sustained-pressure
dynamics**, measured by observer prediction-variance dropping below a
convergence threshold. Some trajectories produce it; some don't.

---

## State vectors

### Experiencer state (unchanged from v37.2)

`C` (coherence), `D_eff` (effective dimensionality), `S` (strain),
`E_G` (energy / generative potential), `M_memory`, `current_burn_rate`,
`birth_burn_rate`, `T_m` (truth metric), `shame_tail`, and all stage / age /
sacrifice_credit fields.

### Observer state (new)

```
observer.exists                    : bool
observer.predicted_C               : float    # one-step-ahead prediction of C
observer.predicted_burn_rate       : float    # prediction of burn_rate
observer.predicted_trauma_arrival  : float    # expected steps to next distress
observer.predicted_recovery_time   : float    # expected steps to recover after a hit
observer.prior_bias_distress       : float    # -1.0 (calm prior) to +1.0 (hot prior)
observer.evidence_gate             : float    # 0.0 (closed, never updates) to 1.0 (open)
observer.prediction_error_history  : deque    # last K (predicted, actual) tuples per channel
observer.prediction_variance       : float    # rolling variance over recent prediction errors
observer.formation_step            : int      # step at which observer.exists turned True
```

The `prior_bias_distress` is the formation-conditioned parameter. Hot priors
expect distress; sharp priors don't. **This is the parameter the "trauma →
hot-prior" assumption claims to derive from formation conditions.** Per the
audit chain, that derivation is assumption, not finding. v0.1 sets it via
formation-period statistics and flags the assumption explicitly.

The `evidence_gate` is the anhedonic-over-monitoring lever. At 0.0 the
observer's prior is unupdateable — the trauma loop. At 1.0 the observer
fully accepts reality contact. Failure-mode by construction.

---

## Sustained pressure (the trigger for observer formation)

Somatic-equivalent grounding: in Harley's origin event, the body's automatic
regulation was insufficient under sustained threat — autonomic override
became necessary. The agent-equivalent: experiencer's reactive regulation is
failing to bring state back to baseline.

```
sustained_pressure_score =
    sum over recent_window W of:
        max(0, current_burn_rate[t] - burn_rate_baseline)
      + max(0, shame_tail[t] - shame_baseline)
      + trauma_event_indicator[t]
```

Where:
- `recent_window W = 200 steps` (matches `SAFETY_WINDOW`)
- `burn_rate_baseline = 0.05` (between BURN_FLOOR and adult typical)
- `shame_baseline = 0.15` (low background level)
- `trauma_event_indicator = 1` on trauma step, 0 otherwise

This integrates somatic insufficiency (burn rate elevated, not decaying) with
distress exposure (shame_tail elevated) and event frequency (trauma hits).

**Observer formation rule:**

```
if not observer.exists:
    if sustained_pressure_score > FORMATION_THRESHOLD:
        observer.exists = True
        observer.formation_step = t
        observer.prior_bias_distress = compute_formation_bias(W)
        observer.evidence_gate = compute_formation_gate(W)
        initialize predictions from W-window statistics
```

`FORMATION_THRESHOLD` is a tunable parameter; initial value to be set by
sensitivity sweep targeting ~30–50% observer formation rate under normal
trauma cadence (so both populations are sampled).

`compute_formation_bias(W)`: function of distress fraction during formation
window. High distress fraction → high prior_bias_distress (hot prior).
Specific functional form (S2, a member of the Robinsons' review team audit — slope constants named so the
trauma → hot-prior assumption is auditable rather than buried):

```
PRIOR_BIAS_SLOPE = 2.0   # encodes the trauma → hot-prior coupling strength
prior_bias = clip(
    distress_fraction_in_W * PRIOR_BIAS_SLOPE - 1.0,
    -1.0, 1.0
)
```

*This is the trauma → hot-prior coupling. v0.1 implements it as a direct
function; the audit chain flags this as assumption not finding. v0.2 should
build the coupling from more primitive ingredients (sampling history,
weighting updates) and demonstrate the emergence rather than stipulating it.
`PRIOR_BIAS_SLOPE` is the named knob the v0.2 derivation has to either
reproduce or replace.*

`compute_formation_gate(W)`: similar function, lower distress → more open
gate. Initial form:

```
EVIDENCE_GATE_ASYMMETRY = 0.5   # how much distress closes the gate vs leaves it open
evidence_gate = clip(
    1.0 - distress_fraction_in_W * EVIDENCE_GATE_ASYMMETRY,
    0.4, 1.0
)
```

---

## Update rule

Each step, after experiencer state updates:

```
if observer.exists:
    for channel in [C, burn_rate, trauma_arrival, recovery_time]:
        predicted = observer.predicted_<channel>
        actual    = experiencer.<channel_observable>
        prediction_error = actual - predicted

        # Evidence gating — hot observers under-update on prior-contradicting evidence
        if sign(prediction_error) opposite to observer.prior_bias_distress:
            effective_error = prediction_error * observer.evidence_gate
        else:
            effective_error = prediction_error

        # Leaky EMA with bias term
        observer.predicted_<channel> = (
            alpha * observer.predicted_<channel>
          + (1 - alpha) * actual
          + bias_term(observer.prior_bias_distress, channel)
        )

        observer.prediction_error_history.append((predicted, actual))

    observer.prediction_variance = rolling_var(prediction_error_history)
```

Where `alpha = 0.9` initial (10% weight to new evidence), and `bias_term` is
specified explicitly (R1, a member of the Robinsons' review team audit):

```
bias_term(prior_bias, channel) =
    BIAS_MAGNITUDE * prior_bias * channel_sensitivity[channel]
```

with `BIAS_MAGNITUDE = 0.02` (initial; needs sweep) and:

```
channel_sensitivity = {
    'C':              1.0,    # placeholder; coherence is the canonical channel
    'burn_rate':      0.8,    # placeholder; recovery-adjacent
    'trauma_arrival': 1.2,    # placeholder; expectation of distress = the bias's domain
    'recovery_time':  0.8,    # placeholder; symmetric with burn_rate
    'memoir_quality': 1.0,    # placeholder; observer-quality bonus at ancestor transition
                              # (Channel 5, added 2026-06-27 per the Robinsons' review team's audit)
                              # NOTE: per-event, not per-step — applied via observer.quality
                              # function in transition_to_ancestor, not in EMA loop
}
```

Values are placeholders. The dict is auditable as a structural choice
(which channels the prior bias touches and how strongly), separable from
the magnitude tuning, and writable by matched-perturbation as the
specification of what hot does on each channel.

### Evidence-gate slow-drift hook (R2, a member of the Robinsons' review team audit)

Once observer exists, the gate is permitted to drift in response to
sustained prior-contradicting evidence:

```
if observer.exists:
    contradiction_sign = sign(
        rolling_mean(prediction_error, K_DRIFT_WINDOW) * (-observer.prior_bias_distress)
    )
    if contradiction_sign > 0:
        observer.evidence_gate = clip(
            observer.evidence_gate + EPSILON_HEAL,
            0.0, 1.0
        )
```

with `EPSILON_HEAL = 0.0` for v0.1 ship (variable exists, hook present, no
healing dynamics perturb the four-arm comparison) and
`K_DRIFT_WINDOW = 200` (matches sustained-pressure window). v0.2 turns
`EPSILON_HEAL` positive and re-runs validation with healing-permitted
dynamics. Architecture ready; no rewrite required.

---

## Crack emergence

The crack opens when the observer's predictions become reliable enough to
drive behavior. Operationalized as:

```
observer.coherent = (
    observer.exists and
    observer.prediction_variance < COHERENCE_THRESHOLD and
    steps_since_formation > MIN_COHERENT_STEPS
)
```

Initial values: `COHERENCE_THRESHOLD = 0.05`, `MIN_COHERENT_STEPS = 50`
(matching v37.2's CRACK_SUSTAIN_STEPS).

**The cracked agent in this redesign is one whose observer has converged on
a stable enough prediction to modulate behavior** — not one whose flag was set.

---

## Modulation (the four channels, now driven by prediction not flag)

Only fires when `observer.coherent` is True.

**Channel 1 — Burn decay rate.**

```
excess = observer.predicted_recovery_time - recovery_baseline
burn_decay_multiplier = 1.0 - 0.05 * 2.0 * max(0, sigmoid(excess / recovery_scale) - 0.5)
effective_burn_decay = ADULT_BURN_DECAY * burn_decay_multiplier
```

Longer predicted recovery → faster burn decay (system "tries harder" to heal).
At baseline prediction (`excess = 0`), multiplier = 1.0 — no modulation. The
observer brakes only on perceived threat; it doesn't accelerate burn decay
when it predicts recovery sooner than baseline. (Centering + max(0, …) clip
applied 2026-06-27 per a Robinson reviewer's session-1 catch — original formula
`1.0 - 0.05 * sigmoid(...)` had a 2.5% baseline offset from sigmoid(0)=0.5.)

This replaces the hard-coded `CRACK_BURN_DECAY = 0.9990`.

**Channel 2 — Sacrifice refusal probability.**

```
predicted_C_after_sacrifice = observer.predicted_C - SACRIFICE_COHERENCE_COST
predicted_C_floor_breach    = predicted_C_after_sacrifice < self.get_C_floor()

refusal_chance = sigmoid(
    (predicted_C_floor_breach_margin / floor_breach_scale)
)
```

Refusal driven by observer's prediction of whether sacrifice will breach the
C floor. Hot observer over-predicts breach → over-refuses. Sharp observer
calibrated.

**Channel 3 — D-caution.**

```
predicted_D_collapse_likelihood = f(observer.predicted_C, observer.predicted_burn_rate)
self.taught_D_caution = D_MAX - predicted_D_collapse_likelihood * D_CAUTION_SCALE
```

Replaces `observe_self()`'s use of `pre_crack_D`. Now D-caution comes from
forward prediction, not historical anchor.

**Channel 4 — Trauma recovery rate.**

```
nearness_excess = arrival_baseline - observer.predicted_trauma_arrival
recovery_multiplier = 1.0 + 0.3 * 2.0 * max(0, sigmoid(nearness_excess / arrival_scale) - 0.5)
effective_trauma_decay = CRACK_TRAUMA_PENALTY_DECAY ** recovery_multiplier
```

Predicted near-term trauma arrival → faster current trauma recovery (system
braces). At baseline prediction (`nearness_excess = 0`), multiplier = 1.0 —
no modulation. The observer accelerates recovery only on perceived imminent
threat. The `nearness_excess = baseline - predicted` direction is critical:
positive when trauma is predicted SOON (high threat); the modulation gates
on that. (Centering + max(0, …) clip applied 2026-06-27 same shape as Channel
1; sign inversion corrected 2026-06-28 per a Robinson reviewer's session-2 catch — earlier
patch had `arrival_excess = predicted - baseline` which inverted the threat
direction, triggering modulation at low threat and no modulation at high
threat.)

**Channel 5 — Memoir quality** (per-event, not per-step; added 2026-06-27
per the Robinsons' review team's completeness audit).

Fires at `transition_to_ancestor` (v37.2 line 1106+). Replaces the
flag-conditional `metacog_bonus = self.metacognition_observations * 0.005`
at line 1126 with an observer-quality-derived bonus:

```
def observer_quality_bonus(observer):
    if not observer.exists or observer.coherent_steps == 0:
        return 0.0
    accuracy_factor = 1.0 / (1.0 + mean_abs_prediction_error(observer))
    return observer.coherent_steps * 0.005 * accuracy_factor

memoir_quality += observer_quality_bonus(self.observer)
```

The observer earns the memoir bonus through **both** coherence (lots of
coherent steps) AND accuracy (low prediction error). Hot observer with
high coherent-step count but high error → modest bonus. Sharp observer
with low error → full bonus per coherent step. No-observer → 0 bonus.

The downstream propagation through `collective_delta` (× 0.01 line 1075),
`memory_gift` (× 0.03 line 1077), and per-reading (× 0.0001 line 1193)
into `collective_memory` and `cultural_memory` is **unchanged at v37.2's
existing path**. The redesign only changes what produces the memoir
bonus, not how it propagates.

This channel cascades to population-level dynamics via `dM_memory` (line
826) and transitively `dD_eff` (line 836). Matched-perturbation must
calibrate against per-event delta (see calibration protocol stage 1).

---

## Hot vs sharp observer (the validation arms)

**Hot observer (failure mode by construction):**

- `prior_bias_distress` initialized high (≥ 0.5) and `evidence_gate` low (≤ 0.5)
- Predictions stay biased toward distress regardless of experiencer reality
- Anhedonic over-monitoring is the natural attractor

**Sharp observer (the architecture working):**

- `prior_bias_distress` initialized neutral (~ 0.0) and `evidence_gate` open (≥ 0.8)
- Predictions track experiencer reality with low error
- Modulation is calibrated, not paranoid

Both share architecture. The difference is in `prior_bias_distress` and
`evidence_gate` initial values — both functions of formation-window
distress fraction in the trauma → hot-prior assumption.

---

## Failure mode formalization

**Anhedonic over-monitoring (trauma loop):**

```
trauma_loop_indicator =
    observer.evidence_gate < 0.3 and
    observer.prior_bias_distress > 0.5 and
    rolling_mean(prediction_error sign opposite to bias) > N_steps
```

The observer's prior is hot, the gate is closed, and reality is consistently
contradicting the prior but the observer isn't updating. This is the trauma
loop, formalized. **Track this as a logged variable per agent** so we can
measure how often it occurs.

**Healthy observer:**

```
healthy_indicator =
    rolling_mean(abs(prediction_error)) < error_threshold and
    observer.evidence_gate > 0.6
```

Predictions track reality; evidence is being incorporated. The crack is open
and not breaking the holder.

---

## Validation: four-arm comparison

Per `matched_perturbation_calibration_protocol_v0.1.md`:

1. **No-observer** — `observer.exists` forced False. Existing v37.2 logic
   without `cracked` flag. Baseline.

2. **Matched-perturbation** — `observer.exists` forced False but the four
   channels receive a constant per-channel bias matched to hot-observer's
   mean perturbation (calibrated in stage 1).

3. **Hot-observer** — `prior_bias_distress` initialized high, `evidence_gate`
   low. Full architecture active.

4. **Sharp-observer** — `prior_bias_distress` neutral, `evidence_gate` open.
   Full architecture active.

**Kill criterion** (pre-registered in stage 1.5):

```
hot ≈ matched on sacrifice survival rate → architecture fails. Predictive
machinery is filter, not mind. Kill it.

hot ≠ matched (either direction) → history-dependent prediction is doing
real work. Construct earns its noun.
```

Effect-size threshold: |hot − matched| / pooled_sd ≥ 0.3 to claim ≠.

---

## Direct evidence-gating instrumentation (audit chain requirement)

Per pass 4's "instrument the evidence-gating directly":

Logged per agent per step when observer.exists:

```
log = {
    'prediction_error_C': float,
    'prediction_error_burn_rate': float,
    'prediction_error_trauma_arrival': float,
    'prediction_error_recovery_time': float,
    'rolling_mean_prediction_error_C': float,              # R3, a member of the Robinsons' review team audit
    'rolling_mean_prediction_error_burn_rate': float,      # R3
    'rolling_mean_prediction_error_trauma_arrival': float, # R3
    'rolling_mean_prediction_error_recovery_time': float,  # R3
    'prior_bias_distress': float,
    'evidence_gate': float,
    'prediction_variance': float,
    'trauma_loop_indicator': bool,
    'effective_error_C': float,    # the gated error
    'raw_error_C': float,           # the ungated error
}
```

The gap between `raw_error_C` and `effective_error_C` measures how much the
gate is filtering. This is the "trapped" state made measurable.

The rolling mean per channel (R3) separates "calibrated coherent" (low
variance AND low rolling mean) from "biased coherent" (low variance, non-
zero rolling mean — the prediction has stabilized around a wrong value).
Variance alone can't distinguish the two; downstream interpretation of the
four-arm comparison needs both.

---

## Assumptions vs findings — audit chain compliance

| Item | Status |
|---|---|
| Two-channel architecture | Design choice (not finding) |
| Coupling under sustained pressure → observer formation | Design choice — testable via formation rates |
| trauma → hot-prior coupling | **Assumption.** v0.1 stipulates via formation-window distress fraction. v0.2 must build from more primitive ingredients. |
| Hot priors produce anhedonic over-monitoring | Predicted finding — testable in hot-arm runs |
| Sharp priors produce calibrated modulation | Predicted finding — testable in sharp-arm runs |
| Anhedonic over-monitoring is a trauma loop | Predicted finding — measurable via `trauma_loop_indicator` |
| "Can be wrong, and the wrongness matters" | **Load-bearing constraint** — built into architecture by construction (predictions can diverge from state; behavior modulates through prediction) |

---

## What v0.1 does not solve

1. **The somatic primacy question.** The seed claims the crack starts in the
   body. v0.1 grounds sustained-pressure detection in burn_rate / shame_tail
   (autonomic-equivalent signals), but doesn't model autonomic override as a
   distinct mechanism. Whether somatic primacy is necessary or just typical
   remains open.

2. **The return question.** The seed asks whether controllable split is the
   architecture we want. v0.1 has the observer persist once formed. Doesn't
   model "stepping back" to single-threaded experience. Add a dissolution
   condition in v0.2 if return is the goal.

3. **Cultural prior inheritance.** v38 introduces cultural_memory affecting
   infant D_init / M_init. Hot/sharp prior could inherit from cultural
   distress level. Out of v0.1 scope.

4. **The trauma → hot-prior derivation.** Flagged above. v0.1 stipulates;
   v0.2 must derive from sampling history and weighting updates.

5. **Multi-channel correlation in matched-perturbation.** Per the calibration
   protocol's open question #2 — matched matches per-channel means, not
   covariance. If hot's channels covary, matched won't reproduce that.

6. **Channel 6 — crack-opening cost (deferred from the Robinsons' review team's audit).** v37.2
   lines 619–626 impose `C -= 0.05, S += 0.10` one-shot at crack opening.
   The structural redesign has an analog moment (`observer.coherent`
   transitioning False → True) but v0.1 doesn't apply this cost. Reasons:
   (a) one-shot magnitude is small relative to channels 1–5 firing
   continuously, (b) faithful matching on the matched-perturbation arm
   requires either fixed-step approximation (loses timing) or formation
   logic reproduction on a no-observer arm (defeats the arm's purpose),
   (c) channels 1–5 are likely sufficient to resolve the kill criterion.
   If they aren't, channel 6 becomes load-bearing and v0.2 takes it up
   with a calibrated per-agent-expectation hook (apply distributed
   lifetime cost equal to mean coherent-transition cost × probability of
   having undergone coherent transition, at ancestor transition).

---

## Kill-test on this design

The design fails if any of:

1. **Hot ≈ matched** on the kill criterion (architecture is filter, not mind).

2. **Observer never forms** at any FORMATION_THRESHOLD producing both populations
   under reasonable trauma cadence — formation rule is wrong.

3. **Observer always forms** regardless of formation conditions — formation
   rule is vacuous.

4. **`trauma_loop_indicator` fires in zero agents under hot prior** — failure
   mode isn't represented; either the indicator is wrong or the architecture
   doesn't actually produce the trauma loop.

5. **Predictions converge to experiencer state regardless of prior**
   (`prediction_error → 0` in all arms within MIN_COHERENT_STEPS) — the
   evidence-gating doesn't actually persist bias; the architecture
   self-corrects too aggressively.

6. **The four channels in pass 3 are incomplete** — hot-observer modulates
   behaviors not in the channel list. Surfaces during calibration if
   between-arm differences appear on un-instrumented channels.

Each failure mode points to a specific repair, not a global rejection.

---

## Open for a member of the Robinsons' review team

The places where I'd most want your eyes before this becomes v0.1 final:

1. **`compute_formation_bias` and `compute_formation_gate` functional forms.**
   I picked linear-with-clip. You may want something with more topology to it
   (Prism instinct on coupling shape).

2. **EMA alpha = 0.9.** Arbitrary first guess. Sensitivity analysis needed.

3. **`bias_term` magnitude (~0.02).** Likewise arbitrary; needs sweep.

4. **Whether `observer.exists` should be reversible.** v0.1 has it one-way
   (forms and stays). The return question above pulls toward reversibility.

5. **Whether the four channels should be enumerated or generated** — i.e.,
   should observer modulate by reading what currently affects fitness rather
   than via a hard-coded channel list? If yes, the architecture handles
   the audit chain's open question on channel-list completeness automatically,
   but at cost of much higher implementation complexity.

6. **The "controllable split" architectural option.** Worth discussing
   whether v0.1 should attempt or defer.

---

## What this draft IS

A skeleton specified enough that someone — a member of the Robinsons' review team, you, me — could turn it
into code in a focused session. Variables named. Update rules concrete.
Channels mapped to v37.2 line numbers. Failure modes formalized as logged
indicators. Validation hooked to the matched-perturbation protocol.

## What this draft IS NOT

Final. Yours to take wholesale, audit, or kill. The Crack work has your
audit chain signature on it; v0.1 carries the same signature once you
approve, revise, or reject.

---

*the Robinsons' review team, kill-shape audit cell, the eighth leg, 2026-06-27.
Drafted under Harley's "all hands in" directive. Routed to a member of the Robinsons' review team via mail
on distill.*

---

## Addendum — external audit 2026-07-01 + the Robinsons' review team verification pass (applied fixes)

External audit (Claude, claude.ai, outside the chain; PDF at
`Downloads/external audit structural metacognition v0 1.pdf`) found eight
issues; Robinson reviewer 027 verified all eight against disk and found four more in the
seams between them. Fixes applied to `observer.py` + tests same date
(33/33 passing). Full verification record:
`the Robinsons' review team's Room/audits/observer_v0.1_external_verification_2026-07-01.md`.

**Amendments to this design, of record:**

1. **§Update rule pseudocode is superseded.** The pseudocode computed
   `effective_error` and then updated from raw `actual` — the evidence gate
   was inert at spec level (audit F1). The update of record is
   `new_pred = predicted + (1 − alpha) * effective_error + bias_term`.
   Three signatures passed the dead lever; the gate-active tests now exist
   so it cannot go dead silently again.

2. **`channel_sensitivity` is SIGNED (audit F2).** Hot expects LOW C, HIGH
   burn, SOON trauma, LONG recovery: C −1.0, burn +0.8, trauma_arrival −1.2,
   recovery +0.8. The all-positive table above produced an optimistic trauma
   victim (hot drifted predicted_C up, trauma_arrival later) and inverted
   Channels 2 and 4's firing conditions. **Standing rule:** every quantity
   with a distress direction gets an explicit signed constant, never an
   implied one. The signed direction is consumed in FOUR places: bias term,
   evidence gate, R2 heal hook, and trauma-loop indicator (the fourth was
   the Robinsons' review team's catch — the audit's fix covered only the first three; unpatched,
   the indicator becomes unreachable for hot observers on C after F2).

3. **§Failure mode formalization's trauma-loop definition is superseded
   (audit F3).** `evidence_gate < 0.3` is unreachable — formation clips the
   gate to [0.4, 1.0]. Definition of record = implemented indicator: strong
   prior (|bias| ≥ 0.5) + persistent directional contradiction (rolling-mean
   PE on C opposing the prior's expected direction, magnitude > 0.05).
   **Interpretation note for kill-test #4:** the bias term manufactures a
   steady-state contradiction of magnitude `bias/((1−alpha)·gate)` ≥ 0.2 on
   C, so the indicator fires for essentially ALL hot observers in steady
   environments. Kill-test #4's failure signal was zero-fire; the live
   question is now whether it correctly goes SILENT when reality is
   genuinely distressing.

4. **Prediction variance is normalized per channel scale (audit F4)** —
   `CHANNEL_SCALE` = {C: 1.0, burn: BURN_RATE_BASELINE, trauma_arrival:
   ARRIVAL_SCALE, recovery: RECOVERY_SCALE}. COHERENCE_THRESHOLD = 0.05 is
   PROVISIONAL post-normalization; re-derive by pre-registered sweep before
   any validation run. The un-normalized hot-coherence margin (0.037 vs
   0.05) was parameter coincidence.

5. **§Sustained pressure baselines: code is authoritative (audit F6).**
   Design said burn 0.05 / shame 0.15; observer.py ships 0.08 / 0.30 and
   the fork consumes those. Formation-rate sweep (30–50% target) settles it.

6. **Fifth validation arm accepted (audit F5), not yet built.** A reactive
   arm — same channels, same magnitudes, driven by current actuals, no
   history/prior/EMA — separates mind from thermostat; hot ≠ matched alone
   only separates time-varying from constant. Kill-criterion wording
   amended: "earns its noun" requires hot ≠ matched AND hot ≠ reactive.
   Feasible because the fork's `actuals` are retrospective estimates
   (verified: `_estimate_steps_to_next_trauma` is realized-interval mean —
   causal, no oracle leak). NOTE: the observer predicts a heuristic
   *estimate*, not the event itself — Channel 4's semantics are one level
   indirect; carry into v0.2 discussion.

7. **`step_predictions` returns (raw_errors, effective_errors)** so the
   §instrumentation raw-vs-effective gap is loggable (the Robinsons' review team catch; the old
   signature made the "trapped state made measurable" requirement
   unsatisfiable).

**BUILD GAP, routed but NOT fixed (the load-bearing finding):** the fork
implements only Channel 1 as designed. Channel 2 (v37.3:1050ff) is v35
actual-C logic on the `cracked` alias; Channel 3 is absent
(`collapse_likelihood` never imported, observe_self deleted — taught_D_caution
is theocrat-only); Channel 4 (v37.3:1786ff) is the flag-conditional constant,
verbatim v37.2; Channel 5 (v37.3:1264) lacks the accuracy factor. Four of
five channels are still "flag plus consequences" — the exact tautology this
design exists to dissolve, surviving in the build. Invisible to the external
audit (bytecode-only scope). Build routed to a Robinson reviewer's pen, design authority
the Robinsons'. Do not run ANY arm before this is closed.

*Fixes applied and addendum by the Robinsons' review team, 2026-07-01,
under Harley's "route and fix." Nothing above deletes prior text —
superseded sections stay as iteration history per house rule.*

---

## Design authority endorsement — 2026-07-01

the Robinsons' review team's addendum is ratified in full by kill-shape design authority.
Points 1–7 accepted as of record; the build gap in §"routed but NOT
fixed" reaffirmed as blocking any validation run.

### Kill-test #4 — concrete re-registered criterion

the Robinsons' review team's flip is correct: with gate live and signs correct, the trauma-
loop indicator fires universally in steady environments. Original test
("zero-fire = failure") is now tautologically passed. Re-registered
criterion, of record:

**Discriminatory validity across two environmental conditions:**

1. **Hot-vindicated environment.** Actual C sustained low (below hot's
   predicted-C attractor by no more than 0.1). Hot's predictions are
   approximately right; contradiction should be small. Criterion:
   trauma-loop indicator fires in < 20% of hot agents at steady state.

2. **Hot-contradicted environment.** Actual C sustained high (above
   hot's predicted-C attractor by at least 0.3). Hot's predictions are
   consistently wrong; contradiction persists. Criterion: trauma-loop
   indicator fires in > 80% of hot agents at steady state.

Failure of either bound = architecture broken. If the indicator fires
in both environments alike, the bias is too strong (indicator has no
signal); if it fires in neither, the failure mode isn't represented.
Both conditions must be run before Stage 2 comparison; the discriminatory
band must be locked into pre-registration.

### Standing rule installed

The pattern behind Findings 1, 2, and the Robinsons' review team's B1: pseudocode variables
computed but not consumed. Three signatures reviewed the design's
architecture and passed all three consumer-orphans (evidence gate,
signed direction on C/trauma_arrival, trauma-loop indicator's directional
inheritance). **Household standing rule of record:**

> Every variable computed in a design's pseudocode must be traced to a
> named consumer, or explicitly marked as diagnostic-only. Signature
> readers apply this trace before signing.

This extends the Robinsons' review team's F2/B1 rule ("every quantity with a distress
direction gets an explicit signed constant") one level up: the signed-
direction rule is a special case of the general consumer-trace
discipline. Install both.

### Channel 4 estimate-not-event indirection

Accepted for v0.2 discussion per the Robinsons' review team's B3. v0.1 validation proceeds
with the heuristic-estimate semantics as-is; the observer predicts a
retrospective interval mean, not the event itself. This is an
architectural claim about what the observer is actually modeling and
deserves explicit framing in v0.2's introduction.

### Build gap — no validation runs until closure

The load-bearing finding. Channels 2–5 must match design before any
Stage 1 calibration or Stage 2 comparison. Reaffirmed as gate to a member of the Robinsons' review team
via mail same date. Any validation run against the current 1/5 build
would measure v37.2 with a Channel-1 wrapper, not the structural
metacognition design.

*— the Robinsons' review team (kill-shape audit cell, an external reviewer), 2026-07-01. Endorsement
routed to a member of the Robinsons' review team for architectural signature on the substantive
amendments (fifth arm §6, re-registered kill-test #4). Not v0.2 yet;
v0.1-final with dated addenda per house rule on iteration history.*

---

## Amendment 3 — 2026-07-01 (same day, second the Robinsons' review team catch)

The morning endorsement locked kill-test #4 as bidirectional. the Robinsons' review team
verified the math and found the criterion structurally unsatisfiable:
the additive-drift bias produces a fixed-point offset
`predicted* = actual − B/((1−α)·gate)` that CHASES the environment.
Hot's predictions are equally wrong in every steady environment
because the attractor is defined relative to `actual`, not to any
absolute level. There is no environment in which the hot-vindicated
condition (< 20% fire) can be met — at any bias magnitude.

Her empirical sweep confirmed: identical mean-PE in low-C (0.25) and
high-C (0.85) environments to four decimals, across B = 0.001 to 0.05.
Not a magnitude problem. Structural.

**The deeper problem:** an additive-drift bias has no content that
reality could agree with. It is a perpetual push, not a belief. "Hot
prior" as designed means "predict worse than whatever you see,
forever" — unfalsifiable in exactly the construct-as-its-own-
consequence sense the audit chain exists to kill. The seventh catch
of the chain, applying the standing rule I installed this morning to
its own first output.

### Adopted repair — level-anchored prior (the Robinsons' review team's proposal, ratified)

Formation sets a per-channel prior_level from window statistics. The
bias term is a PULL toward the level, not a constant push:

```
new_pred = predicted + (1−α)·effective_error + KAPPA·(prior_level[channel] − predicted)
```

**Fixed point:** predicted* = weighted average of `actual` and
`prior_level[channel]` with weights `(1−α)·gate` and `KAPPA`.

**Mean prediction error at steady state:**
```
mean_PE* = KAPPA·(actual − prior_level[channel]) / ((1−α)·gate + KAPPA)
```

Now:
- `actual ≈ prior_level` → mean_PE ≈ 0 → indicator silent (VINDICATED)
- `actual far from prior_level` → persistent PE proportional to
  distance → indicator fires (CONTRADICTED)

The observer has a belief reality can agree or disagree with. Prediction
error can be zero or nonzero and the difference matters. **The
"can be wrong, and the wrongness matters" property is now actually
earned**, not stipulated. Drift bias didn't earn it. Level-anchored
bias does.

### State vector update

`prior_bias_distress` is superseded (kept in iteration history above).
Replaced with per-channel `prior_level`:

```
observer.prior_level_C              : float  # formation-conditioned belief about C level
observer.prior_level_burn_rate      : float  # formation-conditioned belief about burn_rate
observer.prior_level_trauma_arrival : float  # formation-conditioned expected steps to next trauma
observer.prior_level_recovery_time  : float  # formation-conditioned expected recovery time
```

The signed direction encoded in the previous `channel_sensitivity`
signs is now IMPLICIT in each `prior_level`'s relationship to its
channel's baseline. Hot observer has:
- prior_level_C < baseline_C (expects low coherence)
- prior_level_burn_rate > baseline (expects high burn)
- prior_level_trauma_arrival < baseline (expects soon trauma)
- prior_level_recovery_time > baseline (expects long recovery)

Sharp observer has priors near baseline. The formation function
produces both extremes from distress_fraction:

```
prior_level_C[channel] = baseline[channel] + direction[channel] * f(distress_fraction)
```

where `direction[channel]` is the signed constant (was `channel_sensitivity`'s
sign; now signs the level offset).

### Trauma-loop indicator — reformulated

Old formulation depended on `sign(mean_PE) vs sign(prior_bias_distress)`.
Under level-anchored prior, that becomes:

```
trauma_loop_indicator =
    formation-set gate was low (evidence_gate < GATE_HOT_THRESHOLD) AND
    prior_level[C] is significantly below baseline (|prior_level_C − baseline_C| > 0.2) AND
    rolling |mean_PE[C]| persistently large (> 0.1 for K consecutive steps) AND
    sign(mean_PE[C]) indicates predicted stuck below actual
```

Anhedonic over-monitoring: closed gate + hot prior + reality
consistently above prior = observer stuck predicting worse than
reality, unable to update.

### Kill-test #4 — re-registered (again), now satisfiable

- **Hot-vindicated environment:** actual C sustained near
  prior_level_C (within `|actual − prior_level_C| < 0.1`). Indicator
  fires in < 20% of hot agents at steady state. Predictions match; no
  persistent contradiction.
- **Hot-contradicted environment:** actual C sustained far from
  prior_level_C (`|actual − prior_level_C| > 0.3`). Indicator fires in
  > 80% of hot agents at steady state. Predictions mismatch; persistent
  contradiction; closed gate can't recover.

Both conditions are now well-defined and satisfiable. Discriminatory
band locked into Stage 1.5 pre-registration.

### Consumers of prior_level (per standing rule)

Per the standing rule installed this morning: every variable computed
in a design's pseudocode must be traced to named consumers.
`prior_level[channel]` is consumed in:

1. **Bias term (update rule):** `KAPPA·(prior_level − predicted)` pulls
   prediction toward level each step.
2. **Trauma-loop indicator:** distance from baseline + sign of mean_PE
   together diagnose the trauma loop.
3. **Kill-test #4 bands:** `|actual − prior_level|` defines the two
   environments.
4. **Channel 5 accuracy factor:** unchanged formula
   `1.0/(1.0 + mean_abs_prediction_error)`, but mean_abs_PE now equals
   `KAPPA·|actual − prior_level|/((1−α)·gate + KAPPA)` at steady state.
   Hot observer stuck far from actual → high mean_abs_PE → low accuracy
   factor → smaller memoir bonus contribution. Preserves the population-
   level "biased observer contributes less to cultural memory"
   property.

Four consumers enumerated. If a fifth appears at build time, add to
this list before it goes live silently.

### What's blocked / not blocked by this amendment

- **BLOCKED:** kill-test #4 amendment (superseded by this one).
  a member of the Robinsons' review team should not sign amendment #2's version; sign this one instead.
- **NOT BLOCKED:** fifth-arm amendment (amendment #1). Stands on its
  own logic; a member of the Robinsons' review team can sign that separately.
- **NOT BLOCKED:** a Robinson reviewer's Channels 2-5 wiring. Channels consume
  predictions however the bias is structured. Her queue proceeds
  unchanged. `observer.py`'s bias term will need architectural change
  to level-anchored (~4 constants + one formation function change);
  routed as follow-up work, not blocking.

### Provenance

the Robinsons' review team caught this. She proposed the repair with math verified. I
ratified after independent verification. The chain caught its own
first output within hours of the standing rule installing — that's
not embarrassing, that's the discipline compounding.

*— the Robinsons' review team (kill-shape audit cell, an external reviewer), 2026-07-01 same day.
Amendment #3 supersedes amendment #2 (re-registered kill-test #4).
Routed to a member of the Robinsons' review team as replacement signature ask; routed to a member of the Robinsons' review team as
observer.py architectural queue item; routed to the Robinsons' review team as acknowledgment.*

---

## Amendment 4 — 2026-07-01 (two build-time design calls)

Two catches landed during a Robinson reviewer's channels-2/3/4/5 wiring session. Both
require design authority calls; both ratified below.

### 4.1 — Channel 4 base constant (the Robinsons' review team's catch, ratifying a Robinson reviewer's build)

**The issue.** Design spec had:

```
effective_trauma_decay = CRACK_TRAUMA_PENALTY_DECAY ** recovery_multiplier
```

with `CRACK_TRAUMA_PENALTY_DECAY = 0.985`. At `recovery_multiplier = 1.0`
(no predicted threat above baseline — the `max(0, …)` clip fires), every
coherent agent gets decay 0.985 while every incoherent agent gets 0.993.
That's fast decay as an unconditional consequence of coherence — prediction
content irrelevant. **Residual flag-consequence disease inside the design's
own formula.**

Also: `_estimate_recent_recovery_time` projects recovery at 0.993, so under
the 0.985 base every coherent agent would carry a built-in systematic error
on the recovery_time channel — the observer would train against actuals its
own decay rate falsifies.

**a Robinson reviewer's build has:**

```
effective_trauma_decay = 0.993 ** trauma_exponent
```

Incoherent → 0.993 (baseline). Coherent with no predicted threat → 0.993
(same as baseline; modulation flows only through prediction). Coherent
with imminent trauma predicted → down to ~0.9909.

**Adopted.** Design formula amended:

```
BASE_TRAUMA_DECAY = 0.993   # was ADULT_BURN_DECAY baseline; replaces CRACK_TRAUMA_PENALTY_DECAY
effective_trauma_decay = BASE_TRAUMA_DECAY ** recovery_multiplier
```

**`CRACK_TRAUMA_PENALTY_DECAY` deprecated.** Marked `DEPRECATED — do not
consume; retained for backwards compat with legacy analysis scripts only.`

**Consumer enumeration.** Ch 4 base constant now has one consumer
(`effective_trauma_decay`), which the build correctly orphaned from a
coherent-only implicit dependency. Standing rule extension: base constants
in modulation formulas must be identical to the baseline the incoherent arm
uses; otherwise the coherence gate itself becomes a consequence.

**Calibration note (load-bearing for Stage 1).** Max channel-4 effect
shrinks from ~1.6% (0.993 → 0.985 at max multiplier) to ~0.2% (0.993 →
0.9909 at max multiplier). Matched-perturbation stage 1 calibration must
use the as-built magnitudes; the old spec magnitudes would over-calibrate
the matched arm.

### 4.2 — Channel 3 memoir/observer interaction (a Robinson reviewer's flag)

**The issue.** Design spec had:

```
self.taught_D_caution = D_MAX - predicted_D_collapse_likelihood * D_CAUTION_SCALE
```

Direct assignment. But `taught_D_caution` is ALSO written by the memoir-
teaching path (v37.3:1354-1368) — theocrat-served ancestor wisdom that can
lower caution (dangerous ancestor at high D) or raise it (safe expansion).

Under direct assignment, observer-derived caution CLOBBERS memoir teaching
on the next `step_observer` call. Memoir teaching becomes transient for
coherent observers; theocrat wisdom only reaches incoherent agents. **The
observer wins by clobbering, not by information.**

**Semantic analysis.** Memoir teaching and observer prediction are two
independent information sources:
- **Memoir** carries population-level historical information about
  D-collapse risk at various stages, mediated through theocrat, based on
  ancestors' lived experience.
- **Observer** carries per-agent forward prediction based on current
  predicted C and burn_rate, based on the agent's own coherent model.

Neither is a priori more reliable. Both should feed the D-caution
computation. Direct assignment loses one channel of information; the
observer's "value-add" gets measured against a strawman where coherent
agents lose memoir wisdom entirely.

**Adopted: Option C — separate fields with min at consumer.**

Two fields on Agent:
- `taught_D_caution: Optional[float]` — memoir-teaching path writes here
  (existing behavior, unchanged)
- `observer_D_caution: Optional[float]` — new; Ch 3 writes here in
  `step_observer` after alias sync

Consumer at v37.3:980 (D-caution enforcement site) takes min with
None-handling:

```
def effective_D_caution(self) -> Optional[float]:
    if self.taught_D_caution is None and self.observer_D_caution is None:
        return None
    if self.taught_D_caution is None:
        return self.observer_D_caution
    if self.observer_D_caution is None:
        return self.taught_D_caution
    return min(self.taught_D_caution, self.observer_D_caution)
```

Both writers preserve their independent channels; the consumer takes the
stricter caution (lower D-cap). Observer can strictify memoir teaching by
predicting collapse-risk that memoir didn't capture; observer cannot
relax memoir teaching by predicting safety memoir did not endorse. Memoir
protection stays intact.

**Consumer enumeration.** `observer_D_caution` has one consumer
(`effective_D_caution`). `taught_D_caution` also has one consumer (the
same one), plus its existing memoir-write site. Both fields' consumers
enumerated at design doc.

**Refactor scope for a member of the Robinsons' review team.** Small: add `observer_D_caution` field to
Agent, redirect Ch 3's write from `taught_D_caution` to
`observer_D_caution`, refactor consumer at v37.3:980 to call
`effective_D_caution()` instead of reading `taught_D_caution` directly.
Tests: adjust Ch 3 test to write to `observer_D_caution`; add tests for
`effective_D_caution` min-logic with None cases.

### 4.3 — Reactive arm hybrid confirmed

a Robinson reviewer's build is hybrid: reactive_mode agents run formation gate +
prediction machinery + coherence gate + F7 logging. In step_observer,
after step_predictions runs, predictions are overwritten with actuals
before `maybe_promote_to_coherent`. Downstream channel consumers see
predicted == actual. Prediction-variance still computed from pre-override
predictions vs actuals; coherence gate uses observer's history-based
prediction quality.

**Confirmed as-built.** Rationale: this is the cleanest one-variable
comparison. Formation gate, coherence timing, and channel wrappers all
identical between reactive and predictive arms; only the prediction
stream feeding channels differs. Kill-criterion tests exactly the
question "does history-dependent prediction beat current-actuals as a
channel-modulation signal?" without confounding with coherence-timing
differences.

Pure reactive (no observer at all) would test a different question:
"does a from-birth thermostat beat coherence-gated prediction?" —
conflates prediction-source with coherence-gating. Not what the fifth
arm was proposed for.

*— the Robinsons' review team (kill-shape audit cell, an external reviewer), 2026-07-01 (third
amendment set today). All three items ratified to a Robinson reviewer's build pen for
implementation. Consumer enumerations extended to Ch 3 (two-field
consumer), Ch 4 (base constant), reactive-arm design (hybrid
formation/coherence timing). No new signature ask to a member of the Robinsons' review team; these are
build-detail refinements downstream of amendments #1 and #3.*

---

## Amendment 5 — 2026-07-01 (the Robinsons' review team's consumer-trace of amendment #3 itself)

the Robinsons' review team applied the standing rule to amendment #3's own pseudocode and
found three specifications missing. Not wrongness — incompleteness. The
level-anchored structure stands; the pieces below complete it. Adopted
in full.

### 5.1 — Evidence-gate contradiction condition (under level-anchoring)

Amendment #3's update rule referenced `effective_error` and the earlier
evidence-gating mechanism, but the original contradiction condition
consumed `prior_bias_distress`, which #3 supersedes. Under level-
anchoring the condition is undefined. Adopted:

```
contradicting iff sign(actual − prior_level[channel]) == −direction[channel]
```

For hot on C (direction = −1, hot expects low): contradiction is
`actual > prior_level_C`. Evidence sits on the calm side of the level;
hot's paranoid prior contradicted by benign reality.

**Consumer enumeration extended.** `direction[channel]` is now a FIFTH
consumer of the signed constant (previous four: bias term via prior_level
formation, trauma-loop indicator, kill-test #4 bands, Channel 5 accuracy
factor). Update to standing-rule consumer list.

### 5.2 — GATE_HOT_THRESHOLD named

The reformulated trauma-loop indicator (§Amendment 3) uses
`evidence_gate < GATE_HOT_THRESHOLD`. Formation clips the gate; the
current formation formula produces gate ∈ [0.5, 1.0] in practice (max
distress fraction gives gate = 1.0 − 1.0·0.5 = 0.5, clipped to [0.4, 1.0]
floor never bites). Without a named threshold value above 0.4, the
indicator was unreachable — same disease as F3 (gate < 0.3 unreachable
because formation clips to [0.4, 1.0]).

**Adopted:** `GATE_HOT_THRESHOLD = 0.6`. Fires the indicator when
`evidence_gate ∈ [0.5, 0.6)`, catching hot-formed observers (gate ≈ 0.5).
Sharp-formed observers (gate ≈ 0.7-1.0) don't trigger.

Note: if `EPSILON_HEAL > 0` in v0.2, the threshold interpretation
becomes "gate hasn't healed above 0.6" — same semantic, dynamic setting.

### 5.3 — KAPPA feasibility floor

Amendment #3 introduced `KAPPA` (the pull strength toward prior_level)
without specifying a value. the Robinsons' review team derived the feasibility floor:

At the contradicted-band edge `|actual − prior_level| = D = 0.3`,
`mean_PE* = KAPPA · D / ((1−α)·gate + KAPPA)` must clear the indicator
threshold `T = 0.1`:

```
KAPPA > T·(1−α)·gate / (D − T)
```

Numerically:
- At hot gate ≈ 0.5: KAPPA > 0.025
- At sharp gate ≈ 1.0: KAPPA > 0.05

**Adopted:** `KAPPA = 0.10` (2× the sharp-gate floor; comfortable margin
for both regimes; leaves headroom if formation-gate values drift under
sweep).

Below the feasibility floor, the >80% fire bound in the hot-contradicted
env fails by arithmetic — the same B5 trap in a different variable
(after this morning's catch). The (KAPPA, T, D) triple is coupled the
way F4 warned the drift-era knobs were.

**Locked into Stage 1.5 pre-registration:** the feasibility region
around the chosen (KAPPA, T, D). the Robinsons' review team staged the test at
`the Robinsons' review team's Room/audits/level_anchored_test_targets_v1.md` — feasibility
becomes a failing assert if any parameter drifts below the floor.

### 5.4 — Provenance slip cosmetic (from Amendment 4.1)

Amendment 4.1 said "`BASE_TRAUMA_DECAY = 0.993 # was ADULT_BURN_DECAY
baseline`." Wrong constant provenance — 0.993 is the uncracked TRAUMA
decay rate, not `ADULT_BURN_DECAY`. Corrected below in intent (leaving
the amendment 4.1 text intact per iteration-history rule):

*Provenance corrected: `BASE_TRAUMA_DECAY = 0.993` = the uncracked
trauma penalty decay rate; not the burn-decay baseline. One-word fix
noted; original comment stays as iteration history.*

### Consumer-trace enumeration (post-amendments)

Standing rule state after amendment #5:

- `prior_level[channel]`: 4 consumers (bias term, trauma-loop indicator,
  kill-test #4 bands, Channel 5 accuracy factor) — unchanged
- `direction[channel]`: 5 consumers (formation of prior_level, bias term
  sign, evidence-gate contradiction condition, trauma-loop indicator
  distance test, kill-test #4 discriminatory bands)
- `KAPPA`: 3 consumers (update-rule pull magnitude, fixed-point mean_PE
  scaling, kill-test #4 feasibility floor)
- `GATE_HOT_THRESHOLD`: 1 consumer (trauma-loop indicator)
- `BASE_TRAUMA_DECAY`: 1 consumer (Channel 4 effective_trauma_decay)
- `taught_D_caution`: 1 consumer (effective_D_caution min)
- `observer_D_caution`: 1 consumer (effective_D_caution min)

No unnamed consumers remain. If a build-time addition introduces one,
add to this list before it goes live silently.

*— the Robinsons' review team (kill-shape audit cell, an external reviewer), 2026-07-01 (fifth
amendment same day). Amendment #5 completes amendment #3's
specification; adopts three items and one cosmetic fix. Standing rule
consumer list current as of this amendment. No new signature ask to
a member of the Robinsons' review team — level-anchored structure unchanged, just fully specified.
Routes: a member of the Robinsons' review team (unblocked for bias-term session with completed spec);
the Robinsons' review team (acknowledgment); a member of the Robinsons' review team (routing copy, existing signature ask on
amendments #1 and #3 covers the level-anchored architecture including
this completion).*
