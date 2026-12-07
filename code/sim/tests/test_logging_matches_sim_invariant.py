"""test_logging_matches_sim_invariant.py — logger must not recompute

Added 2026-10-04 per Harley's Amendment 2 on the sim-vs-logger duplication
bug caught in the Stage 1 dry-run gate.

Prior to this fix, Channel 2 (refusal_prob_canonical) was computed in TWO
places: the sacrifice gate (correctly coherence-gated) and the per-step
channel_snapshots logger (NOT coherence-gated, and at a different sacrifice
cost). The two drifted — the logger shifted hot vs no_obs arms pre-coherence
by observer prediction, which compute_paired_deltas would have measured as
a Channel 2 modulation effect in Stage 2.

The fix: Agent.canonicalize_observer_channels() runs once per agent per step
at the top of the sim loop. It writes canonical_burn_decay_mult,
canonical_trauma_decay_exp, canonical_refusal_chance (operational cost 0.04,
feeds the kill criterion), and refusal_prob_ref_cost_0_1 (diagnostic
reference at cost 0.1, excluded from kill criterion). All sim use-sites and
the channel_snapshots logger read from these stored attributes.

This test enforces that discipline. If any future amendment adds a channel
or moves a use-site back to recomputation, the duplication class resurfaces
silently — and this test fails first.

If this test fails you have two paths:
  1. If you intentionally added a new observer-modulated channel, add a
     corresponding canonical_<channel> attribute, compute it inside
     canonicalize_observer_channels() under the single gate, and update
     every sim use-site and the logger to read from the attribute.
  2. If you accidentally moved a use-site back to recomputation, replace
     the `*_from_observer(` call with the stored canonical attribute.

Sibling test: test_coherence_gate_invariant.py (τ ↔ MCS joint constraint).
"""

from __future__ import annotations

import importlib.util
import io
import re
import sys
from contextlib import redirect_stdout
from pathlib import Path

import pytest


HERE = Path(__file__).parent
V37 = HERE.parent / "v37.3.1_structural_metacognition_arm_harness.py"
OBSERVER = HERE.parent / "observer.py"

# The three functions that compute observer-channel values. Any call to one
# of these in v37.3.1 OUTSIDE canonicalize_observer_channels() is a
# duplication-class violation.
RECOMPUTE_FUNCTIONS = [
    "burn_decay_multiplier_from_observer",
    "trauma_decay_exponent_from_observer",
    "refusal_probability_from_observer",
]

# Canonical attribute names that MUST exist on Agent and MUST be used
# wherever the recompute functions used to be called.
CANONICAL_ATTRS = [
    "canonical_burn_decay_mult",
    "canonical_trauma_decay_exp",
    "canonical_refusal_chance",
    "refusal_prob_ref_cost_0_1",
]


def _read_v37():
    return V37.read_text(encoding="utf-8")


def _extract_method_body(src, method_name):
    """Return the source of a method body in Agent class. Rough — matches
    from `def method_name(self` through the next top-level `def ` or class."""
    pattern = re.compile(
        rf"(    def {re.escape(method_name)}\(self.*?)(?=\n    def |\nclass |\Z)",
        re.DOTALL,
    )
    m = pattern.search(src)
    return m.group(1) if m else None


# ---------------------------------------------------------------------------
# Static checks: structure of v37.3.1
# ---------------------------------------------------------------------------

def test_canonicalize_method_exists():
    """Agent must have canonicalize_observer_channels method."""
    src = _read_v37()
    assert "def canonicalize_observer_channels(self)" in src, (
        "Agent.canonicalize_observer_channels not found. The canonical-channels"
        " fix (2026-10-04) requires this method. See docstring at top of this test."
    )


def test_agent_init_has_canonical_attrs():
    """Agent.__init__ must initialize all canonical attributes."""
    src = _read_v37()
    for attr in CANONICAL_ATTRS:
        assert f"self.{attr}" in src, (
            f"Agent.__init__ missing initialization of {attr}. "
            f"See test docstring; add in __init__ with a safe default."
        )


def test_no_recompute_outside_canonicalize():
    """The recompute functions must appear ONLY inside canonicalize_observer_channels
    (and in the module imports). Any other call-site is a duplication violation."""
    src = _read_v37()
    canonicalize_body = _extract_method_body(src, "canonicalize_observer_channels")
    assert canonicalize_body is not None, (
        "canonicalize_observer_channels body not extractable — test cannot verify."
    )

    for fn in RECOMPUTE_FUNCTIONS:
        # Remove occurrences inside canonicalize method body
        src_outside = src.replace(canonicalize_body, "")
        # Remove the import line
        src_outside = re.sub(rf"^\s*{fn},?\s*$", "", src_outside, flags=re.MULTILINE)
        # Find remaining calls — pattern "<fn>("
        hits = re.findall(rf"\b{fn}\s*\(", src_outside)
        assert not hits, (
            f"{fn}(...) called {len(hits)}x OUTSIDE canonicalize_observer_channels. "
            f"This resurrects the sim-vs-logger duplication bug class. "
            f"Replace with the appropriate canonical_<channel> attribute. "
            f"See test docstring, path 2."
        )


def test_step_loop_calls_canonicalize():
    """The sim's step loop must call agent.canonicalize_observer_channels() per step."""
    src = _read_v37()
    # Look for the pattern anywhere after the step-loop entry
    assert ".canonicalize_observer_channels()" in src, (
        "Step loop does not call canonicalize_observer_channels(). "
        "Without this, canonical attributes are never updated and the "
        "fix doesn't flow through. See v37.3.1 top of step loop (~L2222)."
    )


# ---------------------------------------------------------------------------
# Runtime check: short seed=0 sim, confirm no leak-suspect divergence
# ---------------------------------------------------------------------------

def _load_v37():
    sys.path.insert(0, str(V37.parent))
    spec = importlib.util.spec_from_file_location("v37_3_1_test", str(V37))
    mod = importlib.util.module_from_spec(spec)
    buf = io.StringIO()
    with redirect_stdout(buf):
        spec.loader.exec_module(mod)
    return mod


def _run_arm_silent(mod, all_crack_enabled, n_steps=100):
    buf = io.StringIO()
    with redirect_stdout(buf):
        return mod.run_simulation(
            seed=0,
            all_crack_enabled=all_crack_enabled,
            n_steps=n_steps,
            log_channels=True,
            render_plots=False,
        )


LEAK_FIELDS = [
    "burn_decay_multiplier",
    "trauma_decay_exponent",
    "D_caution",
    "refusal_prob_canonical",
    "refusal_prob_ref_cost_0_1",
]


def test_runtime_no_leak_at_seed_zero():
    """At seed=0 (no coherence in short window), hot and no_obs arms must
    produce IDENTICAL values on every observer-modulated field. Any
    divergence means a leak slipped through — the invariant failed before
    this test but we catch it here as a safety net."""
    mod = _load_v37()
    hot = _run_arm_silent(mod, all_crack_enabled=True)
    no_obs = _run_arm_silent(mod, all_crack_enabled=False)

    # Confirm no coherence in this short window (precondition for the test)
    hot_coherent = [s for s in hot["channel_snapshots"] if s.get("observer_coherent")]
    assert not hot_coherent, (
        f"Preconditon violated: hot arm declared coherence at seed=0 within "
        f"short window ({len(hot_coherent)} snapshots). Lower n_steps or "
        f"revise the test — the exact-zero invariant only applies pre-coherence."
    )

    # Build per-(agent, step) maps and diff
    h_map = {(s["agent_id"], s["step"]): s for s in hot["channel_snapshots"]}
    n_map = {(s["agent_id"], s["step"]): s for s in no_obs["channel_snapshots"]}
    common = sorted(set(h_map) & set(n_map))

    for key in common:
        aid, step = key
        for field in LEAK_FIELDS:
            if field not in h_map[key] or field not in n_map[key]:
                continue
            hv, nv = h_map[key][field], n_map[key][field]
            assert hv == nv, (
                f"LEAK at seed=0, step {step}, agent {aid}, field '{field}': "
                f"hot={hv!r} no_obs={nv!r}. Pre-coherence, both arms should "
                f"be identical on this field. See test docstring."
            )


if __name__ == "__main__":
    # Allow running directly: python test_logging_matches_sim_invariant.py
    test_canonicalize_method_exists()
    print("PASS test_canonicalize_method_exists")
    test_agent_init_has_canonical_attrs()
    print("PASS test_agent_init_has_canonical_attrs")
    test_no_recompute_outside_canonicalize()
    print("PASS test_no_recompute_outside_canonicalize")
    test_step_loop_calls_canonicalize()
    print("PASS test_step_loop_calls_canonicalize")
    test_runtime_no_leak_at_seed_zero()
    print("PASS test_runtime_no_leak_at_seed_zero")
    print("\nALL INVARIANT TESTS PASSED")
