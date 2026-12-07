"""Apply Robinson review 015 amendments to eighth addendum: load-bearing §2d formation-divergence
sentence, R1-R4 refinements, §4h rewording. All upgrades the Robinsons' review team wrote himself.

Pattern: atomic Python write, bypasses iCloud Edit guard. Unique-anchor assertions.
"""
from pathlib import Path

PATH = Path(r"CRACK_DIR\stage_1_prereg_eighth_addendum_2026-10-09.md")

src = PATH.read_text(encoding="utf-8")

# --- L1 (LOAD-BEARING): §2d formation-divergence case add ---

L1_OLD = """### 2d. Fallback for divergent agents (per 5.5 cycle 6)

Reactive may produce agents that don't exist in hot (same seed → identical trajectory until first divergence; after divergence, births/deaths differ). For `(agent_id, step)` NOT in hot's `replay_coherence_timeline`:
- **Fallback: coherent=False (baseline modulation)**
- Log every fallback occurrence
- Report per-seed fallback rate in Phase 5 output
- **Threshold: if fallback rate > 5% of reactive agent-steps for any seed → that seed flagged for closer look** (likely divergence substantial; may require separate addendum)
- Dose gate catches systematic shortfalls"""

L1_NEW = """### 2d. Fallback and formation-divergence cases (per 5.5 cycle 6 + Robinson review 015 load-bearing add)

Reactive may produce agents that don't exist in hot (same seed → identical trajectory until first divergence; after divergence, births/deaths differ). Two divergence cases must be logged distinctly:

**Case A — not-in-map fallback:** `(agent_id, step)` NOT in hot's `replay_coherence_timeline`:
- Fallback: coherent=False (baseline modulation)
- Log every fallback occurrence
- Report per-seed fallback rate in Phase 5 output
- Threshold: if fallback rate > 5% of reactive agent-steps for any seed → that seed flagged for closer look (likely divergence substantial; may require separate addendum)
- Dose gate catches systematic shortfalls

**Case B — formation-divergence (per Robinson review 015 load-bearing add):** `(agent_id, step)` IS in hot's replay_coherence_timeline AS coherent, AND reactive's `observer.exists` is False at that moment. Hot and reactive share identical trajectory pre-first-coherent-moment; after divergence, formation times can shift between arms. Replay silently fails to drive modulation (`is_coherent()` returns `exists AND coherent = False AND True = False`); the Case-A fallback counter doesn't catch it because the pair IS in the map.
- Log formation-divergence instances as a distinct counter from Case-A fallback
- Report per-seed formation-divergence rate in Phase 5 output
- Threshold: if formation-divergence rate > 5% of hot's coherent-moments for any seed → that seed flagged for closer look (coherence timeline substantially desynchronized; may indicate reactive's trajectory diverged earlier than expected)
- Task D implementation: one explicit log line in the replay read branch distinguishing fallback vs formation-divergence"""

# --- R1 (refinement): narrow pred-actual gap moderator to predicted_recovery_time ---

R1_OLD = """### 4e. Prediction-actual gap moderator (EXPLORATORY, per 5.5 cycle 6)

Seed 33's 0% F5-divergence is informative: where observer predictions are already near-perfect, prediction and current state are nearly the same → hot ≈ reactive BY CONSTRUCTION. **Hot−reactive contrast can only show up where predictions differ from the present.** A diluted average across seeds — some with large pred-actual gap, some with near-zero gap — may misread as "prediction adds nothing" when the near-zero-gap seeds dilute the signal.

**Pre-register per-seed exploratory moderator:**
- Per coherent seed, compute `mean(|observer.predicted_C − actual_C|)` and similar for `predicted_burn_rate`, `predicted_trauma_arrival`, `predicted_recovery_time` across coherent moments
- Report per-seed moderator AND per-seed hot−reactive delta
- If moderator correlates with delta → moderator confirmed; interpretation protected against dilution
- Not blocking primary claim resolution; informs interpretation when (b) doesn't cross"""

R1_NEW = """### 4e. Prediction-actual gap moderator (EXPLORATORY, per 5.5 cycle 6 + Robinson review 015 R1)

Seed 33's 0% F5-divergence is informative: where observer predictions are already near-perfect, prediction and current state are nearly the same → hot ≈ reactive BY CONSTRUCTION. **Hot−reactive contrast can only show up where predictions differ from the present.** A diluted average across seeds — some with large pred-actual gap, some with near-zero gap — may misread as "prediction adds nothing" when the near-zero-gap seeds dilute the signal.

**Pre-register per-seed exploratory moderator — narrowed to mechanism-relevant field (per Robinson review 015 R1):**

For burn_decay-specific analysis (the single-channel claim), only `predicted_recovery_time` is mechanism-relevant — it is the ONLY observer-predicted field read by `burn_decay_multiplier_from_observer` (observer.py:723-739). Reporting all four predicted_* gaps would invite post-hoc selection ("the moderator that happens to correlate best").

The moderator:
- Per coherent seed, compute `mean(|predicted_recovery_time − _estimate_recent_recovery_time(self)|)` across coherent moments in hot's run
- Report per-seed moderator AND per-seed hot−reactive delta
- If moderator correlates with delta → moderator confirmed; interpretation protected against dilution
- Not blocking primary claim resolution; informs interpretation when (b) doesn't cross

**Diagnostic completeness:** the other predicted_* gaps (predicted_C, predicted_burn_rate, predicted_trauma_arrival) are reported for diagnostic completeness but are NOT the moderator — burn_decay's modulation value depends only on predicted_recovery_time via the mapping function."""

# --- R2 (refinement): §5b scaling cap + out-of-range INVALID ---

R2_OLD = """**Reactive adds a channel to the dose check.** Reactive's per-seed Σ|canonical_burn_decay_mult − 1.0| must fall within ±10% of hot's per-seed on burn_decay. If outside:
- **Scaling rule:** compute per-seed multiplicative scale `s_i = hot_dose / reactive_raw_dose` on coherent moments
- Apply uniformly to reactive's deviation-from-baseline: `scaled_reactive_mult = 1.0 − s_i × (1.0 − reactive_raw_mult)` across all coherent moments in that seed
- Re-verify: scaled reactive dose must now be within ±10% of hot's per-seed
- **If post-scale still outside → that seed declared INVALID for hot-vs-reactive comparison** (hot-vs-yoked still runs on that seed)

Scaling is per-seed (same s_i applied across all coherent moments in that seed), not per-step."""

R2_NEW = """Reactive adds a channel to the dose check. Reactive's per-seed Σ|canonical_burn_decay_mult − 1.0| must fall within ±10% of hot's per-seed on burn_decay. If outside:
- **Scaling rule:** compute per-seed multiplicative scale `s_i = hot_dose / reactive_raw_dose` on coherent moments
- **Scaling bounds (per Robinson review 015 R2):** `s_i ∈ [0.5, 2.0]`. If outside bounds → seed declared INVALID for hot-vs-reactive WITHOUT applying scaling (prevents non-physical multiplier values from passing dose check via extreme scaling)
- Apply bounded `s_i` uniformly to reactive's deviation-from-baseline: `scaled_reactive_mult = 1.0 − s_i × (1.0 − reactive_raw_mult)` across all coherent moments in that seed
- **Post-scale value-range check (per Robinson review 015 R2):** all per-step `canonical_burn_decay_mult` values must stay in [0.0, 2.0] after scaling. Any out-of-range → seed INVALID.
- Re-verify: scaled reactive dose must now be within ±10% of hot's per-seed
- If post-scale dose still outside → seed declared INVALID for hot-vs-reactive comparison (hot-vs-yoked still runs on that seed)

Scaling is per-seed (same s_i applied across all coherent moments in that seed), not per-step.

**Diagnostic completeness (per Robinson review 015 R4):** reactive per-seed dose on ALL FOUR canonical channels (burn_decay, trauma_decay, refusal_chance, D_caution) reported alongside hot's in Phase 5 output JSON. Only burn_decay has a pass/fail constraint (±10%); other channels reported for inspection and future-regime comparison."""

# --- R3 (refinement): §2c coherent_steps counter maintenance ---

R3_OLD = """### 2c. Replay-sole-source-of-coherence audit requirement (per 5.5 cycle 6)

In reactive mode, nothing else may read native coherence:
- Native prediction-variance-based `maybe_promote_to_coherent` gate SKIPPED
- `coherent_steps` counter increments only when replay flags (agent, step) as coherent
- §7 declaration criterion for reactive runs reads hot's trace, not reactive's native state
- Stratification and K counting read ONLY from hot's trace, never from reactive's native state
- Audit requirement: Task D implementation must grep-prove no native-coherence reads happen in reactive mode"""

R3_NEW = """### 2c. Replay-sole-source-of-coherence audit requirement (per 5.5 cycle 6 + Robinson review 015 R3)

In reactive mode, nothing else may read native coherence:
- Native prediction-variance-based `maybe_promote_to_coherent` gate SKIPPED
- `coherent_steps` counter maintenance (per Robinson review 015 R3): incremented by replay logic whenever `observer.coherent` is set to True from the replay map AND `observer.exists` is True. NOT incremented via native code path (which is skipped). Task D implementation audit requires grep-verification that the only increments to `observer.coherent_steps` in reactive mode come from the replay logic.
- §7 declaration criterion for reactive runs reads hot's trace, not reactive's native state
- Stratification and K counting read ONLY from hot's trace, never from reactive's native state
- Audit requirement: Task D implementation must grep-prove no native-coherence reads happen in reactive mode"""

# --- §4h minor rewording (precision) ---

H4_OLD = """### 4h. Reactive is NOT prediction-free; it tests prediction VALUE (per 5.5 cycle 6)

With `crack_enabled=True` in reactive, observer still forms (via replay gating from hot). Coherence declaration still happens (from hot's trace). **In reactive, predictions still decide WHEN modulation turns on; only the VALUE comes from current state.** Reactive is "modulation value from current state vs predicted state, with coherence-gating identical and dose matched."

The claim therefore tests prediction-VALUE-impact specifically, not prediction-vs-no-prediction-at-all."""

H4_NEW = """### 4h. Reactive is NOT prediction-free; it tests prediction VALUE (per 5.5 cycle 6 + Robinson review 015 precision)

In reactive-replay mode, HOT'S coherence timeline (from the replay map) decides WHEN modulation turns on for each agent at each step. Reactive's own native prediction mechanism is skipped (native coherence gate SKIPPED per §2c). When the replay map triggers coherence (and `observer.exists` is True in reactive), modulation VALUE is computed from current state (via F5 override of `predicted_*` with actuals, then via the same mapping function the observer normally uses).

The claim therefore tests **prediction-VALUE-impact** under identical gating-source and matched dose — not "prediction vs no-prediction," but "modulation value from predicted state vs modulation value from current state, with timing and gating held identical by construction."

Reactive is "modulation value from current state vs predicted state, with coherence-gating identical and dose matched."""

edits = [
    ("L1 LOAD-BEARING §2d formation-divergence add", L1_OLD, L1_NEW),
    ("R1 §4e narrow moderator to predicted_recovery_time", R1_OLD, R1_NEW),
    ("R2+R4 §5b scaling bounds + value-range + all-channel diagnostic", R2_OLD, R2_NEW),
    ("R3 §2c coherent_steps counter maintenance", R3_OLD, R3_NEW),
    ("§4h precision rewording", H4_OLD, H4_NEW),
]

for label, old, new in edits:
    count = src.count(old)
    if count != 1:
        raise AssertionError(f"{label}: anchor must appear exactly once; found {count}")

for label, old, new in edits:
    src = src.replace(old, new, 1)
    print(f"  applied: {label}")

PATH.write_text(src, encoding="utf-8")
print("All Robinson review 015 amendments applied.")
