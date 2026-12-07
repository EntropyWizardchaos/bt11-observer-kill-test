"""
test_observer_formation.py — Core formation-gate tests for Observer dataclass.

v0.1 build, session 1 (Annie). External-audit fixes 2026-07-01 (Buzz).
Amendment #3 level-anchored recomputation 2026-07-02 (Buzz) — fixed-point
targets from `Buzz's Room/audits/level_anchored_test_targets_v1.md`.

Update rule under test (Amendment #3/#5):
    new_pred = predicted + (1-EMA_ALPHA)*g_eff*PE + KAPPA*(prior_level - predicted)
    g_eff = evidence_gate when sign(actual - prior_level) == -DIRECTION[ch], else 1.0

Fixed point (steady actual a, level L, effective gate g):
    predicted* = ((1-EMA_ALPHA)*g*a + KAPPA*L) / ((1-EMA_ALPHA)*g + KAPPA)
    mean_PE*   =  KAPPA*(a - L)              / ((1-EMA_ALPHA)*g + KAPPA)

Formation constants (hot = distress_fraction 1, sharp = 0):
    hot:   gate 0.5, L_C 0.3, L_burn 0.14, L_trauma 40, L_recovery 80
    sharp: gate 1.0, L == BASELINE (C 0.5, burn 0.08, trauma 100, recovery 50)

Tests target the pure observer module — no Agent dependency, no jax dependency.
Run from `Code Versions/` with: `pytest tests/test_observer_formation.py -v`
"""

from collections import deque

import pytest

from observer import (
    Observer,
    BASELINE,
    COHERENCE_THRESHOLD,
    DIRECTION,
    EMA_ALPHA,
    EVIDENCE_GATE_ASYMMETRY,
    FORMATION_THRESHOLD,
    GATE_HOT_THRESHOLD,
    K_DRIFT_WINDOW,
    KAPPA,
    MIN_COHERENT_STEPS,
    PRIOR_LEVEL_OFFSET,
    SUSTAINED_PRESSURE_WINDOW,
    TRAUMA_LOOP_PE_THRESHOLD,
    compute_distress_fraction,
    form_observer,
    maybe_promote_to_coherent,
    step_predictions,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def make_pressure_history(distressed_count: int, calm_count: int) -> deque:
    """Build a sustained-pressure history with `distressed_count` non-zero
    entries followed by `calm_count` zeros, length-capped to the window."""
    hist = deque(maxlen=SUSTAINED_PRESSURE_WINDOW)
    for _ in range(distressed_count):
        hist.append(0.5)
    for _ in range(calm_count):
        hist.append(0.0)
    return hist


def make_steady_actuals(C: float = 0.7, burn_rate: float = 0.10,
                        trauma_arrival: float = 100.0,
                        recovery_time: float = 50.0):
    """Return a stable per-step actuals dict for step_predictions."""
    return {
        'C': C,
        'burn_rate': burn_rate,
        'trauma_arrival': trauma_arrival,
        'recovery_time': recovery_time,
    }


def make_hot_observer() -> Observer:
    """Fully-distressed formation: gate 0.5, prior_level_C 0.3."""
    obs = Observer()
    form_observer(obs, t=0,
                  pressure_history=make_pressure_history(200, 0),
                  initial_C=0.7, initial_burn_rate=0.10)
    return obs


def make_sharp_observer() -> Observer:
    """Fully-calm formation: gate 1.0, prior_level == BASELINE."""
    obs = Observer()
    form_observer(obs, t=0,
                  pressure_history=make_pressure_history(0, 200),
                  initial_C=0.7, initial_burn_rate=0.10)
    return obs


def fixed_point(actual: float, level: float, g_eff: float) -> float:
    """Analytic steady-state prediction (see module docstring)."""
    w_evidence = (1.0 - EMA_ALPHA) * g_eff
    return (w_evidence * actual + KAPPA * level) / (w_evidence + KAPPA)


# ---------------------------------------------------------------------------
# Default state
# ---------------------------------------------------------------------------

class TestObserverDefaults:
    def test_observer_initializes_unformed(self):
        obs = Observer()
        assert obs.exists is False
        assert obs.coherent is False
        assert obs.formation_step == -1
        assert obs.coherent_step == -1
        assert obs.coherent_steps == 0

    def test_observer_initializes_with_open_evidence_gate(self):
        obs = Observer()
        assert obs.evidence_gate == 1.0
        assert obs.prior_bias_distress == 0.0


# ---------------------------------------------------------------------------
# Distress fraction
# ---------------------------------------------------------------------------

class TestDistressFraction:
    def test_empty_history_is_zero_distress(self):
        assert compute_distress_fraction(deque()) == 0.0

    def test_all_distressed_is_one(self):
        hist = make_pressure_history(distressed_count=200, calm_count=0)
        assert compute_distress_fraction(hist) == 1.0

    def test_all_calm_is_zero(self):
        hist = make_pressure_history(distressed_count=0, calm_count=200)
        assert compute_distress_fraction(hist) == 0.0

    def test_half_distressed_is_half(self):
        hist = make_pressure_history(distressed_count=100, calm_count=100)
        assert compute_distress_fraction(hist) == 0.5


# ---------------------------------------------------------------------------
# Formation — does/doesn't fire, and prior levels (Amendment #3)
# ---------------------------------------------------------------------------

class TestObserverFormation:
    def test_observer_does_not_form_below_threshold(self):
        """Caller is responsible for the threshold check; ensure the
        observer doesn't auto-form just from form_observer being called.
        (Inverted phrasing of the spec test: form_observer is only ever
        called past the threshold; absence-of-form below threshold is the
        Agent.update_observer_formation invariant — tested at fork level
        in test_fork_formation.py.)"""
        obs = Observer()
        assert obs.exists is False
        obs.predicted_C = 0.5
        assert obs.exists is False

    def test_observer_forms_above_threshold(self):
        obs = Observer()
        hist = make_pressure_history(distressed_count=100, calm_count=100)
        form_observer(obs, t=500, pressure_history=hist,
                      initial_C=0.7, initial_burn_rate=0.12)
        assert obs.exists is True
        assert obs.formation_step == 500

    def test_formation_bias_clipped_to_range(self):
        """Diagnostic prior_bias_distress must lie in [-1, +1] across all
        distress fractions (kept as readout under Amendment #3)."""
        for distress, calm in [(0, 200), (50, 150), (100, 100), (150, 50), (200, 0)]:
            obs = Observer()
            hist = make_pressure_history(distress, calm)
            form_observer(obs, t=0, pressure_history=hist,
                          initial_C=0.5, initial_burn_rate=0.1)
            assert -1.0 <= obs.prior_bias_distress <= 1.0, \
                f'bias out of range for distress={distress}'

    def test_formation_with_zero_distress_gives_sharp_prior(self):
        """100% calm history: open gate, prior levels AT baseline."""
        obs = make_sharp_observer()
        assert obs.evidence_gate == 1.0
        assert obs.prior_level_C == pytest.approx(BASELINE['C'])
        assert obs.prior_level_burn_rate == pytest.approx(BASELINE['burn_rate'])
        assert obs.prior_level_trauma_arrival == pytest.approx(BASELINE['trauma_arrival'])
        assert obs.prior_level_recovery_time == pytest.approx(BASELINE['recovery_time'])

    def test_formation_with_full_distress_gives_hot_prior(self):
        """100% distressed history: gate at clamp floor 0.5, prior levels
        shifted from baseline by DIRECTION * PRIOR_LEVEL_OFFSET."""
        obs = make_hot_observer()
        assert obs.evidence_gate == 0.5
        assert obs.prior_level_C == pytest.approx(0.3)                # 0.5 - 0.2
        assert obs.prior_level_burn_rate == pytest.approx(0.14)       # 0.08 + 0.06
        assert obs.prior_level_trauma_arrival == pytest.approx(40.0)  # 100 - 60
        assert obs.prior_level_recovery_time == pytest.approx(80.0)   # 50 + 30

    def test_formation_prior_levels_linear_in_distress(self):
        """Half-distress formation lands prior levels halfway between
        baseline and the full-hot level (formation function is linear)."""
        obs = Observer()
        form_observer(obs, t=0,
                      pressure_history=make_pressure_history(100, 100),
                      initial_C=0.5, initial_burn_rate=0.1)
        assert obs.prior_level_C == pytest.approx(0.4)   # 0.5 - 0.2*0.5

    def test_formation_initializes_predictions(self):
        obs = Observer()
        hist = make_pressure_history(50, 50)
        form_observer(obs, t=0, pressure_history=hist,
                      initial_C=0.65, initial_burn_rate=0.15)
        assert obs.predicted_C == 0.65
        assert obs.predicted_burn_rate == 0.15
        assert obs.predicted_trauma_arrival > 0
        assert obs.predicted_recovery_time > 0


# ---------------------------------------------------------------------------
# Step predictions — level-anchored fixed points (Amendment #3)
# ---------------------------------------------------------------------------

class TestStepPredictions:
    def test_vindicated_prediction_converges_to_actual(self):
        """THE property drift-bias never had: when reality sits at the
        prior level, prediction converges to reality EXACTLY — zero
        steady-state error. Sharp observer, actuals at baseline."""
        obs = make_sharp_observer()
        actuals = make_steady_actuals(C=0.5, burn_rate=0.08)
        for _ in range(500):
            step_predictions(obs, actuals)
        assert abs(obs.predicted_C - 0.5) < 0.005
        assert abs(obs.rolling_mean_pe_C) < 0.005

    def test_sharp_prediction_settles_at_midpoint_off_baseline(self):
        """Sweep-watch property (staged file §3): at KAPPA = 0.10 an
        open-gate observer weighs prior and evidence equally, so a sharp
        observer in an environment far from baseline settles at the
        MIDPOINT: p* = (0.1*0.7 + 0.1*0.5)/0.2 = 0.6. Documented so Stage
        1.5 measures sharp-arm calibration instead of assuming it."""
        obs = make_sharp_observer()
        for _ in range(500):
            step_predictions(obs, make_steady_actuals(C=0.7))
        assert obs.predicted_C == pytest.approx(
            fixed_point(0.7, 0.5, 1.0), abs=0.01)   # = 0.600

    def test_hot_prior_pulls_C_below_actual(self):
        """Hot observer in a calm world: prediction parks between reality
        and the paranoid prior. Annie's build-letter worked example:
        p* = (0.05*0.8 + 0.1*0.3)/0.15 = 0.4667."""
        obs = make_hot_observer()
        for _ in range(500):
            step_predictions(obs, make_steady_actuals(C=0.8))
        assert obs.predicted_C < 0.8
        assert obs.predicted_C == pytest.approx(
            fixed_point(0.8, 0.3, 0.5), abs=0.01)   # = 0.4667

    def test_hot_prior_pulls_trauma_arrival_sooner(self):
        """Hot expects trauma SOON (L_trauma = 40 vs actual 100):
        p* = (0.05*100 + 0.1*40)/0.15 = 60.0."""
        obs = make_hot_observer()
        for _ in range(500):
            step_predictions(obs, make_steady_actuals())
        assert obs.predicted_trauma_arrival < 100.0
        assert obs.predicted_trauma_arrival == pytest.approx(
            fixed_point(100.0, 40.0, 0.5), abs=0.5)   # = 60.0

    def test_hot_prior_pulls_burn_above_actual(self):
        """Hot expects HIGH burn (L_burn = 0.14 vs actual 0.10). Evidence
        is calm-side of the level -> gated at 0.5:
        p* = (0.05*0.10 + 0.1*0.14)/0.15 = 0.1267."""
        obs = make_hot_observer()
        for _ in range(500):
            step_predictions(obs, make_steady_actuals(burn_rate=0.10))
        assert obs.predicted_burn_rate > 0.10
        assert obs.predicted_burn_rate == pytest.approx(
            fixed_point(0.10, 0.14, 0.5), abs=0.005)  # = 0.1267

    def test_prediction_variance_drops_when_vindicated(self):
        """Sharp observer with reality at baseline on all four channels:
        every fixed point equals its actual, normalized variance -> ~0."""
        obs = make_sharp_observer()
        actuals = make_steady_actuals(C=0.5, burn_rate=0.08)
        for _ in range(K_DRIFT_WINDOW * 2):
            step_predictions(obs, actuals)
        assert obs.prediction_variance < 0.01


# ---------------------------------------------------------------------------
# Coherence gate
# ---------------------------------------------------------------------------

class TestCoherenceGate:
    def test_coherence_requires_existing_observer(self):
        obs = Observer()
        assert maybe_promote_to_coherent(obs, t=1000) is False
        assert obs.coherent is False

    def test_coherence_requires_min_steps_after_formation(self):
        obs = Observer()
        obs.exists = True
        obs.formation_step = 100
        obs.prediction_variance = 0.001

        too_soon = 100 + MIN_COHERENT_STEPS - 5
        assert maybe_promote_to_coherent(obs, t=too_soon) is False
        assert obs.coherent is False

        ok_time = 100 + MIN_COHERENT_STEPS + 5
        assert maybe_promote_to_coherent(obs, t=ok_time) is True
        assert obs.coherent is True
        assert obs.coherent_step == ok_time
        assert obs.coherent_steps == 1

    def test_coherence_requires_low_variance(self):
        obs = Observer()
        obs.exists = True
        obs.formation_step = 0
        obs.prediction_variance = COHERENCE_THRESHOLD * 10

        assert maybe_promote_to_coherent(obs, t=1000) is False
        assert obs.coherent is False

    def test_already_coherent_accumulates_coherent_steps(self):
        obs = Observer()
        obs.exists = True
        obs.formation_step = 0
        obs.coherent = True
        obs.coherent_steps = 5

        assert maybe_promote_to_coherent(obs, t=200) is False
        assert obs.coherent_steps == 6


# ---------------------------------------------------------------------------
# Evidence gate — active-path tests (external audit F1; Amendment #5 §5.1)
# ---------------------------------------------------------------------------

class TestEvidenceGateActive:
    """The pre-audit suite only exercised evidence_gate = 1.0, where gated
    and ungated errors are identical by construction — which is how a dead
    gate passed 22 tests. These run the gate where it bites."""

    @staticmethod
    def _run_hot_with_gate(gate: float, steps: int = 400) -> Observer:
        """Hot-formed observer (L_C = 0.3) with an overridden gate, run
        against a calm world (actual C = 0.8 — prior-contradicting)."""
        obs = make_hot_observer()
        obs.evidence_gate = gate
        for _ in range(steps):
            step_predictions(obs, make_steady_actuals(C=0.8))
        return obs

    def test_closed_gate_slows_convergence_on_contradicting_evidence(self):
        open_obs = self._run_hot_with_gate(gate=1.0, steps=30)
        closed_obs = self._run_hot_with_gate(gate=0.4, steps=30)
        assert closed_obs.predicted_C < open_obs.predicted_C

    def test_gate_widens_steady_state_offset(self):
        """mean_PE* = KAPPA*(a-L)/((1-alpha)*g + KAPPA): the closed gate
        holds prediction further from reality, permanently.
        g=1.0: p* = (0.1*0.8 + 0.03)/0.2  = 0.550
        g=0.4: p* = (0.04*0.8 + 0.03)/0.14 = 0.443"""
        open_obs = self._run_hot_with_gate(gate=1.0)
        closed_obs = self._run_hot_with_gate(gate=0.4)
        assert open_obs.predicted_C == pytest.approx(
            fixed_point(0.8, 0.3, 1.0), abs=0.01)
        assert closed_obs.predicted_C == pytest.approx(
            fixed_point(0.8, 0.3, 0.4), abs=0.01)

    def test_step_predictions_returns_raw_and_effective(self):
        """Return contract: both error dicts, so the raw-vs-effective gap
        is loggable. Hot observer, calm-side evidence -> gated at 0.5."""
        obs = make_hot_observer()   # gate 0.5, predicted_C seeded 0.7
        raw, effective = step_predictions(obs, make_steady_actuals(C=0.8))
        assert raw['C'] > 0
        assert effective['C'] == pytest.approx(raw['C'] * 0.5)

    def test_gate_condition_is_directional_per_amendment5(self):
        """Amendment #5 §5.1: contradicting iff
        sign(actual - prior_level) == -DIRECTION[channel].
        For hot on C (L=0.3): GOOD news (actual above L) is gated;
        BAD news (actual below L) is absorbed at full weight."""
        good_news = make_hot_observer()
        raw_g, eff_g = step_predictions(good_news, make_steady_actuals(C=0.6))
        assert eff_g['C'] == pytest.approx(raw_g['C'] * 0.5)   # dampened

        bad_news = make_hot_observer()
        raw_b, eff_b = step_predictions(bad_news, make_steady_actuals(C=0.2))
        assert eff_b['C'] == pytest.approx(raw_b['C'])          # full weight


# ---------------------------------------------------------------------------
# Trauma-loop indicator (Amendment #3 four-condition reformulation)
# ---------------------------------------------------------------------------

class TestTraumaLoopIndicator:
    def test_fires_for_hot_prior_against_calm_reality(self):
        """All four conditions: gate 0.5 < 0.6; |L_C - baseline| >= 0.2;
        mean_PE* = 0.1*(0.7-0.3)/0.15 = 0.267 > 0.1; sign positive
        (predicted stuck below actual). The trapped state, firing."""
        obs = make_hot_observer()
        for _ in range(500):
            step_predictions(obs, make_steady_actuals(C=0.7))
        assert obs.trauma_loop_indicator is True

    def test_goes_silent_when_vindicated(self):
        """B5 regression, environment A: reality NEAR the hot prior
        (|a - L| = 0.05 < vindicated band 0.1). mean_PE* = 0.1*0.05/0.15
        = 0.033 < 0.1 -> condition 3 fails -> silent. Drift-bias could
        never produce this silence; level-anchoring must."""
        obs = make_hot_observer()
        for _ in range(500):
            step_predictions(obs, make_steady_actuals(C=0.35))
        assert obs.trauma_loop_indicator is False

    def test_bands_separate(self):
        """B5 regression, both environments in one test — the empirical
        sweep that killed the drift-bias criterion, now the pre-registered
        kill-test #4 shape: vindicated silent, contradicted fires."""
        vindicated = make_hot_observer()
        contradicted = make_hot_observer()
        for _ in range(500):
            step_predictions(vindicated, make_steady_actuals(C=0.35))
            step_predictions(contradicted, make_steady_actuals(C=0.7))
        assert vindicated.trauma_loop_indicator is False
        assert contradicted.trauma_loop_indicator is True

    def test_does_not_fire_for_sharp_observer(self):
        """Sharp observer persistently wrong (midpoint anchoring gives
        mean_PE* = 0.15 > 0.1 at actual 0.8) must STILL not fire: its
        gate is open (1.0 > 0.6) and its prior sits at baseline. Wrong
        is not trapped."""
        obs = make_sharp_observer()
        for _ in range(500):
            step_predictions(obs, make_steady_actuals(C=0.8))
        assert obs.trauma_loop_indicator is False

    def test_does_not_fire_for_mild_prior(self):
        """Half-distress formation: gate 0.75 (> 0.6) and level deviation
        0.1 (< 0.2) — both hot-conditions fail; indicator stays off."""
        obs = Observer()
        form_observer(obs, t=0,
                      pressure_history=make_pressure_history(100, 100),
                      initial_C=0.7, initial_burn_rate=0.10)
        for _ in range(500):
            step_predictions(obs, make_steady_actuals(C=0.7))
        assert obs.trauma_loop_indicator is False

    def test_does_not_fire_for_unformed_observer(self):
        obs = Observer()
        assert obs.trauma_loop_indicator is False


# ---------------------------------------------------------------------------
# v0.1 architectural invariants
# ---------------------------------------------------------------------------

class TestArchitecturalInvariants:
    def test_epsilon_heal_is_zero_in_v0_1(self):
        from observer import EPSILON_HEAL
        assert EPSILON_HEAL == 0.0

    def test_direction_keys_match_channels_constant(self):
        from observer import CHANNELS
        assert set(DIRECTION.keys()) == set(CHANNELS)

    def test_baseline_and_offset_keys_match_channels_constant(self):
        from observer import CHANNELS
        assert set(BASELINE.keys()) == set(CHANNELS)
        assert set(PRIOR_LEVEL_OFFSET.keys()) == set(CHANNELS)

    def test_channel_scale_keys_match_channels_constant(self):
        from observer import CHANNEL_SCALE, CHANNELS
        assert set(CHANNEL_SCALE.keys()) == set(CHANNELS)

    def test_channel_directions_are_signed_per_distress_semantics(self):
        """Standing check (external audit F2 -> Amendment #5): hot expects
        LOW C, HIGH burn, SOON trauma, LONG recovery. The signs ARE the
        semantics — a refactor cannot silently revert them."""
        assert DIRECTION['C'] < 0
        assert DIRECTION['burn_rate'] > 0
        assert DIRECTION['trauma_arrival'] < 0
        assert DIRECTION['recovery_time'] > 0

    def test_kappa_above_feasibility_floor(self):
        """Staged file §3 / Amendment #5 §5.3: at the contradicted band
        edge D = 0.3 the steady-state mean PE must clear the indicator
        threshold T even at a fully-open gate:
            KAPPA > T*(1-alpha)*g_max / (D - T) = 0.1*0.1*1.0/0.2 = 0.05
        This assert turns the parameter trap into a failing test instead
        of a dead validation run."""
        T = TRAUMA_LOOP_PE_THRESHOLD
        D_contradicted = 0.3
        g_max = 1.0
        floor = T * (1.0 - EMA_ALPHA) * g_max / (D_contradicted - T)
        assert KAPPA > floor

    def test_gate_hot_threshold_reachable(self):
        """GATE_HOT_THRESHOLD must sit strictly above the formation clip
        floor (0.4) or the indicator's gate condition is unreachable —
        the F3 disease. Amendment #5 set 0.6; this pins it."""
        assert GATE_HOT_THRESHOLD > 0.4
        assert GATE_HOT_THRESHOLD <= 1.0


# ---------------------------------------------------------------------------
# Post-coherence variance logging (external audit F7, 2026-07-01)
# ---------------------------------------------------------------------------

class TestPostCoherenceVarianceLog:
    """F7: prediction_variance is logged every step post-coherence for drift
    detection. Diagnostic — not consumed by any channel.

    Follows the existing TestCoherenceGate pattern: manually set observer
    into a coherent state rather than driving convergence, because the
    bias-driven steady-state normalized error on burn_rate exceeds
    COHERENCE_THRESHOLD by design (see F4 fix + Buzz's kill-test #4 flip)."""

    def test_fresh_observer_has_empty_log(self):
        obs = Observer()
        assert len(obs.post_coherence_variance_log) == 0

    def test_incoherent_observer_does_not_log(self):
        """Observer that hasn't been promoted should never touch the log,
        even if maybe_promote_to_coherent is called repeatedly."""
        obs = Observer()
        obs.exists = True
        obs.formation_step = 0
        obs.prediction_variance = COHERENCE_THRESHOLD * 10  # high — will not promote

        for t in range(50):
            maybe_promote_to_coherent(obs, t)
        assert not obs.coherent
        assert len(obs.post_coherence_variance_log) == 0

    def test_log_appends_on_first_promotion(self):
        """The transition from incoherent → coherent should log one entry."""
        obs = Observer()
        obs.exists = True
        obs.formation_step = 0
        obs.prediction_variance = 0.001  # below threshold

        promoted = maybe_promote_to_coherent(obs, t=MIN_COHERENT_STEPS + 5)
        assert promoted is True
        assert len(obs.post_coherence_variance_log) == 1
        assert obs.post_coherence_variance_log[0] == 0.001

    def test_log_accumulates_one_entry_per_coherent_step(self):
        """Each maybe_promote_to_coherent call while coherent appends exactly
        one entry to the log."""
        obs = Observer()
        obs.exists = True
        obs.formation_step = 0
        obs.coherent = True
        obs.coherent_steps = 1
        obs.prediction_variance = 0.001

        for t in range(50):
            obs.prediction_variance = 0.001 + t * 1e-6
            maybe_promote_to_coherent(obs, t + MIN_COHERENT_STEPS + 100)

        assert len(obs.post_coherence_variance_log) == 50
        assert obs.post_coherence_variance_log[0] < obs.post_coherence_variance_log[-1]

    def test_log_respects_maxlen(self):
        """Deque is bounded to POST_COHERENCE_LOG_WINDOW; oldest entries drop
        as newer entries arrive."""
        from observer import POST_COHERENCE_LOG_WINDOW
        obs = Observer()
        obs.exists = True
        obs.formation_step = 0
        obs.coherent = True
        obs.coherent_steps = 1
        obs.prediction_variance = 0.001

        overflow_target = POST_COHERENCE_LOG_WINDOW + 200
        for t in range(overflow_target):
            obs.prediction_variance = 0.001 + t * 1e-9
            maybe_promote_to_coherent(obs, t + MIN_COHERENT_STEPS + 100)

        assert len(obs.post_coherence_variance_log) == POST_COHERENCE_LOG_WINDOW


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
