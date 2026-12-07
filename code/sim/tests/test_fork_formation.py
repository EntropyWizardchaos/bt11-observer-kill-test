"""
test_fork_formation.py — Fork-level below-threshold formation invariant.

External audit finding F8 (2026-07-01): the observer-module unit test
(`test_observer_formation.py::TestObserverFormation`) verifies the
`form_observer()` function directly, but does not exercise the fork's
`Agent.update_observer_formation()` method which is the actual formation
gate in the sim. This file closes that gap.

Load path: v37.3_structural_metacognition.py has a dot in the filename
(not importable via `import`), so we use importlib.util. Loading the fork
also triggers its heavy JAX initialization, which is why this file lives
apart from the pure-module observer tests.

Run from `Code Versions/`:
  pytest tests/test_fork_formation.py -v
"""

import importlib.util
import pathlib

import pytest
import jax


HERE = pathlib.Path(__file__).parent
FORK_PATH = HERE.parent / "v37.3_structural_metacognition.py"


@pytest.fixture(scope="module")
def fork():
    """Load the fork once per test module (JAX init is heavy)."""
    spec = importlib.util.spec_from_file_location("v37_3_fork", FORK_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _make_calm_agent(fork, agent_id: int = 0, burn_rate: float = 0.05):
    """Build an Agent whose per-step pressure contribution is guaranteed zero:
      - burn_rate < BURN_RATE_BASELINE (0.08)  → 0 burn contribution
      - shame_tail = 0.0 < SHAME_BASELINE (0.30) → 0 shame contribution
      - trauma_events empty                     → 0 trauma contribution
    """
    key = jax.random.PRNGKey(agent_id + 1)
    agent = fork.Agent(
        agent_id=agent_id,
        key=key,
        birth_step=0,
        generation=0,
        birth_burn_rate=burn_rate,
        crack_enabled=True,   # allow observer formation
        pair_id=None,
    )
    # Belt-and-suspenders: force pressure inputs to zero.
    agent.current_burn_rate = burn_rate
    agent.shame_tail = 0.0
    agent.trauma_events = []
    return agent


class TestForkBelowThresholdFormation:
    """The fork-level F8 invariant: sustained-pressure history that never
    accumulates above FORMATION_THRESHOLD must never form an observer,
    regardless of how many steps run.
    """

    def test_agent_starts_without_observer(self, fork):
        agent = _make_calm_agent(fork)
        assert not agent.observer.exists
        assert agent.observer.formation_step == -1

    def test_zero_pressure_never_forms_observer_over_window(self, fork):
        """Zero pressure per step, run for one full SUSTAINED_PRESSURE_WINDOW."""
        agent = _make_calm_agent(fork)
        for t in range(fork.SUSTAINED_PRESSURE_WINDOW):
            score = agent.update_sustained_pressure(t)
            assert score == pytest.approx(0.0), (
                f"pressure leaked at step {t}: score={score}"
            )
            formed = agent.update_observer_formation(t)
            assert not formed, f"observer formed at step {t} with zero pressure"
        assert not agent.observer.exists

    def test_zero_pressure_never_forms_observer_over_5k_steps(self, fork):
        """Longer run — sustained-pressure window rolls, but pressure stays 0."""
        agent = _make_calm_agent(fork)
        for t in range(5000):
            agent.update_sustained_pressure(t)
            agent.update_observer_formation(t)
        assert not agent.observer.exists
        # sustained_pressure_history is a bounded deque; verify saturation didn't
        # accidentally introduce ghost pressure.
        assert sum(agent.sustained_pressure_history) == pytest.approx(0.0)

    def test_subthreshold_pressure_never_forms_observer(self, fork):
        """Small positive pressure per step (burn just above baseline) —
        total stays under FORMATION_THRESHOLD across the whole window.
        """
        # Per-step pressure = burn_rate - BURN_RATE_BASELINE
        # Choose so that WINDOW * per_step_pressure < FORMATION_THRESHOLD
        # FORMATION_THRESHOLD = 4.0, WINDOW = 200 → per_step < 0.02
        # Use burn_rate = 0.08 + 0.015 = 0.095 → per_step pressure = 0.015
        # Total across full window = 3.0 < 4.0 ✓
        burn_rate = fork.BURN_RATE_BASELINE + 0.015
        agent = _make_calm_agent(fork, burn_rate=burn_rate)
        agent.current_burn_rate = burn_rate

        for t in range(fork.SUSTAINED_PRESSURE_WINDOW):
            score = agent.update_sustained_pressure(t)
            agent.update_observer_formation(t)

        # Score should have crept up but stayed below threshold.
        assert score < fork.FORMATION_THRESHOLD, (
            f"pressure exceeded threshold: score={score}, "
            f"threshold={fork.FORMATION_THRESHOLD}"
        )
        assert not agent.observer.exists

    def test_reactive_mode_overwrites_predictions_with_actuals(self, fork):
        """External audit F5: reactive fifth arm agent has its observer's
        predicted_* fields overwritten by current actuals each step. Channels
        downstream see predicted == actual (thermostat behavior), while the
        prediction machinery + variance + coherence gate + F7 log continue
        to run normally on the pre-override predictions.
        """
        key = jax.random.PRNGKey(42)
        agent = fork.Agent(
            agent_id=42,
            key=key,
            birth_step=0,
            generation=0,
            birth_burn_rate=0.20,
            crack_enabled=True,
            pair_id=None,
            reactive_mode=True,       # <-- the fifth arm
        )
        # Force observer to exist so step_observer's body runs.
        agent.observer.exists = True
        agent.observer.formation_step = 0
        # Seed observer with predictions that DO NOT match current state so
        # the override is observable.
        agent.observer.predicted_C = 0.99
        agent.observer.predicted_burn_rate = 0.99
        agent.observer.predicted_trauma_arrival = 999.0
        agent.observer.predicted_recovery_time = 999.0
        agent.C = 0.55
        agent.current_burn_rate = 0.20
        agent.trauma_events = []

        agent.step_observer(t=1)

        # After step_observer with reactive_mode=True, predictions should be
        # the current retrospective estimates, NOT the seeded values.
        assert agent.observer.predicted_C == pytest.approx(0.55)
        assert agent.observer.predicted_burn_rate == pytest.approx(0.20)
        # trauma_arrival + recovery_time are retrospective heuristics from
        # empty trauma history — verify they are the heuristic defaults,
        # not the pre-override values.
        assert agent.observer.predicted_trauma_arrival != 999.0
        assert agent.observer.predicted_recovery_time != 999.0

    def test_reactive_mode_default_is_false(self, fork):
        """Predictive agents are the default; reactive is opt-in."""
        agent = _make_calm_agent(fork)
        assert agent.reactive_mode is False

    def test_predictive_mode_leaves_predictions_alone(self, fork):
        """Sanity: without reactive_mode, step_observer does NOT overwrite
        predictions with actuals — the observer's EMA-driven predictions
        remain the source of truth.
        """
        key = jax.random.PRNGKey(43)
        agent = fork.Agent(
            agent_id=43,
            key=key,
            birth_step=0,
            generation=0,
            birth_burn_rate=0.20,
            crack_enabled=True,
            pair_id=None,
            reactive_mode=False,      # explicit predictive
        )
        agent.observer.exists = True
        agent.observer.formation_step = 0
        agent.observer.predicted_C = 0.42
        agent.C = 0.99
        agent.current_burn_rate = 0.20
        agent.trauma_events = []

        agent.step_observer(t=1)

        # predicted_C should have been updated by step_predictions' EMA
        # (moving toward actual 0.99 from starting 0.42), NOT overwritten
        # directly to 0.99. The EMA weight (0.9 retention, 0.1 error pull)
        # means one step covers ~10% of the gap.
        assert agent.observer.predicted_C > 0.42
        assert agent.observer.predicted_C < 0.99

    def test_crack_disabled_never_forms_even_at_high_pressure(self, fork):
        """crack_enabled=False agents track counterfactual but never form —
        preserves the paired-cohort control arm.
        """
        # High burn rate = sustained pressure will exceed threshold
        key = jax.random.PRNGKey(999)
        agent = fork.Agent(
            agent_id=999,
            key=key,
            birth_step=0,
            generation=0,
            birth_burn_rate=0.30,   # well above baseline
            crack_enabled=False,    # counterfactual arm
            pair_id=None,
        )
        agent.current_burn_rate = 0.30
        agent.shame_tail = 0.50   # also above baseline
        agent.trauma_events = []

        # Run long enough to blow past threshold
        for t in range(fork.SUSTAINED_PRESSURE_WINDOW * 2):
            agent.update_sustained_pressure(t)
            formed = agent.update_observer_formation(t)
            assert not formed, (
                "crack-disabled agent formed observer at step {t}"
            )

        assert not agent.observer.exists, (
            "crack-disabled agent formed observer despite crack_enabled=False"
        )
        # Counterfactual should have fired though
        assert agent.would_have_cracked, (
            "high-pressure crack-disabled agent should have logged "
            "would_have_cracked=True for the counterfactual arm"
        )


class TestEffectiveDCaution:
    """Ch 3 refactor (Salazaar amendment #4, 2026-07-01): observer-derived and
    memoir-derived caution write to independent fields and merge via min-with-
    None-handling at the consumer. Observer strictifies memoir but never
    relaxes it."""

    def test_both_none_returns_none(self, fork):
        agent = _make_calm_agent(fork)
        assert agent.taught_D_caution is None
        assert agent.observer_D_caution is None
        assert agent.effective_D_caution() is None

    def test_only_memoir_returns_memoir(self, fork):
        agent = _make_calm_agent(fork)
        agent.taught_D_caution = 15.0
        assert agent.observer_D_caution is None
        assert agent.effective_D_caution() == 15.0

    def test_only_observer_returns_observer(self, fork):
        agent = _make_calm_agent(fork)
        agent.observer_D_caution = 20.0
        assert agent.taught_D_caution is None
        assert agent.effective_D_caution() == 20.0

    def test_both_populated_returns_min(self, fork):
        """The load-bearing invariant: observer can strictify memoir but
        never relax it. min() implements that."""
        agent = _make_calm_agent(fork)
        agent.taught_D_caution = 25.0
        agent.observer_D_caution = 10.0   # observer sees collapse risk
        assert agent.effective_D_caution() == 10.0

    def test_observer_cannot_relax_memoir_protection(self, fork):
        """When memoir set a strict caution and observer predicts safety,
        memoir's stricter value wins. Observer's more permissive prediction
        never overrides ancestor wisdom."""
        agent = _make_calm_agent(fork)
        agent.taught_D_caution = 8.0       # memoir: strict
        agent.observer_D_caution = 30.0    # observer: relaxed
        assert agent.effective_D_caution() == 8.0

    def test_ch3_wire_writes_to_observer_D_caution_not_taught(self, fork):
        """Verify step_observer's Ch 3 wire writes to observer_D_caution,
        leaving taught_D_caution untouched."""
        key = jax.random.PRNGKey(101)
        agent = fork.Agent(
            agent_id=101, key=key, birth_step=0, generation=0,
            birth_burn_rate=0.15, crack_enabled=True, pair_id=None,
        )
        # Force observer into coherent state (bypass formation for test speed).
        agent.observer.exists = True
        agent.observer.formation_step = 0
        agent.observer.coherent = True
        agent.observer.coherent_steps = 1
        agent.observer.predicted_C = 0.3
        agent.observer.predicted_burn_rate = 0.15
        agent.trauma_events = []

        # Pre-set memoir to a known value so we can prove it doesn't change.
        agent.taught_D_caution = 42.0

        agent.step_observer(t=100)

        # observer_D_caution should be set by Ch 3.
        assert agent.observer_D_caution is not None
        # taught_D_caution should be unchanged — Ch 3 does not touch it.
        assert agent.taught_D_caution == 42.0
