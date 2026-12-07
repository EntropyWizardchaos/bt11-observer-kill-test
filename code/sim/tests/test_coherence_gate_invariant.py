"""
test_coherence_gate_invariant.py — Joint constraint between COHERENCE_THRESHOLD
and MIN_COHERENT_STEPS.

Added 2026-07-14 per Salazaar's kill-cut on the sweep pre-registration.
Sweep v2 (in Seeds/The Crack/) calibrates τ against a discrimination pool
that excludes observers with steps_since_formation < MIN_COHERENT_STEPS,
because the compound coherence gate operationally prevents them from ever
being declared coherent regardless of variance.

The joint constraint: τ is valid ONLY WHILE MIN_COHERENT_STEPS is at least
the value that was used at calibration. Any future amendment that lowers
MIN_COHERENT_STEPS silently invalidates τ. This test fires in that case,
forcing the amendment to (a) explicitly re-run the sweep at the new MCS,
and (b) update both constants together.

If this test fails you have two paths:
  1. If you intentionally lowered MCS, re-run the sweep script at
     Seeds/The Crack/coherence_threshold_sweep.py and update
     COHERENCE_THRESHOLD to whatever τ passes at the new MCS.
     Then update MCS_CALIBRATION_VALUE below to match.
  2. If you didn't mean to lower MCS, restore it to the calibration value.
"""

import pytest

from observer import (
    Observer,
    COHERENCE_THRESHOLD,
    MIN_COHERENT_STEPS,
    KAPPA,
    EMA_ALPHA,
    is_coherent,
    check_coherence_gate,
)


# MCS value at which the current COHERENCE_THRESHOLD was calibrated.
# See Seeds/The Crack/coherence_threshold_sweep_pre_registration_v2.md.
# Bump this AND re-run the sweep AND update COHERENCE_THRESHOLD together —
# never separately.
MCS_CALIBRATION_VALUE = 50

# KAPPA/EMA_ALPHA regime at which the current threshold was calibrated.
# If these move, transient dynamics change and τ may need re-derivation.
KAPPA_CALIBRATION_VALUE = 0.10
EMA_ALPHA_CALIBRATION_VALUE = 0.9


# ---------------------------------------------------------------------------
# Joint constraint invariants
# ---------------------------------------------------------------------------

def test_mcs_meets_calibration_value():
    """MIN_COHERENT_STEPS must be >= the value at τ's calibration.

    Lowering MCS without re-running the sweep silently invalidates
    COHERENCE_THRESHOLD. See docstring at top of this file for the
    two-path repair.
    """
    assert MIN_COHERENT_STEPS >= MCS_CALIBRATION_VALUE, (
        f"MIN_COHERENT_STEPS = {MIN_COHERENT_STEPS} is below the "
        f"calibration value ({MCS_CALIBRATION_VALUE}) used to derive "
        f"COHERENCE_THRESHOLD = {COHERENCE_THRESHOLD}. "
        f"See Seeds/The Crack/coherence_threshold_sweep_pre_registration_v2.md "
        f"and either re-run the sweep at the new MCS or restore MCS."
    )


def test_kappa_matches_calibration_regime():
    """KAPPA is the level-anchored pull strength. Changing it changes the
    Observer's transient time constant, which shifts the variance
    distribution that τ was calibrated against.
    """
    assert KAPPA == KAPPA_CALIBRATION_VALUE, (
        f"KAPPA = {KAPPA} differs from calibration value "
        f"{KAPPA_CALIBRATION_VALUE}. τ may need re-derivation. "
        f"See sweep pre-registration v2."
    )


def test_ema_alpha_matches_calibration_regime():
    """EMA_ALPHA controls the leaky-EMA retention on predictions. Changing
    it shifts steady-state variance floor and transient decay rate.
    """
    assert EMA_ALPHA == EMA_ALPHA_CALIBRATION_VALUE, (
        f"EMA_ALPHA = {EMA_ALPHA} differs from calibration value "
        f"{EMA_ALPHA_CALIBRATION_VALUE}. τ may need re-derivation. "
        f"See sweep pre-registration v2."
    )


# ---------------------------------------------------------------------------
# Interface correctness
# ---------------------------------------------------------------------------

def test_is_coherent_reads_sticky_state():
    """is_coherent(observer) returns the observer.coherent field."""
    o = Observer()
    assert is_coherent(o) is False
    o.coherent = True
    assert is_coherent(o) is True


def test_check_coherence_gate_false_when_not_formed():
    """The compound gate is undefined for un-formed observers."""
    o = Observer()
    assert o.exists is False
    assert check_coherence_gate(o, t=100) is False


def test_check_coherence_gate_needs_both_conditions():
    """Compound gate is variance < τ AND ssf > MCS. Neither alone suffices."""
    o = Observer()
    o.exists = True
    o.formation_step = 0

    # Only variance passes, ssf too small
    o.prediction_variance = COHERENCE_THRESHOLD / 2
    assert check_coherence_gate(o, t=MIN_COHERENT_STEPS) is False  # ssf == MCS, not >

    # Only ssf passes, variance too high
    o.prediction_variance = COHERENCE_THRESHOLD * 2
    assert check_coherence_gate(o, t=MIN_COHERENT_STEPS + 10) is False

    # Both pass
    o.prediction_variance = COHERENCE_THRESHOLD / 2
    assert check_coherence_gate(o, t=MIN_COHERENT_STEPS + 10) is True


def test_check_coherence_gate_uses_strict_ssf():
    """Existing gate at maybe_promote_to_coherent uses `>` on MCS.
    check_coherence_gate must match to preserve promotion semantics.
    """
    o = Observer()
    o.exists = True
    o.formation_step = 0
    o.prediction_variance = COHERENCE_THRESHOLD / 2
    # exactly at MCS is NOT sufficient (matches existing behavior)
    assert check_coherence_gate(o, t=MIN_COHERENT_STEPS) is False
    # one step past MCS is sufficient
    assert check_coherence_gate(o, t=MIN_COHERENT_STEPS + 1) is True


# ---------------------------------------------------------------------------
# Bypass-source scan
# ---------------------------------------------------------------------------

# Active production consumers of observer.py. Any file that imports from
# observer and participates in the live simulation belongs here. Legacy
# versions (< v37.3) are frozen history and out of scope.
#
# v37.3 stays in the list even though it's frozen at Sal cosig (2026-07-14) —
# the scan enforces that the frozen version never gains a bypass.
# v37.3.1 is the active consumer post-2026-07-18 arm-harness refactor.
#
# If you add a new active consumer (v39, v40, ...) add it here.
PRODUCTION_CONSUMERS = [
    "v37.3_structural_metacognition.py",
    "v37.3.1_structural_metacognition_arm_harness.py",
]


def test_no_direct_prediction_variance_reads_in_production_consumers():
    """Compound gate must be consulted via is_coherent() / check_coherence_gate(),
    never via raw `.prediction_variance` reads.

    Reading .prediction_variance in isolation bypasses the joint constraint
    with MIN_COHERENT_STEPS — the compound-gate refactor (2026-07-14, per
    Salazaar's kill-cut) exists specifically to make that bypass
    architecturally impossible.

    Fix if this fires: replace the raw variance read with is_coherent(observer)
    for the sticky-state check, or check_coherence_gate(observer, t) for the
    time-aware compound gate. If a legitimate non-gate use surfaces (e.g., a
    telemetry dump), extend PRODUCTION_CONSUMERS or move the read into
    observer.py and expose it via a named accessor.
    """
    import os

    here = os.path.dirname(os.path.abspath(__file__))
    code_versions_dir = os.path.dirname(here)

    offenders = []
    for filename in PRODUCTION_CONSUMERS:
        filepath = os.path.join(code_versions_dir, filename)
        assert os.path.exists(filepath), (
            f"PRODUCTION_CONSUMERS lists {filename} but the file is missing "
            f"at {filepath}. Update the list."
        )
        with open(filepath, "r", encoding="utf-8") as fh:
            for lineno, line in enumerate(fh, start=1):
                if ".prediction_variance" in line:
                    offenders.append(f"{filename}:{lineno}: {line.rstrip()}")

    assert not offenders, (
        "Direct .prediction_variance reads found in production consumer(s) — "
        "bypass risk on the compound coherence gate. Use is_coherent() or "
        "check_coherence_gate() instead.\n\n"
        + "\n".join(offenders)
    )
