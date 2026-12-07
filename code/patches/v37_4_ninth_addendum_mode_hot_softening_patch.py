"""Patch v37.4 per 5.5 cycle-6 catch 1 / Task E (2026-10-09):

- Soften MODE_HOT invariant from AssertionError → warn + flag.
  Seed 25 diagnosis confirmed it is a legitimate no-observer trajectory
  (0 formation events, 0 observer_exists:True across 14,500 snapshots,
  final_pop=6 deterministic). The invariant was too strict.
- Add hot_observer_never_formed to results dict for Phase 5 ratification
  stratification (STRICT bucket).
- Add hook-integrity assertion at top of run_simulation that catches the
  actual config bug the original invariant was meant to prevent: arm_mode='hot'
  with all_crack_enabled!=True. Fires BEFORE simulation work, not after
  3000 steps.

Pre-SHA (expected, Python-text LF-normalized):
  (computed at run-time from current state; printed first)

Post-SHA: printed on completion (both conventions).

Runs atomically. Verifies each anchor is unique before replace. Writes UTF-8.
"""
import hashlib
from pathlib import Path

SRC_PATH = Path(
    r"BT11_AI_LIFE_CYCLE_DIR"
    r"\Society\Code Versions\v37.4_structural_metacognition_stage_2.py"
)

# Pre-SHA for the state AFTER eighth-addendum patch landed (burn_decay LEAK).
EXPECTED_PRE_SHA = "db391d54d687e9141dab6d2d75a9024ecb5361c463f03020e86c6f30f6cac823"


def sha256_of(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def check_unique(src: str, anchor: str, label: str) -> None:
    count = src.count(anchor)
    if count != 1:
        raise AssertionError(
            f"Anchor {label!r} must appear exactly once; found {count}."
        )


# ----------------------------------------------------------------------
# Edit 1: Hook-integrity assertion at top of run_simulation
# (replaces symptom-level outcome check with cause-level config check)
# ----------------------------------------------------------------------
E1_ANCHOR = """    # Seventh addendum (2026-10-08): reset LEAK activation counter per run so
    # Gate 1 Exercise 1 counts activations from a clean baseline. Harmless when
    # LEAK_TEST_MODE is False (counter stays zero).
    global _LEAK_ACTIVATION_COUNT
    _LEAK_ACTIVATION_COUNT = 0

    print("=" * 80)
"""

E1_REPLACEMENT = """    # Seventh addendum (2026-10-08): reset LEAK activation counter per run so
    # Gate 1 Exercise 1 counts activations from a clean baseline. Harmless when
    # LEAK_TEST_MODE is False (counter stays zero).
    global _LEAK_ACTIVATION_COUNT
    _LEAK_ACTIVATION_COUNT = 0

    # Ninth addendum / 5.5 cycle 6 (2026-10-09): hook-integrity check replaces
    # the symptom-level MODE_HOT invariant that fired on legitimate no-observer
    # seeds (e.g. seed 25 — 0 formation events across 3000 steps). This
    # cause-level check catches the actual config bug the original invariant
    # was meant to catch: arm_mode='hot' passed with all_crack_enabled != True
    # (observer pathway not actually enabled). Fires here BEFORE any simulation
    # work, not after 3000 steps of wasted compute.
    if arm_mode == 'hot':
        assert all_crack_enabled is True, (
            f"MODE_HOT requires all_crack_enabled=True. "
            f"Got arm_mode='hot' with all_crack_enabled={all_crack_enabled!r}. "
            f"The observer pathway cannot be exercised without crack enabled."
        )

    print("=" * 80)
"""


# ----------------------------------------------------------------------
# Edit 2: Soften MODE_HOT invariant AssertionError -> warn + flag
# ----------------------------------------------------------------------
E2_ANCHOR = """    # v37.4 Stage 2 integration -- MODE_HOT inverse assertion + coherence_declaration.
    # Pre-reg: fifth addendum section 7, design doc section 4.
    if arm_mode == 'hot':
        # v37.4 Stage 2: check channel_snapshots observer_exists (populated whenever
        # log_channels=True) rather than formation_events (requires log_formation=True).
        _ever_formed = any(s.get('observer_exists', False) for s in channel_snapshots) if channel_snapshots else bool(formation_events)
        if not _ever_formed:
            raise AssertionError(
                f"MODE_HOT invariant failed on seed {seed}: no observer ever formed. "
                f"Arm did not exercise the observer pathway."
            )
"""

E2_REPLACEMENT = """    # v37.4 Stage 2 integration -- MODE_HOT inverse assertion + coherence_declaration.
    # Pre-reg: fifth addendum section 7, design doc section 4.
    # Ninth addendum / 5.5 cycle 6 (2026-10-09): softened from AssertionError to
    # warn + flag. Seed 25 proved the original invariant too strict -- a legitimate
    # no-observer trajectory (no formation events, no observer_exists:True across
    # 14,500 snapshots on seed 25 diagnosis) is a valid Phase 1 outcome, not a bug.
    # Config-level bug catching moved to hook-integrity assertion at top of
    # run_simulation (arm_mode='hot' requires all_crack_enabled=True). This
    # outcome-level check now sets a flag so Phase 5 ratification treats these
    # seeds appropriately (STRICT bucket: zero coherent agent-steps -> hot MUST
    # equal no_obs within TOLERANCE_FP for canonical surface completeness).
    _hot_observer_never_formed = False
    if arm_mode == 'hot':
        # v37.4 Stage 2: check channel_snapshots observer_exists (populated whenever
        # log_channels=True) rather than formation_events (requires log_formation=True).
        _ever_formed = any(s.get('observer_exists', False) for s in channel_snapshots) if channel_snapshots else bool(formation_events)
        _hot_observer_never_formed = not _ever_formed
        if _hot_observer_never_formed:
            print(f"[warn] MODE_HOT seed {seed}: no observer ever formed. "
                  f"Counting as non-coherent-declared. Equivalent to no_obs trajectory.",
                  flush=True)
"""


# ----------------------------------------------------------------------
# Edit 3: Add 'hot_observer_never_formed' to _results dict
# ----------------------------------------------------------------------
E3_ANCHOR = """        'formation_events': formation_events,
        # Seventh addendum (2026-10-08): LEAK activation count for Gate 1 Exercise 1.
"""

E3_REPLACEMENT = """        'formation_events': formation_events,
        # Ninth addendum / 5.5 cycle 6 (2026-10-09): flag for Phase 5 ratification
        # stratification. True when MODE_HOT was requested but no observer formed
        # anywhere during the run (legitimate no-observer trajectory, e.g. seed 25).
        # Phase 5 puts these seeds in STRICT (a) bucket: zero coherent agent-steps
        # -> hot MUST equal no_obs within TOLERANCE_FP (canonical surface complete
        # check). False for all other arm_modes and for 'hot' when observer formed.
        'hot_observer_never_formed': _hot_observer_never_formed,
        # Seventh addendum (2026-10-08): LEAK activation count for Gate 1 Exercise 1.
"""


EDITS = [
    ("E1 hook-integrity assertion (cause-level)", E1_ANCHOR, E1_REPLACEMENT),
    ("E2 soften MODE_HOT invariant (symptom-level -> warn)", E2_ANCHOR, E2_REPLACEMENT),
    ("E3 results dict adds hot_observer_never_formed flag", E3_ANCHOR, E3_REPLACEMENT),
]


def main() -> None:
    src = SRC_PATH.read_text(encoding="utf-8")
    pre_sha = sha256_of(src)
    print(f"pre_sha:    {pre_sha}")
    if pre_sha != EXPECTED_PRE_SHA:
        raise AssertionError(
            f"Pre-SHA mismatch: expected {EXPECTED_PRE_SHA} got {pre_sha}"
        )

    for label, anchor, replacement in EDITS:
        check_unique(src, anchor, label)

    for label, anchor, replacement in EDITS:
        src = src.replace(anchor, replacement, 1)
        print(f"  applied: {label}")

    # Post-flight sanity assertions
    if "_hot_observer_never_formed" not in src:
        raise AssertionError("hot_observer_never_formed flag missing after patch.")
    if "raise AssertionError(\n                f\"MODE_HOT invariant failed on seed" in src:
        raise AssertionError("Old MODE_HOT AssertionError still present after patch.")
    if "MODE_HOT requires all_crack_enabled=True" not in src:
        raise AssertionError("Hook-integrity assertion missing after patch.")
    if src.count("'hot_observer_never_formed'") < 1:
        raise AssertionError(
            "Results dict missing hot_observer_never_formed export."
        )

    SRC_PATH.write_text(src, encoding="utf-8")
    post_sha = sha256_of(src)
    print(f"post_sha:   {post_sha}")
    print("patch applied successfully.")


if __name__ == "__main__":
    main()
