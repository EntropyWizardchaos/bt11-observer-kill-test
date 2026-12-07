"""v37.4 Stage 2 integration patch (v2 — UTF-8 encoding fix for em-dashes).

Applies all 10 integration edits to v37.4_structural_metacognition_stage_2.py
in a single atomic file-write pass.

Pre-integration SHA (v37.4 == v37.3.1): 9b57fea26d26f5b7e5f64e20ef0943379ada5cb4ed011ee4b33976c239b66efa
"""
from __future__ import annotations
import hashlib
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

V37_4 = Path(
    r"CODE_VERSIONS_DIR\v37.4_structural_metacognition_stage_2.py"
)

PRE_INT_SHA_EXPECTED = "9b57fea26d26f5b7e5f64e20ef0943379ada5cb4ed011ee4b33976c239b66efa"


def _check_pre_sha():
    actual = hashlib.sha256(V37_4.read_bytes()).hexdigest()
    if actual != PRE_INT_SHA_EXPECTED:
        print(f"PRE-SHA MISMATCH: expected {PRE_INT_SHA_EXPECTED}, got {actual}", flush=True)
        sys.exit(1)
    print(f"Pre-integration SHA verified: {actual[:16]}...", flush=True)


def _apply(src, label, old, new):
    if old not in src:
        print(f"EDIT FAILED [{label}]: anchor text not found. Halting.", flush=True)
        print(f"  Anchor begins: {old[:80]!r}", flush=True)
        sys.exit(1)
    n = src.count(old)
    if n > 1:
        print(f"EDIT FAILED [{label}]: anchor matches {n} times. Halting.", flush=True)
        sys.exit(1)
    print(f"  Edit [{label}]: anchor unique, applying.", flush=True)
    return src.replace(old, new)


def main():
    _check_pre_sha()
    # Explicit UTF-8 for em-dash safety.
    src = V37_4.read_text(encoding="utf-8")
    print(f"Loaded v37.4 ({len(src)} chars UTF-8). Applying 10 edits.\n", flush=True)

    # EDIT 1/10 — LEAK_TEST_MODE constant
    src = _apply(src, "1/10 LEAK_TEST_MODE",
        old="SACRIFICE_COOLDOWN = 100\nSACRIFICE_REFUSAL_CHANCE = 0.10\n",
        new=(
            "SACRIFICE_COOLDOWN = 100\n"
            "SACRIFICE_REFUSAL_CHANCE = 0.10\n"
            "\n"
            "# -- v37.4 Stage 2 integration (2026-10-08) --\n"
            "# LEAK_TEST_MODE: positive-control flag for Gate 1 sanity gate.\n"
            "# When True, Agent.step_observer writes a test-only non-canonical attribute\n"
            "# that update_dimensional_state reads to apply extra D_caution dampening.\n"
            "# Pre-reg: stage_1_prereg_fifth_addendum_2026-10-05.md section 5.3.\n"
            "LEAK_TEST_MODE = False\n"
        )
    )

    # EDIT 2/10 — rename at init + _test_leak_D_caution
    src = _apply(src, "2/10 init rename + _test_leak_D_caution",
        old=(
            "        self.observer_D_caution = None\n"
            "        self.D_collapse_count = 0      # how many times C dropped below 0.3 at high D\n"
        ),
        new=(
            "        self.canonical_D_caution = None  # v37.4 rename: formerly observer_D_caution.\n"
            "                                          # Single-source-of-truth for Channel 3.\n"
            "        self.D_collapse_count = 0      # how many times C dropped below 0.3 at high D\n"
            "        # v37.4 Stage 2 -- LEAK_TEST_MODE test-only pathway (bypasses canonical surface).\n"
            "        self._test_leak_D_caution = None\n"
        )
    )

    # EDIT 3/10 — rename at step_observer write + LEAK write
    src = _apply(src, "3/10 step_observer write + LEAK write",
        old=(
            "            self.observer_D_caution = D_MAX - collapse_L * D_CAUTION_SCALE\n"
            "\n"
            "    def _apply_reactive_override(self, actuals):\n"
        ),
        new=(
            "            self.canonical_D_caution = D_MAX - collapse_L * D_CAUTION_SCALE\n"
            "            # v37.4 Stage 2 positive-control pathway (Gate 1 LEAK_TEST_MODE).\n"
            "            if LEAK_TEST_MODE:\n"
            "                self._test_leak_D_caution = D_MAX - collapse_L * D_CAUTION_SCALE * 2.0\n"
            "\n"
            "    def _apply_reactive_override(self, actuals):\n"
        )
    )

    # EDIT 4/10 — rename at effective_D_caution
    src = _apply(src, "4/10 effective_D_caution rename",
        old=(
            "        if self.taught_D_caution is None and self.observer_D_caution is None:\n"
            "            return None\n"
            "        if self.taught_D_caution is None:\n"
            "            return self.observer_D_caution\n"
            "        if self.observer_D_caution is None:\n"
            "            return self.taught_D_caution\n"
            "        return min(self.taught_D_caution, self.observer_D_caution)\n"
        ),
        new=(
            "        if self.taught_D_caution is None and self.canonical_D_caution is None:\n"
            "            return None\n"
            "        if self.taught_D_caution is None:\n"
            "            return self.canonical_D_caution\n"
            "        if self.canonical_D_caution is None:\n"
            "            return self.taught_D_caution\n"
            "        return min(self.taught_D_caution, self.canonical_D_caution)\n"
        )
    )

    # EDIT 5/10 — LEAK read in update_dimensional_state
    src = _apply(src, "5/10 LEAK read in update_dimensional_state",
        old=(
            "        effective_caution = self.effective_D_caution()\n"
            "        if effective_caution is not None and dD > 0 and self.D_eff > effective_caution:\n"
        ),
        new=(
            "        effective_caution = self.effective_D_caution()\n"
            "        # v37.4 Stage 2 positive-control pathway (Gate 1 LEAK_TEST_MODE).\n"
            "        if LEAK_TEST_MODE and self._test_leak_D_caution is not None:\n"
            "            if effective_caution is None:\n"
            "                effective_caution = self._test_leak_D_caution\n"
            "            else:\n"
            "                effective_caution = min(effective_caution, self._test_leak_D_caution)\n"
            "        if effective_caution is not None and dD > 0 and self.D_eff > effective_caution:\n"
        )
    )

    # EDIT 6/10 — run_simulation signature
    src = _apply(src, "6/10 run_simulation signature",
        old=(
            "def run_simulation(seed=None, all_crack_enabled=None, n_steps=None,\n"
            "                   log_channels=False, log_formation=False, render_plots=False,\n"
            "                   birth_stagger_delays=None):\n"
        ),
        new=(
            "def run_simulation(seed=None, all_crack_enabled=None, n_steps=None,\n"
            "                   log_channels=False, log_formation=False, render_plots=False,\n"
            "                   birth_stagger_delays=None,\n"
            "                   arm_mode=None, trace_buffer=None, trace_dict=None,\n"
            "                   mu_c_dict=None):\n"
            "    # v37.4 Stage 2 integration (2026-10-08):\n"
            "    #   arm_mode:     one of {'hot','no_obs','yoked','matched'}; None = legacy behavior\n"
            "    #   trace_buffer: dict (hot capture); populated at Hook Sites with per-step records\n"
            "    #   trace_dict:   dict (yoked injection); loaded from source hot run's trace pickle\n"
            "    #   mu_c_dict:    dict (matched offset); from Stage 1 v2 calibration JSON\n"
        )
    )

    # EDIT 7/10 — Hook Site 1 (ASCII-only anchor)
    src = _apply(src, "7/10 Hook Site 1",
        old=(
            "        for _a in agents:\n"
            "            _a.canonicalize_observer_channels()\n"
            "\n"
            "        num_agents = len(agents)\n"
        ),
        new=(
            "        for _a in agents:\n"
            "            _a.canonicalize_observer_channels()\n"
            "\n"
            "        # v37.4 Stage 2 integration -- HOOK SITE 1 (top-of-step timing).\n"
            "        # Operates on canonical_burn_decay_mult/trauma_decay_exp/refusal_chance.\n"
            "        # Pre-reg: fifth addendum section 8, design doc section 4.\n"
            "        if arm_mode is not None:\n"
            "            from stage_2_hooks import (\n"
            "                build_step_rank_snapshot,\n"
            "                capture_canonical, apply_canonical_override, assert_observer_off,\n"
            "            )\n"
            "            step_rank_snapshot = build_step_rank_snapshot(agents)\n"
            "            capture_canonical(agents, t, trace_buffer, step_rank_snapshot)\n"
            "            apply_canonical_override(agents, t, arm_mode, trace_dict, mu_c_dict, step_rank_snapshot)\n"
            "            assert_observer_off(agents, arm_mode, t)\n"
            "        else:\n"
            "            step_rank_snapshot = None\n"
            "\n"
            "        num_agents = len(agents)\n"
        )
    )

    # EDIT 8/10 — Hook Site 2 (ASCII-only anchor, no em-dash)
    src = _apply(src, "8/10 Hook Site 2",
        old=(
            "        agent.step_observer(t)\n"
            "\n"
            "        # --- OPTIMIZATION ---\n"
        ),
        new=(
            "        agent.step_observer(t)\n"
            "\n"
            "        # v37.4 Stage 2 integration -- HOOK SITE 2 (post-step_observer, fresh timing for D_caution).\n"
            "        # Uses the rank snapshot built at Hook Site 1 to ensure within-step consistency.\n"
            "        # Pre-reg: fifth addendum section 8, design doc section 4.\n"
            "        if arm_mode is not None and step_rank_snapshot is not None:\n"
            "            from stage_2_hooks import (\n"
            "                capture_canonical_D_caution, apply_canonical_override_D_caution,\n"
            "            )\n"
            "            if agent.id in step_rank_snapshot:\n"
            "                capture_canonical_D_caution(agent, t, trace_buffer, step_rank_snapshot)\n"
            "                apply_canonical_override_D_caution(\n"
            "                    agent, t, arm_mode, trace_dict, mu_c_dict, step_rank_snapshot)\n"
            "\n"
            "        # --- OPTIMIZATION ---\n"
        )
    )

    # EDIT 9/10 — logger rename + add coherent_steps_this_record
    src = _apply(src, "9/10 logger rename",
        old=(
            "                    'D_caution': (a.observer_D_caution\n"
            "                                  if a.observer_D_caution is not None else D_MAX),\n"
        ),
        new=(
            "                    'D_caution': (a.canonical_D_caution\n"
            "                                  if a.canonical_D_caution is not None else D_MAX),\n"
            "                    'coherent_steps_this_record': getattr(a.observer, 'coherent_steps', 0),\n"
        )
    )

    # EDIT 10/10 — end-of-run assertion + coherence_declaration
    src = _apply(src, "10/10 end-of-run coherence_declaration",
        old=(
            "    # v37.3.1: build results dict (used by both early-return and end-of-function paths).\n"
            "    _results = {\n"
            "        'seed': seed,\n"
            "        'arm': ('paired' if all_crack_enabled is None\n"
            "                else ('hot' if all_crack_enabled else 'no_obs')),\n"
        ),
        new=(
            "    # v37.4 Stage 2 integration -- MODE_HOT inverse assertion + coherence_declaration.\n"
            "    # Pre-reg: fifth addendum section 7, design doc section 4.\n"
            "    if arm_mode == 'hot':\n"
            "        if not formation_events:\n"
            "            raise AssertionError(\n"
            "                f\"MODE_HOT invariant failed on seed {seed}: no observer ever formed. \"\n"
            "                f\"Arm did not exercise the observer pathway.\"\n"
            "            )\n"
            "    # Coherence declaration (fifth addendum section 7): any agent coherent_steps >= 50.\n"
            "    MIN_COHERENT_STEPS_FOR_DECLARATION = 50\n"
            "    _coherence_declaration = any(\n"
            "        s.get('coherent_steps_this_record', 0) >= MIN_COHERENT_STEPS_FOR_DECLARATION\n"
            "        for s in channel_snapshots\n"
            "    ) if channel_snapshots else False\n"
            "\n"
            "    # v37.3.1: build results dict (used by both early-return and end-of-function paths).\n"
            "    _results = {\n"
            "        'seed': seed,\n"
            "        'arm': ('paired' if all_crack_enabled is None\n"
            "                else ('hot' if all_crack_enabled else 'no_obs')),\n"
            "        'arm_mode': arm_mode,\n"
            "        'coherence_declaration': _coherence_declaration,\n"
            "        'trace_buffer': trace_buffer,\n"
        )
    )

    V37_4.write_text(src, encoding="utf-8")
    post_sha = hashlib.sha256(V37_4.read_bytes()).hexdigest()
    print(f"\nAll 10 edits applied. New file length: {len(src)} chars.", flush=True)
    print(f"Post-integration SHA: {post_sha}", flush=True)
    print(f"\nv37.4 ready for regression test + Phase 0 gates.", flush=True)


if __name__ == "__main__":
    main()
