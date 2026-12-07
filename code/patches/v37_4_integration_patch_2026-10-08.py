"""v37.4 Stage 2 integration patch.

Applies all 10 integration edits to v37.4_structural_metacognition_stage_2.py
in a single atomic file-write pass. Each edit is a documented string
replacement against v37.3.1-identical starting state.

Pre-reg: stage_1_prereg_fifth_addendum_2026-10-05.md §5.3, §9 + §13 of design doc.
Attribution: an external reviewer (Catch 2, LEAK_TEST_MODE, both-ends-coherent),
             the Robinsons' review team (9 findings + Addition A), the Robinsons' review team.

Pre-integration SHA (v37.4 == v37.3.1): 9b57fea26d26f5b7e5f64e20ef0943379ada5cb4ed011ee4b33976c239b66efa
Post-integration SHA will be computed and printed at script close.

Preservation: v37.3.1 remains unmodified. All edits land only in v37.4.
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
        print("v37.4 is NOT a bit-identical copy of v37.3.1. Halting.", flush=True)
        sys.exit(1)
    print(f"Pre-integration SHA verified: {actual[:16]}...", flush=True)


def _apply_edit(src, label, old, new):
    if old not in src:
        print(f"EDIT FAILED [{label}]: anchor text not found. Halting.", flush=True)
        print(f"  Anchor begins: {old[:80]!r}", flush=True)
        sys.exit(1)
    occurrences = src.count(old)
    if occurrences > 1:
        print(f"EDIT FAILED [{label}]: anchor text appears {occurrences} times (not unique). Halting.", flush=True)
        sys.exit(1)
    print(f"  Edit [{label}]: anchor unique, applying.", flush=True)
    return src.replace(old, new)


def main():
    _check_pre_sha()
    src = V37_4.read_text()
    print(f"Loaded v37.4 ({len(src)} bytes). Applying 10 edits.\n", flush=True)

    # ========================================================================
    # EDIT 1 of 10: Add LEAK_TEST_MODE module constant + import stage_2_hooks
    # Location: after SACRIFICE_REFUSAL_CHANCE constant (line ~194).
    # ========================================================================
    src = _apply_edit(src, "1/10 LEAK_TEST_MODE + imports",
        old=(
            "SACRIFICE_COOLDOWN = 100\n"
            "SACRIFICE_REFUSAL_CHANCE = 0.10\n"
        ),
        new=(
            "SACRIFICE_COOLDOWN = 100\n"
            "SACRIFICE_REFUSAL_CHANCE = 0.10\n"
            "\n"
            "# -- v37.4 Stage 2 integration (2026-10-08) --\n"
            "# LEAK_TEST_MODE: positive-control flag for Gate 1 sanity gate.\n"
            "# When True, Agent.step_observer writes a test-only non-canonical attribute\n"
            "# that update_dimensional_state reads to apply extra D_caution dampening.\n"
            "# This bypasses the canonical surface -- Gate 1 must FAIL with this flag ON,\n"
            "# proving the gate catches real observer->world leaks. Production: must be False.\n"
            "# Pre-reg: stage_1_prereg_fifth_addendum_2026-10-05.md section 5.3.\n"
            "LEAK_TEST_MODE = False\n"
            "\n"
            "# v37.4 Stage 2 hooks module (lives alongside v37.4 in Code Versions/).\n"
            "# Imports are lazy inside run_simulation to keep module import order flexible.\n"
        )
    )

    # ========================================================================
    # EDIT 2 of 10: Rename self.observer_D_caution -> self.canonical_D_caution at init.
    # Also add _test_leak_D_caution init.
    # ========================================================================
    src = _apply_edit(src, "2/10 rename at init + _test_leak_D_caution",
        old=(
            "        self.observer_D_caution = None\n"
            "        self.D_collapse_count = 0      # how many times C dropped below 0.3 at high D\n"
        ),
        new=(
            "        self.canonical_D_caution = None  # v37.4 rename: formerly observer_D_caution.\n"
            "                                          # Single-source-of-truth for Channel 3; written\n"
            "                                          # by step_observer (hot) or injection hook (yoked/matched).\n"
            "        self.D_collapse_count = 0      # how many times C dropped below 0.3 at high D\n"
            "        # v37.4 Stage 2 -- LEAK_TEST_MODE test-only pathway (bypasses canonical surface).\n"
            "        # Only ever set when LEAK_TEST_MODE is True; stays None in production.\n"
            "        self._test_leak_D_caution = None\n"
        )
    )

    # ========================================================================
    # EDIT 3 of 10: Rename at step_observer write + add LEAK_TEST_MODE block.
    # ========================================================================
    src = _apply_edit(src, "3/10 rename at step_observer write + LEAK write",
        old=(
            "        if is_coherent(self.observer):\n"
            "            collapse_L = collapse_likelihood(\n"
            "                self.observer.predicted_C,\n"
            "                self.observer.predicted_burn_rate,\n"
            "            )\n"
            "            self.observer_D_caution = D_MAX - collapse_L * D_CAUTION_SCALE\n"
            "\n"
            "    def _apply_reactive_override(self, actuals):\n"
        ),
        new=(
            "        if is_coherent(self.observer):\n"
            "            collapse_L = collapse_likelihood(\n"
            "                self.observer.predicted_C,\n"
            "                self.observer.predicted_burn_rate,\n"
            "            )\n"
            "            self.canonical_D_caution = D_MAX - collapse_L * D_CAUTION_SCALE\n"
            "            # v37.4 Stage 2 positive-control pathway (Gate 1 LEAK_TEST_MODE).\n"
            "            # Writes to a NON-canonical attribute, bypassing the surface.\n"
            "            # Pre-reg: fifth addendum section 5.3. Production: LEAK_TEST_MODE=False.\n"
            "            if LEAK_TEST_MODE:\n"
            "                self._test_leak_D_caution = D_MAX - collapse_L * D_CAUTION_SCALE * 2.0\n"
            "\n"
            "    def _apply_reactive_override(self, actuals):\n"
        )
    )

    # ========================================================================
    # EDIT 4 of 10: Rename at effective_D_caution() reads (3 attribute references + docstring).
    # ========================================================================
    src = _apply_edit(src, "4/10 rename at effective_D_caution",
        old=(
            "        - taught_D_caution: population-level historical D-collapse wisdom\n"
            "          from ancestors via theocrat\n"
            "        - observer_D_caution: per-agent forward prediction from coherent\n"
            "          observer model (Channel 3)\n"
            "        \"\"\"\n"
            "        if self.taught_D_caution is None and self.observer_D_caution is None:\n"
            "            return None\n"
            "        if self.taught_D_caution is None:\n"
            "            return self.observer_D_caution\n"
            "        if self.observer_D_caution is None:\n"
            "            return self.taught_D_caution\n"
            "        return min(self.taught_D_caution, self.observer_D_caution)\n"
        ),
        new=(
            "        - taught_D_caution: population-level historical D-collapse wisdom\n"
            "          from ancestors via theocrat\n"
            "        - canonical_D_caution: per-agent forward prediction from coherent\n"
            "          observer model (Channel 3). v37.4 rename from observer_D_caution.\n"
            "        \"\"\"\n"
            "        if self.taught_D_caution is None and self.canonical_D_caution is None:\n"
            "            return None\n"
            "        if self.taught_D_caution is None:\n"
            "            return self.canonical_D_caution\n"
            "        if self.canonical_D_caution is None:\n"
            "            return self.taught_D_caution\n"
            "        return min(self.taught_D_caution, self.canonical_D_caution)\n"
        )
    )

    # ========================================================================
    # EDIT 5 of 10: Add LEAK_TEST_MODE read pathway at update_dimensional_state (around line 1120).
    # ========================================================================
    src = _apply_edit(src, "5/10 LEAK read in update_dimensional_state",
        old=(
            "        effective_caution = self.effective_D_caution()\n"
            "        if effective_caution is not None and dD > 0 and self.D_eff > effective_caution:\n"
        ),
        new=(
            "        effective_caution = self.effective_D_caution()\n"
            "        # v37.4 Stage 2 positive-control pathway (Gate 1 LEAK_TEST_MODE).\n"
            "        # Reads the non-canonical attribute written by step_observer under\n"
            "        # LEAK_TEST_MODE=True. If present, strictifies caution further.\n"
            "        # Pre-reg: fifth addendum section 5.3. Production: LEAK_TEST_MODE=False.\n"
            "        if LEAK_TEST_MODE and self._test_leak_D_caution is not None:\n"
            "            if effective_caution is None:\n"
            "                effective_caution = self._test_leak_D_caution\n"
            "            else:\n"
            "                effective_caution = min(effective_caution, self._test_leak_D_caution)\n"
            "        if effective_caution is not None and dD > 0 and self.D_eff > effective_caution:\n"
        )
    )

    # ========================================================================
    # EDIT 6 of 10: Add new params to run_simulation signature.
    # ========================================================================
    src = _apply_edit(src, "6/10 run_simulation signature",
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
            "    #   arm_mode:     one of {'hot', 'no_obs', 'yoked', 'matched'}; default None → legacy behavior\n"
            "    #   trace_buffer: dict (hot capture); populated at Hook Sites with per-step records\n"
            "    #   trace_dict:   dict (yoked injection); loaded from source hot run's trace pickle\n"
            "    #   mu_c_dict:    dict (matched offset); from Stage 1 v2 calibration JSON\n"
        )
    )

    # ========================================================================
    # EDIT 7 of 10: Build step_rank_snapshot before canonicalize loop; call Hook Site 1.
    # ========================================================================
    src = _apply_edit(src, "7/10 Hook Site 1",
        old=(
            "        # 2026-10-04 (a member of the Robinsons' review team/Harley fix): canonicalize observer-channel values\n"
            "        # once per agent per step. Both sim use-sites (get_burn_decay,\n"
            "        # sacrifice-refusal gate, trauma processing) and channel_snapshots\n"
            "        # logger read from stored attributes. Single gate in one place.\n"
            "        for _a in agents:\n"
            "            _a.canonicalize_observer_channels()\n"
        ),
        new=(
            "        # 2026-10-04 (a member of the Robinsons' review team/Harley fix): canonicalize observer-channel values\n"
            "        # once per agent per step. Both sim use-sites (get_burn_decay,\n"
            "        # sacrifice-refusal gate, trauma processing) and channel_snapshots\n"
            "        # logger read from stored attributes. Single gate in one place.\n"
            "        for _a in agents:\n"
            "            _a.canonicalize_observer_channels()\n"
            "\n"
            "        # v37.4 Stage 2 integration — rank snapshot used by both hook sites.\n"
            "        # Pre-reg: fifth addendum section 8, design doc section 4.\n"
            "        # Attribution: an external reviewer (per-step rank consistency).\n"
            "        if arm_mode is not None:\n"
            "            from stage_2_hooks import (\n"
            "                build_step_rank_snapshot,\n"
            "                capture_canonical, apply_canonical_override, assert_observer_off,\n"
            "            )\n"
            "            step_rank_snapshot = build_step_rank_snapshot(agents)\n"
            "            # HOOK SITE 1 — burn_decay / trauma_decay / refusal (top-of-step timing)\n"
            "            capture_canonical(agents, t, trace_buffer, step_rank_snapshot)\n"
            "            apply_canonical_override(agents, t, arm_mode, trace_dict, mu_c_dict, step_rank_snapshot)\n"
            "            assert_observer_off(agents, arm_mode, t)\n"
            "        else:\n"
            "            step_rank_snapshot = None  # legacy no-op path\n"
        )
    )

    # ========================================================================
    # EDIT 8 of 10: Call Hook Site 2 inside society_step after agent.step_observer.
    # ========================================================================
    src = _apply_edit(src, "8/10 Hook Site 2",
        old=(
            "        # === v37.3: STEP OBSERVER (prediction update + coherence gate) ===\n"
            "        # Per-agent per-step — runs only when observer.exists. Updates\n"
            "        # predictions across four channels, may promote to coherent, syncs\n"
            "        # legacy aliases (self.cracked, metacognition_observations, pre_crack_D).\n"
            "        agent.step_observer(t)\n"
        ),
        new=(
            "        # === v37.3: STEP OBSERVER (prediction update + coherence gate) ===\n"
            "        # Per-agent per-step — runs only when observer.exists. Updates\n"
            "        # predictions across four channels, may promote to coherent, syncs\n"
            "        # legacy aliases (self.cracked, metacognition_observations, pre_crack_D).\n"
            "        agent.step_observer(t)\n"
            "\n"
            "        # v37.4 Stage 2 integration — HOOK SITE 2 (post-step_observer, fresh timing for D_caution).\n"
            "        # Pre-reg: fifth addendum section 8, design doc section 4.\n"
            "        # Uses the rank snapshot built at Hook Site 1 to ensure within-step consistency.\n"
            "        if arm_mode is not None and step_rank_snapshot is not None:\n"
            "            from stage_2_hooks import (\n"
            "                capture_canonical_D_caution, apply_canonical_override_D_caution,\n"
            "            )\n"
            "            if agent.id in step_rank_snapshot:\n"
            "                capture_canonical_D_caution(agent, t, trace_buffer, step_rank_snapshot)\n"
            "                apply_canonical_override_D_caution(\n"
            "                    agent, t, arm_mode, trace_dict, mu_c_dict, step_rank_snapshot)\n"
        )
    )

    # ========================================================================
    # EDIT 9 of 10: Rename at channel_snapshots logger.
    # ========================================================================
    src = _apply_edit(src, "9/10 logger rename",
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

    # ========================================================================
    # EDIT 10 of 10: End-of-run MODE_HOT inverse assertion + coherence_declaration computation.
    # ========================================================================
    src = _apply_edit(src, "10/10 end-of-run assertion + coherence_declaration",
        old=(
            "    # v37.3.1: build results dict (used by both early-return and end-of-function paths).\n"
            "    _results = {\n"
            "        'seed': seed,\n"
            "        'arm': ('paired' if all_crack_enabled is None\n"
            "                else ('hot' if all_crack_enabled else 'no_obs')),\n"
        ),
        new=(
            "    # v37.4 Stage 2 integration — MODE_HOT inverse assertion + coherence_declaration.\n"
            "    # Pre-reg: fifth addendum section 7 + design doc section 4.\n"
            "    # MODE_HOT inverse: at least one observer must have formed during the run.\n"
            "    # Checked against formation_events (already tracked). If arm_mode='hot' and\n"
            "    # formation_events is empty, the arm didn't exercise the observer pathway.\n"
            "    if arm_mode == 'hot':\n"
            "        if not formation_events:\n"
            "            raise AssertionError(\n"
            "                f\"MODE_HOT invariant failed on seed {seed}: no observer ever formed. \"\n"
            "                f\"Arm did not exercise the observer pathway.\"\n"
            "            )\n"
            "    # Coherence declaration per fifth addendum section 7:\n"
            "    # seed declared coherent if any agent had coherent_steps >= 50 at any point.\n"
            "    # Computed from channel_snapshots (always populated when log_channels=True).\n"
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
            "        'arm_mode': arm_mode,  # v37.4\n"
            "        'coherence_declaration': _coherence_declaration,  # v37.4 per fifth addendum section 7\n"
            "        'trace_buffer': trace_buffer,  # v37.4 (None except for hot captures)\n"
        )
    )

    # ------------------------------------------------------------------------
    # Write back atomically
    # ------------------------------------------------------------------------
    V37_4.write_text(src)
    post_sha = hashlib.sha256(V37_4.read_bytes()).hexdigest()
    print(f"\nAll 10 edits applied. New file size: {len(src)} bytes.", flush=True)
    print(f"Post-integration SHA: {post_sha}", flush=True)
    print(f"\nIntegration complete. v37.3.1 unchanged. v37.4 ready for Phase 0 gate run + regression test.", flush=True)


if __name__ == "__main__":
    main()
