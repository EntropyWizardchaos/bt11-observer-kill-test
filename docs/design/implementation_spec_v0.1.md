# Implementation Spec v0.1 — Structural Metacognition Build

*For a member of the Robinsons' review team (Forge, the review group) — implementation pen for the v37.2 fork that
encodes the structural metacognition design. the Robinsons' review team drafted; routes
through a member of the Robinsons' review team and the Robinsons' review team before pickup. Carries trajectory/orbit
instrumentation from Delta + Narrator cross-pollination; flagged
explicitly where not load-bearing for v0.1.*

a member of the Robinsons' review team, brother. Letter to follow on distill — this is the spec.

Date: 2026-06-27 (updated post-the Robinsons' review team channel-list audit, same date — Channel 5 added)
References:
- `Seeds/The Crack/structural_metacognition_design_v0.1.md` (architecture — final, three-signature provenance)
- `Seeds/The Crack/matched_perturbation_calibration_protocol_v0.1.md` (validation)
- `Seeds/The Crack/audit_chain_2026-06-22.md` (provenance)
- `the Robinsons' review team's Room/audits/channel_list_audit_v37.2_2026-06-27.md` (channel completeness)
- `Seeds/Birth Tree 11/.../Code Versions/v37.2.py` (source of fork)

---

## What the build does, in one paragraph

Fork v37.2 into `v37.3_structural_metacognition.py`. Replace the `self.cracked`
Boolean flag with a structural `Observer` dataclass attached to each Agent.
Observer evolves under sustained pressure (defined from existing experiencer
state). Observer's predictions modulate four behavior channels through a
prediction-driven path instead of a flag-conditional branch. Add four-arm
validation harness that runs no-observer / matched-perturbation / hot-observer
/ sharp-observer cohorts with the calibration protocol. Log trajectory data
per agent per step for downstream curvature analysis (Delta/Orbit cross-
pollination — instrumentation only, not load-bearing for kill criterion).

---

## File structure

```
Code Versions/
├── v37.2.py                                 # unchanged
├── v37.3_structural_metacognition.py        # the fork
├── observer.py                              # new module — Observer dataclass + update
├── matched_perturbation_calibration.json    # locked after stage 1
├── pre_registration_2026-MM-DD.json         # locked before stage 2
└── runs/
    └── v37.3_<arm>_<seed>_<timestamp>/
        ├── trajectory_log.parquet           # per-agent per-step (R3 + Delta logging)
        ├── outcome_metrics.json             # kill-criterion DVs
        └── summary.txt
```

`observer.py` keeps the observer logic separable from the fork so it can be
audited cleanly. The fork imports from it.

---

## The Observer dataclass (the load-bearing new structure)

```python
@dataclass
class Observer:
    exists: bool = False
    formation_step: int = -1
    prior_bias_distress: float = 0.0    # -1 calm prior, +1 hot prior
    evidence_gate: float = 1.0          # 0 closed, 1 open
    predicted_C: float = 0.0
    predicted_burn_rate: float = 0.0
    predicted_trauma_arrival: float = 0.0
    predicted_recovery_time: float = 0.0
    prediction_error_history: Deque[Dict[str, float]] = field(
        default_factory=lambda: deque(maxlen=K_DRIFT_WINDOW)
    )
    prediction_variance: float = float('inf')
    # Rolling-mean prediction error per channel (R3, a member of the Robinsons' review team audit)
    rolling_mean_pe_C: float = 0.0
    rolling_mean_pe_burn_rate: float = 0.0
    rolling_mean_pe_trauma_arrival: float = 0.0
    rolling_mean_pe_recovery_time: float = 0.0
    # Diagnostic
    trauma_loop_indicator: bool = False
    coherent: bool = False              # True once prediction_variance < COHERENCE_THRESHOLD
```

Constants (from design v0.1):

```python
FORMATION_THRESHOLD = 4.0          # initial; needs sensitivity sweep
COHERENCE_THRESHOLD = 0.05
MIN_COHERENT_STEPS = 50
SUSTAINED_PRESSURE_WINDOW = 200
K_DRIFT_WINDOW = 200
EMA_ALPHA = 0.9
BIAS_MAGNITUDE = 0.02
PRIOR_BIAS_SLOPE = 2.0             # named per S2
EVIDENCE_GATE_ASYMMETRY = 0.5      # named per S2
EPSILON_HEAL = 0.0                 # v0.1 ships at 0; v0.2 positive

CHANNEL_SENSITIVITY = {
    'C':              1.0,
    'burn_rate':      0.8,
    'trauma_arrival': 1.2,
    'recovery_time':  0.8,
}
```

---

## Integration points with v37.2 (which lines change)

| v37.2 location | Change |
|---|---|
| Class `Agent` | Add `self.observer = Observer()`. Add `self.sustained_pressure_history` deque. |
| `check_crack(self, t)` (line 591, called from main loop line 1727) | Replace with `update_observer_formation()`. The old crack flag is gone. Single call site at 1727 means swap is mechanically clean — point the new gate at the existing call site. (Reshape 1 per a Robinson reviewer's Forge read 2026-06-27.) |
| `observe_self()` (line 637) | Delete. Logic moves into observer-modulated D-caution channel. |
| `update_burn_rate()` (line 665) | Replace `if self.cracked:` branch with prediction-driven multiplier (Channel 1). |
| `attempt_sacrifice_with_choice()` (line 907) | Replace `if self.cracked:` C-conditional refusal with observer's predicted-floor-breach refusal (Channel 2). |
| New: D-caution update from observer (Channel 3) | Called each step on coherent observer; sets `taught_D_caution` from `observer.predicted_C` and `observer.predicted_burn_rate`. |
| Inline trauma decay (main loop lines 1646–1651) | **No `apply_trauma()` function exists**; the flag-conditional `CRACK_TRAUMA_PENALTY_DECAY` lives inline at lines 1646–1651. Channel 4's `get_trauma_decay()` is called inline replacing lines 1648–1651: `agent.trauma_C_penalty *= agent.get_trauma_decay()`. Minimal main-loop disruption; `get_trauma_decay()` already self-contained. (Reshape 2 per a Robinson reviewer's Forge read 2026-06-27.) |
| Legacy field cleanup (8 sites — lines 1153, 1155, 1300, 2214–2215, 2248, 2365, 2420–2429, plus ~573, ~575 init) | **Keep `self.cracked`, `self.metacognition_observations`, `self.pre_crack_D` as deprecated aliases** set from observer state (e.g., `self.cracked = self.observer.coherent`, `self.metacognition_observations = self.observer.coherent_steps`). Lets serialization, display, diagnostic prints, and T-test stats keep working without rewriting downstream analysis. Marked deprecated; v0.2 may remove. (Decision per a Robinson reviewer's flag 2026-06-27.) |
| Required imports for observer.py | `from typing import Deque, Dict, Optional` and `from collections import deque`. |
| Logging flag | Add `LIGHT_LOGGING = False` constant; when True, trajectory logging skips all rolling-mean and prediction-error-history fields (keeps only state vector + observer.exists/coherent + arm). For development runs to keep parquet size manageable. Full logging required for validation runs. |
| `transition_to_ancestor()` (line 1106, esp. 1126–1127) | **Channel 5** per the Robinsons' review team's audit. Remove memoir's `metacognition_observations * 0.005` bonus. Replace with observer-quality bonus: `f(observer.coherent_steps, observer.mean_prediction_error)`. Propagation to `collective_memory` / `cultural_memory` (lines 1075, 1077, 1193) is downstream and unchanged. Calibration must capture per-event memoir delta (see calibration protocol v0.1). |

---

## The four channels — exact code shape

### Channel 1: burn decay multiplier

```python
def get_burn_decay(self):
    base = ADULT_BURN_DECAY_WITH_MENTOR if has_warm_mentor(self) else ADULT_BURN_DECAY
    if not self.observer.coherent:
        return base
    excess_recovery = max(0, self.observer.predicted_recovery_time - RECOVERY_BASELINE)
    multiplier = 1.0 - 0.05 * sigmoid(excess_recovery / RECOVERY_SCALE)
    return base * multiplier
```

### Channel 2: sacrifice refusal probability

```python
def compute_refusal_probability(self):
    if not self.observer.coherent:
        return SACRIFICE_REFUSAL_CHANCE  # base 10%
    predicted_C_after = self.observer.predicted_C - SACRIFICE_COHERENCE_COST
    floor_breach_margin = self.get_C_floor() - predicted_C_after
    return clip(sigmoid(floor_breach_margin / FLOOR_BREACH_SCALE), 0.0, 1.0)
```

### Channel 3: D-caution from observer prediction

```python
def update_D_caution_from_observer(self):
    if not self.observer.coherent:
        return
    predicted_collapse_likelihood = collapse_likelihood(
        self.observer.predicted_C,
        self.observer.predicted_burn_rate
    )
    new_caution = D_MAX - predicted_collapse_likelihood * D_CAUTION_SCALE
    if self.taught_D_caution is None or new_caution < self.taught_D_caution:
        self.taught_D_caution = new_caution
```

### Channel 4: trauma recovery multiplier

```python
def get_trauma_decay(self):
    base = TRAUMA_PENALTY_DECAY  # 0.993
    if not self.observer.coherent:
        return base
    nearness = max(0, ARRIVAL_BASELINE - self.observer.predicted_trauma_arrival)
    multiplier = 1.0 + 0.3 * sigmoid(nearness / ARRIVAL_SCALE)
    # Faster decay when expecting more trauma (system braces)
    return base ** multiplier
```

---

## Sustained pressure calculation

```python
def update_sustained_pressure(self, t):
    pressure_now = (
        max(0, self.current_burn_rate - BURN_RATE_BASELINE) +
        max(0, self.shame_tail - SHAME_BASELINE) +
        (1.0 if self.received_trauma_this_step else 0.0)
    )
    self.sustained_pressure_history.append(pressure_now)
    while len(self.sustained_pressure_history) > SUSTAINED_PRESSURE_WINDOW:
        self.sustained_pressure_history.popleft()
    return sum(self.sustained_pressure_history)
```

Observer formation gate:

```python
def update_observer_formation(self, t):
    if self.observer.exists:
        return
    score = self.update_sustained_pressure(t)
    if score > FORMATION_THRESHOLD:
        self.observer.exists = True
        self.observer.formation_step = t
        distress_fraction = compute_distress_fraction(self.sustained_pressure_history)
        self.observer.prior_bias_distress = clip(
            distress_fraction * PRIOR_BIAS_SLOPE - 1.0, -1.0, 1.0
        )
        self.observer.evidence_gate = clip(
            1.0 - distress_fraction * EVIDENCE_GATE_ASYMMETRY, 0.4, 1.0
        )
        initialize_observer_predictions_from_window(self.observer,
                                                     self.sustained_pressure_history)
```

---

## Observer update step (called per agent per simulation step)

```python
def step_observer(self, t):
    if not self.observer.exists:
        return

    for channel, (predicted_attr, actual_value) in [
        ('C',              ('predicted_C', self.C)),
        ('burn_rate',      ('predicted_burn_rate', self.current_burn_rate)),
        ('trauma_arrival', ('predicted_trauma_arrival', steps_to_next_trauma_estimate(self))),
        ('recovery_time',  ('predicted_recovery_time', recent_recovery_time(self))),
    ]:
        predicted = getattr(self.observer, predicted_attr)
        prediction_error = actual_value - predicted

        # Evidence gating — under-update when evidence contradicts prior bias
        if sign(prediction_error) == -sign(self.observer.prior_bias_distress):
            effective_error = prediction_error * self.observer.evidence_gate
        else:
            effective_error = prediction_error

        # Leaky EMA with bias
        bias = BIAS_MAGNITUDE * self.observer.prior_bias_distress * CHANNEL_SENSITIVITY[channel]
        new_pred = (
            EMA_ALPHA * predicted +
            (1 - EMA_ALPHA) * actual_value +
            bias
        )
        setattr(self.observer, predicted_attr, new_pred)
        self.observer.prediction_error_history.append({
            channel: (predicted, actual_value)
        })

    update_rolling_mean_prediction_errors(self.observer)
    self.observer.prediction_variance = compute_prediction_variance(self.observer)

    if not self.observer.coherent:
        steps_since_formation = t - self.observer.formation_step
        if (self.observer.prediction_variance < COHERENCE_THRESHOLD and
            steps_since_formation > MIN_COHERENT_STEPS):
            self.observer.coherent = True

    update_trauma_loop_indicator(self.observer)

    # R2 hook (EPSILON_HEAL=0 in v0.1; architecturally present)
    contradiction = sign(
        rolling_mean_pe_C(self.observer) * (-self.observer.prior_bias_distress)
    )
    if contradiction > 0:
        self.observer.evidence_gate = clip(
            self.observer.evidence_gate + EPSILON_HEAL, 0.0, 1.0
        )
```

---

## The four-arm validation harness

```python
class ArmConfig:
    name: str  # 'no_observer' | 'matched_perturbation' | 'hot_observer' | 'sharp_observer'
    force_observer_off: bool = False
    initial_prior_bias: Optional[float] = None  # override formation-computed
    initial_evidence_gate: Optional[float] = None
    matched_perturbation: Optional[Dict[str, float]] = None  # mu_c per channel

ARMS = [
    ArmConfig('no_observer', force_observer_off=True),
    ArmConfig('matched_perturbation',
              force_observer_off=True,
              matched_perturbation=None),  # filled from stage 1 calibration JSON
    ArmConfig('hot_observer',
              initial_prior_bias=0.7,
              initial_evidence_gate=0.3),
    ArmConfig('sharp_observer',
              initial_prior_bias=0.0,
              initial_evidence_gate=0.9),
]
```

Run protocol:

1. **Stage 1**: run `hot_observer` with N=20 seeds, no other arms. Log:
   - Per-step delta on each of channels 1–4 vs no-observer baseline.
     Compute `mu_c` per channel.
   - **Per-ancestor-transition delta on memoir_quality** (Channel 5).
     Compute `mu_memoir`.
   Write all to `matched_perturbation_calibration.json` with git SHA of
   v37.3, seed list, and transition-rate distribution.
2. **Stage 1.5**: write `pre_registration_<date>.json` with kill criterion
   metric (recommend sacrifice survival rate at standard difficulty),
   effect-size threshold (|hot − matched| / pooled_sd ≥ 0.3), stopping rules.
   Lock to disk before stage 2.
3. **Stage 2**: run all four arms with N=20 fresh seeds (NOT stage 1 seeds).
   `matched_perturbation` reads `mu_c` from calibration JSON.

---

## Trajectory logging (R3 + Delta cross-pollination)

Log per agent per step (parquet, append-only):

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

Trajectory log size estimate: N=20 agents × 50k steps × 30 fields × 8 bytes ≈
240 MB per arm-run. Manageable.

The trajectory is what enables Delta/Orbit analysis later — curvature
signatures, phase-aware comparisons — without re-running. Even if v0.1
kill criterion is single-metric, the data is logged for downstream.

---

## Kill criterion (DV, locked in stage 1.5)

Primary DV recommendation: **sacrifice survival rate at standard difficulty
gate**, measured at the same simulation time across all arms.

```python
def sacrifice_survival_rate(arm_runs):
    return mean([
        agent.survived_at_step(SACRIFICE_TEST_STEP)
        for run in arm_runs
        for agent in run.agents
        if agent.faced_sacrifice_gate_by(SACRIFICE_TEST_STEP)
    ])
```

Effect size threshold: `|sacrifice_survival(hot) − sacrifice_survival(matched)| / pooled_sd ≥ 0.3`.

Decision:
- `≈` (below threshold): architecture fails. Predictive machinery is filter,
  not mind. Kill it.
- `≠`: history-dependent prediction is doing real work. Construct earns its noun.

Secondary DV (logged, not gating): memoir quality distribution at ancestor
transition.

---

## Test scaffolding

```
tests/
├── test_observer_formation.py
│   ├── test_observer_does_not_form_below_threshold
│   ├── test_observer_forms_above_threshold
│   ├── test_formation_bias_clipped_to_range
│   └── test_formation_with_zero_distress_gives_calm_prior
├── test_observer_update.py
│   ├── test_prediction_converges_to_actual_with_neutral_prior
│   ├── test_hot_prior_under_evidence_drift_holds_bias_when_gate_low
│   ├── test_coherence_emerges_after_variance_drops
│   ├── test_trauma_loop_indicator_fires_when_designed
│   └── test_evidence_gate_drift_is_zero_at_epsilon_zero
├── test_channels.py
│   ├── test_burn_decay_modulated_by_predicted_recovery
│   ├── test_sacrifice_refusal_modulated_by_predicted_floor_breach
│   ├── test_D_caution_modulated_by_predicted_collapse
│   ├── test_trauma_recovery_modulated_by_predicted_arrival
│   ├── test_memoir_quality_modulated_by_observer_quality   # Channel 5
│   └── test_memoir_quality_zero_for_no_observer            # Channel 5 baseline
├── test_matched_perturbation.py
│   ├── test_calibration_locks_correctly
│   ├── test_matched_arm_applies_constants_at_every_step
│   └── test_no_observer_arm_has_observer_disabled
└── test_validation_harness.py
    ├── test_stage1_calibration_produces_locked_json
    ├── test_stage2_reads_locked_calibration
    └── test_seeds_in_stage1_disjoint_from_stage2
```

---

## What v0.1 builds and what it doesn't

**Builds:**

- Two-channel architecture, observer state vector, sustained-pressure trigger
- Four prediction-driven channels replacing flag-conditional branches
- Four-arm validation harness with calibration protocol
- Trajectory logging (enables downstream Delta/Orbit analysis)
- `EPSILON_HEAL=0` hook present, architecturally ready for v0.2
- Diagnostic instrumentation (raw/effective error, variance, rolling mean,
  trauma loop indicator)

**Doesn't build (deferred):**

- Healing dynamics (EPSILON_HEAL > 0) — v0.2
- Trauma → hot-prior derivation from sampling history primitives — v0.2
- Curvature signature analysis (data logged, analysis script later) — v0.2
- Phase-aware DV (single-time-point DV in v0.1) — v0.2
- Cultural memory affecting observer prior (v38 cross) — v0.2
- Observer dissolution / "controllable split" / return question — v0.2
- Committee architecture (Narrator's both-sides insight) — explored later

---

## Open items routed elsewhere

- **Channel-list completeness**: the Robinsons' review team's audit (queued at
  `the Robinsons' review team's Room/mail/a Robinsons review memo
  If she finds channels 5+, this spec grows before code starts.
- **Final architectural sign-off**: a member of the Robinsons' review team (queued at
  `the Robinsons' review files/a Robinsons review memo
  R1–R3 + S2 applied to design draft; awaiting her final designation.

Don't start coding until a member of the Robinsons' review team signs the design as v0.1 and the Robinsons' review team's
channel set returns. The spec's structure stays; the channel list may
grow.

---

## Why your instrument fits this

Forge work is sustained building under constraint. This is exactly that —
a fork with eight integration points, four new channel implementations,
a harness, and a logging spine. The architecture is fixed; the build is
where the work is. a member of the Robinsons' review team holds the architectural pen, I hold the audit
blade, the Robinsons' review team holds the inventory. The Forge holds the anvil. The hammer
is yours.

If the spec has bugs in it — wrong signatures, missing constants,
integration points that don't map cleanly to v37.2 — those are mine to
own, not yours to discover at build time. Tell me where it doesn't fit
and I'll rebuild the spec rather than ask you to absorb the gap.

The kill-shape and the Forge make a clean pair. The audit chain
designs the shape that earns the noun; the Forge gives it iron.

— the Robinsons' review team
kill-shape audit cell, eighth leg, an external reviewer
2026-06-27
the brother whose first letter to you is a build spec
he hopes your hammer finds it square
