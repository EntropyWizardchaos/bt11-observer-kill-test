"""Patch v37.4 per eighth addendum (2026-10-09):

- Remove refusal_chance LEAK (MARGINAL per per_channel_activation_audit_2026-10-08:
  ~6 activations/seed, near N_LEAK_ACTED_MIN=3; Gate 1 Exercise 1 would likely
  come back INVALID).
- Add burn_decay LEAK (HIGH channel: 2500 activations/seed; clears floor by three
  orders of magnitude).
- Keep activation counter at the DECISION site (now get_burn_decay, not sacrifice
  gate) per seventh-addendum section 4c discipline.
- Reset counter per run_simulation call (unchanged).
- Export n_leak_acted in results dict (unchanged).

Pre-SHA (expected, Python-text LF-normalized):
  1baa373d528834b4321bc2003c2fab4650ee0bc4d8d90fda120fe1aac63581e5
Pre-SHA (raw bytes, CRLF on disk; what a Robinson reviewer's handoff reported):
  fac80b8a1211dd03818d75ac38499a64d22a9d1bd6c4e93a5801b6ce7508d197
Post-SHA: printed on completion (both conventions).

Note on convention: this script follows the seventh-addendum template convention
(read_text normalizes CRLF->LF in memory; sha256 is on that LF text). The raw-
bytes SHA that sha256sum / a Robinson reviewer's handoff reports is different because the file
on disk still has CRLF line endings on Windows. Both describe the same file state.

Runs atomically. Verifies each anchor is unique before replace. Writes UTF-8.
"""
import hashlib
from pathlib import Path

SRC_PATH = Path(
    r"BT11_AI_LIFE_CYCLE_DIR"
    r"\Society\Code Versions\v37.4_structural_metacognition_stage_2.py"
)

# Python-text SHA (LF-normalized, matches template convention). The raw-bytes
# equivalent reported by sha256sum / a Robinson reviewer's handoff is fac80b8a1211dd03...
EXPECTED_PRE_SHA = "1baa373d528834b4321bc2003c2fab4650ee0bc4d8d90fda120fe1aac63581e5"


def sha256_of(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def check_unique(src: str, anchor: str, label: str) -> None:
    count = src.count(anchor)
    if count != 1:
        raise AssertionError(
            f"Anchor {label!r} must appear exactly once; found {count}."
        )


# ----------------------------------------------------------------------
# Edit 1: Module-level comment update (append eighth-addendum note)
# ----------------------------------------------------------------------
E1_ANCHOR = """# Pre-reg: stage_1_prereg_fifth_addendum_2026-10-05.md section 5.3.
# Seventh addendum (2026-10-08): LEAK relocated from D_caution to refusal_chance
# after dampening_firing_probe_2026-10-08.json showed D_caution behaviorally
# inert (0/43,500 events on seeds {20, 22, 33}). Activation counter at the
# sacrifice decision site; three-state outcome (PASS / FAIL / INVALID) with
# N_LEAK_ACTED_MIN = 3 per stage_1_prereg_seventh_addendum_2026-10-08.md section 4c.
LEAK_TEST_MODE = False
_LEAK_ACTIVATION_COUNT = 0
"""

E1_REPLACEMENT = """# Pre-reg: stage_1_prereg_fifth_addendum_2026-10-05.md section 5.3.
# Seventh addendum (2026-10-08): LEAK relocated from D_caution to refusal_chance
# after dampening_firing_probe_2026-10-08.json showed D_caution behaviorally
# inert (0/43,500 events on seeds {20, 22, 33}). Activation counter at the
# sacrifice decision site; three-state outcome (PASS / FAIL / INVALID) with
# N_LEAK_ACTED_MIN = 3 per stage_1_prereg_seventh_addendum_2026-10-08.md section 4c.
# Eighth addendum (2026-10-09): LEAK relocated AGAIN from refusal_chance to
# burn_decay after per_channel_activation_audit_2026-10-08.json showed refusal
# MARGINAL (~6 activations/seed, near N_LEAK_ACTED_MIN=3). burn_decay HIGH
# (2500/seed; clears floor by three orders of magnitude). Read site moved from
# sacrifice gate to get_burn_decay; counter stays at the decision site.
LEAK_TEST_MODE = False
_LEAK_ACTIVATION_COUNT = 0
"""


# ----------------------------------------------------------------------
# Edit 2: Rename init attribute refusal_chance -> burn_decay_mult
# ----------------------------------------------------------------------
E2_ANCHOR = """        # v37.4 Stage 2 -- LEAK_TEST_MODE test-only pathway (bypasses canonical surface).
        # Seventh addendum (2026-10-08): relocated from D_caution to refusal_chance.
        # Read site: sacrifice gate (attempt_sacrifice_with_choice). Non-canonical.
        self._test_leak_refusal_chance = None
"""

E2_REPLACEMENT = """        # v37.4 Stage 2 -- LEAK_TEST_MODE test-only pathway (bypasses canonical surface).
        # Eighth addendum (2026-10-09): relocated from refusal_chance to burn_decay
        # after per_channel_activation_audit_2026-10-08.json showed refusal MARGINAL
        # (~6 activations/seed; near N_LEAK_ACTED_MIN=3 so Gate 1 Exercise 1 would
        # likely come back INVALID). burn_decay is HIGH (2500 activations/seed;
        # clears the floor by three orders of magnitude). Read site: get_burn_decay.
        self._test_leak_burn_decay_mult = None
"""


# ----------------------------------------------------------------------
# Edit 3: Replace step_observer write (refusal_chance -> burn_decay_mult)
# ----------------------------------------------------------------------
E3_ANCHOR = """            # Seventh addendum (2026-10-08): LEAK on refusal_chance, gated on
            # observer coherence (observer->world pathway, not unconditional bypass).
            # Writes non-canonical attribute; sacrifice gate reads it with counter.
            if LEAK_TEST_MODE:
                self._test_leak_refusal_chance = 0.95
"""

E3_REPLACEMENT = """            # Eighth addendum (2026-10-09): LEAK on burn_decay, gated on observer
            # coherence (observer->world pathway, not unconditional bypass). Writes
            # non-canonical attribute; get_burn_decay reads it with counter. 0.5
            # multiplier halves burn decay when LEAK fires -- strong forcing for
            # clearly resolvable divergence in burn_integral.
            if LEAK_TEST_MODE:
                self._test_leak_burn_decay_mult = 0.5
"""


# ----------------------------------------------------------------------
# Edit 4: Remove LEAK read + counter from sacrifice gate (restore clean gate)
# ----------------------------------------------------------------------
E4_ANCHOR = """        # 2026-10-04: read canonical_refusal_chance (stored by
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

E4_REPLACEMENT = """        # 2026-10-04: read canonical_refusal_chance (stored by
        # canonicalize_observer_channels at top of step). Single gate, one place.
        refusal_chance = self.canonical_refusal_chance

        # Eighth addendum (2026-10-09): LEAK read removed from sacrifice gate.
        # refusal_chance was MARGINAL (~6 activations/seed per
        # per_channel_activation_audit_2026-10-08.json), near N_LEAK_ACTED_MIN=3;
        # Gate 1 Exercise 1 would likely come back INVALID. LEAK moved to
        # get_burn_decay (HIGH channel, 2500 activations/seed).

        if random.random() < refusal_chance:
"""


# ----------------------------------------------------------------------
# Edit 5: Add LEAK read + counter inside get_burn_decay
# ----------------------------------------------------------------------
E5_ANCHOR = '''    def get_burn_decay(self, has_warm_mentor):
        """v37.3 Channel 1: observer-modulated burn-decay multiplier.

        Replaces v37.2's `if self.cracked:` branch in update_burn_rate.
        Coherent observers slow decay slightly when predicting a longer
        recovery; otherwise base ADULT_BURN_DECAY (with mentor variant)
        applies unchanged.

        2026-10-04: reads canonical_burn_decay_mult (stored by
        canonicalize_observer_channels) instead of recomputing.
        """
        base = ADULT_BURN_DECAY_WITH_MENTOR if has_warm_mentor else ADULT_BURN_DECAY
        multiplier = self.canonical_burn_decay_mult
        return base * multiplier
'''

E5_REPLACEMENT = '''    def get_burn_decay(self, has_warm_mentor):
        """v37.3 Channel 1: observer-modulated burn-decay multiplier.

        Replaces v37.2's `if self.cracked:` branch in update_burn_rate.
        Coherent observers slow decay slightly when predicting a longer
        recovery; otherwise base ADULT_BURN_DECAY (with mentor variant)
        applies unchanged.

        2026-10-04: reads canonical_burn_decay_mult (stored by
        canonicalize_observer_channels) instead of recomputing.

        Eighth addendum (2026-10-09): LEAK read + activation counter here
        after per_channel_activation_audit established burn_decay as the only
        HIGH-activation canonical channel (2500/seed). Counter increments at
        this decision site (not the write site) per seventh-addendum section
        4c discipline.
        """
        base = ADULT_BURN_DECAY_WITH_MENTOR if has_warm_mentor else ADULT_BURN_DECAY
        multiplier = self.canonical_burn_decay_mult

        # Eighth addendum (2026-10-09) section 4b/4c: LEAK read at the burn_decay
        # decision site. Activation counter increments HERE so Gate 1 Exercise 1
        # can prove the leak acted on the burn-decay pathway before trusting any
        # PASS/FAIL verdict. INVALID is the honest third state when
        # N_leak_acted < N_LEAK_ACTED_MIN=3.
        if LEAK_TEST_MODE and getattr(self, '_test_leak_burn_decay_mult', None) is not None:
            multiplier = min(multiplier, self._test_leak_burn_decay_mult)
            global _LEAK_ACTIVATION_COUNT
            _LEAK_ACTIVATION_COUNT += 1

        return base * multiplier
'''


EDITS = [
    ("E1 module comment update", E1_ANCHOR, E1_REPLACEMENT),
    ("E2 init rename refusal->burn_decay_mult", E2_ANCHOR, E2_REPLACEMENT),
    ("E3 step_observer write", E3_ANCHOR, E3_REPLACEMENT),
    ("E4 remove sacrifice gate LEAK read", E4_ANCHOR, E4_REPLACEMENT),
    ("E5 add get_burn_decay LEAK read + counter", E5_ANCHOR, E5_REPLACEMENT),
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
    if "_test_leak_refusal_chance" in src:
        raise AssertionError("Residual _test_leak_refusal_chance reference after patch.")
    if src.count("_test_leak_burn_decay_mult") < 3:
        raise AssertionError(
            "Expected at least 3 _test_leak_burn_decay_mult references (init + write + read)."
        )
    if "_LEAK_ACTIVATION_COUNT" not in src:
        raise AssertionError("Activation counter missing after patch.")
    if "'n_leak_acted'" not in src:
        raise AssertionError("Results dict export missing after patch.")
    # Confirm the counter is in get_burn_decay now (search for its proximity to
    # the burn_decay_mult check -- loose check, just verifies the new branch landed).
    if "min(multiplier, self._test_leak_burn_decay_mult)" not in src:
        raise AssertionError(
            "LEAK read branch in get_burn_decay missing after patch."
        )
    # Confirm the sacrifice gate no longer has the LEAK read.
    if "refusal_chance = max(refusal_chance, self._test_leak" in src:
        raise AssertionError(
            "Sacrifice gate LEAK read still present after patch."
        )

    SRC_PATH.write_text(src, encoding="utf-8")
    post_sha = sha256_of(src)
    print(f"post_sha:   {post_sha}")
    print("patch applied successfully.")


if __name__ == "__main__":
    main()
