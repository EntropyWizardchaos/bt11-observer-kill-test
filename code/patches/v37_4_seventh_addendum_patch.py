"""Patch v37.4 per seventh addendum (2026-10-08):

- Remove D_caution LEAK (behaviorally inert per dampening_firing_probe_2026-10-08).
- Add refusal_chance LEAK (confirmed behavioral channel).
- Add activation counter at the sacrifice decision site (not the write site).
- Reset counter per run_simulation call.
- Export n_leak_acted in results dict.

Pre-SHA (expected):  af2a4998feb8072ef3b3a58a8219b743eb284b92e046ebf5b71f1814be5cf493
Post-SHA: printed on completion.

Runs atomically. Verifies each anchor is unique before replace. Writes UTF-8.
"""
import hashlib
from pathlib import Path

SRC_PATH = Path(
    r"BT11_AI_LIFE_CYCLE_DIR"
    r"\Society\Code Versions\v37.4_structural_metacognition_stage_2.py"
)

EXPECTED_PRE_SHA = "e4f91cb2a77580535ba7fc3b6cbecdc000bfdec81b79dfbf1d3fba9b7b542f88"


def sha256_of(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def check_unique(src: str, anchor: str, label: str) -> None:
    count = src.count(anchor)
    if count != 1:
        raise AssertionError(
            f"Anchor {label!r} must appear exactly once; found {count}."
        )


# ----------------------------------------------------------------------
# Edit 1: Module-level activation counter near LEAK_TEST_MODE declaration
# ----------------------------------------------------------------------
E1_ANCHOR = """# Pre-reg: stage_1_prereg_fifth_addendum_2026-10-05.md section 5.3.
LEAK_TEST_MODE = False
"""

E1_REPLACEMENT = """# Pre-reg: stage_1_prereg_fifth_addendum_2026-10-05.md section 5.3.
# Seventh addendum (2026-10-08): LEAK relocated from D_caution to refusal_chance
# after dampening_firing_probe_2026-10-08.json showed D_caution behaviorally
# inert (0/43,500 events on seeds {20, 22, 33}). Activation counter at the
# sacrifice decision site; three-state outcome (PASS / FAIL / INVALID) with
# N_LEAK_ACTED_MIN = 3 per stage_1_prereg_seventh_addendum_2026-10-08.md section 4c.
LEAK_TEST_MODE = False
_LEAK_ACTIVATION_COUNT = 0
"""


# ----------------------------------------------------------------------
# Edit 2: Rename init attribute _test_leak_D_caution -> _test_leak_refusal_chance
# ----------------------------------------------------------------------
E2_ANCHOR = """        # v37.4 Stage 2 -- LEAK_TEST_MODE test-only pathway (bypasses canonical surface).
        self._test_leak_D_caution = None
"""

E2_REPLACEMENT = """        # v37.4 Stage 2 -- LEAK_TEST_MODE test-only pathway (bypasses canonical surface).
        # Seventh addendum (2026-10-08): relocated from D_caution to refusal_chance.
        # Read site: sacrifice gate (attempt_sacrifice_with_choice). Non-canonical.
        self._test_leak_refusal_chance = None
"""


# ----------------------------------------------------------------------
# Edit 3: Replace step_observer write (D_caution -> refusal_chance)
# ----------------------------------------------------------------------
E3_ANCHOR = """            # v37.4 Stage 2 positive-control pathway (Gate 1 LEAK_TEST_MODE).
            if LEAK_TEST_MODE:
                self._test_leak_D_caution = D_MAX - collapse_L * D_CAUTION_SCALE * 2.0
"""

E3_REPLACEMENT = """            # Seventh addendum (2026-10-08): LEAK on refusal_chance, gated on
            # observer coherence (observer->world pathway, not unconditional bypass).
            # Writes non-canonical attribute; sacrifice gate reads it with counter.
            if LEAK_TEST_MODE:
                self._test_leak_refusal_chance = 0.95
"""


# ----------------------------------------------------------------------
# Edit 4: Remove D_caution LEAK read in update_dimensional_state
# ----------------------------------------------------------------------
E4_ANCHOR = """        effective_caution = self.effective_D_caution()
        # v37.4 Stage 2 positive-control pathway (Gate 1 LEAK_TEST_MODE).
        if LEAK_TEST_MODE and self._test_leak_D_caution is not None:
            if effective_caution is None:
                effective_caution = self._test_leak_D_caution
            else:
                effective_caution = min(effective_caution, self._test_leak_D_caution)
"""

E4_REPLACEMENT = """        effective_caution = self.effective_D_caution()
        # Seventh addendum (2026-10-08): D_caution LEAK removed. The channel is
        # behaviorally inert in current regime (dampening_firing_probe_2026-10-08:
        # 0 events across 43,500 agent-step tuples; max D_eff ~5 vs threshold ~48).
        # LEAK moved to refusal_chance; read site is sacrifice gate.
"""


# ----------------------------------------------------------------------
# Edit 5: Insert new LEAK read + activation counter at sacrifice gate
# ----------------------------------------------------------------------
E5_ANCHOR = """        # 2026-10-04: read canonical_refusal_chance (stored by
        # canonicalize_observer_channels at top of step). Single gate, one place.
        refusal_chance = self.canonical_refusal_chance

        if random.random() < refusal_chance:
"""

E5_REPLACEMENT = """        # 2026-10-04: read canonical_refusal_chance (stored by
        # canonicalize_observer_channels at top of step). Single gate, one place.
        refusal_chance = self.canonical_refusal_chance

        # Seventh addendum (2026-10-08) section 4b/4c: LEAK read at the sacrifice
        # decision site. Activation counter increments HERE (not at the write
        # site) so Gate 1 Exercise 1 can prove the leak acted on the detection
        # path before trusting any PASS/FAIL verdict. INVALID is the honest
        # third state when N_leak_acted < N_LEAK_ACTED_MIN=3.
        if LEAK_TEST_MODE and getattr(self, '_test_leak_refusal_chance', None) is not None:
            refusal_chance = max(refusal_chance, self._test_leak_refusal_chance)
            global _LEAK_ACTIVATION_COUNT
            _LEAK_ACTIVATION_COUNT += 1

        if random.random() < refusal_chance:
"""


# ----------------------------------------------------------------------
# Edit 6: Reset counter at start of run_simulation
# ----------------------------------------------------------------------
E6_ANCHOR = """    channel_snapshots = []
    memoir_events = []
    formation_events = []
    _n_steps = n_steps if n_steps is not None else TOTAL_STEPS
"""

E6_REPLACEMENT = """    channel_snapshots = []
    memoir_events = []
    formation_events = []
    _n_steps = n_steps if n_steps is not None else TOTAL_STEPS

    # Seventh addendum (2026-10-08): reset LEAK activation counter per run so
    # Gate 1 Exercise 1 counts activations from a clean baseline. Harmless when
    # LEAK_TEST_MODE is False (counter stays zero).
    global _LEAK_ACTIVATION_COUNT
    _LEAK_ACTIVATION_COUNT = 0
"""


# ----------------------------------------------------------------------
# Edit 7: Export n_leak_acted in results dict
# ----------------------------------------------------------------------
E7_ANCHOR = """        'memoir_events': memoir_events,
        'formation_events': formation_events,
    }
"""

E7_REPLACEMENT = """        'memoir_events': memoir_events,
        'formation_events': formation_events,
        # Seventh addendum (2026-10-08): LEAK activation count for Gate 1 Exercise 1.
        # Zero when LEAK_TEST_MODE is False (production runs). Must be >= 3 for a
        # PASS/FAIL verdict; otherwise verdict is INVALID per section 4c.
        'n_leak_acted': _LEAK_ACTIVATION_COUNT,
    }
"""


EDITS = [
    ("E1 module counter", E1_ANCHOR, E1_REPLACEMENT),
    ("E2 init rename", E2_ANCHOR, E2_REPLACEMENT),
    ("E3 step_observer write", E3_ANCHOR, E3_REPLACEMENT),
    ("E4 remove update_dimensional_state read", E4_ANCHOR, E4_REPLACEMENT),
    ("E5 sacrifice gate read + counter", E5_ANCHOR, E5_REPLACEMENT),
    ("E6 run_simulation counter reset", E6_ANCHOR, E6_REPLACEMENT),
    ("E7 results dict export", E7_ANCHOR, E7_REPLACEMENT),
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

    if "_test_leak_D_caution" in src:
        raise AssertionError("Residual _test_leak_D_caution reference after patch.")
    if src.count("_test_leak_refusal_chance") < 3:
        raise AssertionError(
            "Expected at least 3 _test_leak_refusal_chance references (init + write + read)."
        )
    if "_LEAK_ACTIVATION_COUNT" not in src:
        raise AssertionError("Activation counter missing after patch.")
    if "'n_leak_acted'" not in src:
        raise AssertionError("Results dict export missing after patch.")

    SRC_PATH.write_text(src, encoding="utf-8")
    post_sha = sha256_of(src)
    print(f"post_sha:   {post_sha}")
    print("patch applied successfully.")


if __name__ == "__main__":
    main()
