"""Minimum Detectable Effect under registered primary-metric rule.

Per eleventh addendum §1 (pending commit). Computes MDE using Stage 1 pooled SD
as a conservative upper bound on paired difference-SD (we cannot peek at Stage 2
data to compute actual paired SD).

Decision rule in phase_5_analysis.py:
  ABOVE_THRESHOLD: CI_lower = mean - 1.96 * (SD/sqrt(N)) > PRIMARY_THRESHOLD_LOCKED
  → mean > PRIMARY_THRESHOLD_LOCKED + 1.96 * (SD/sqrt(N))
  → MDE = PRIMARY_THRESHOLD_LOCKED + 1.96 * (SD/sqrt(N))

Architecture-claim rule (intersection-union): BOTH hv AND hr must be
ABOVE_THRESHOLD (or BELOW_THRESHOLD). So MDE applies to both comparisons.

Output: Seeds/The Crack/mde_report_2026-10-15.json

Reads only Stage 1 calibration JSON (committed pre-reg artifact) + known constants.
No peeking at Stage 2 arm outcomes.
"""
from __future__ import annotations

import json
import math
import pathlib
import sys
import time

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

CRACK_DIR = pathlib.Path(r"CRACK_DIR")
STAGE_1_CALIBRATION = CRACK_DIR / "pooled_sd_calibration_2026-10-05.json"
OUTPUT = CRACK_DIR / "mde_report_2026-10-15.json"

# Pre-registered constants (fifth addendum §5, locked across arc):
PRIMARY_THRESHOLD_LOCKED = 101.85     # = 0.3 * sigma_pooled (339.49)
Z_95 = 1.96
N_PAIRS = 40                           # K=40 coherent-declared seeds


def main():
    print("=" * 72, flush=True)
    print("MDE under registered primary-metric rule (eleventh §1)", flush=True)
    print("=" * 72, flush=True)

    # Stage 1 pooled SD as conservative upper bound on paired-difference SD
    with open(STAGE_1_CALIBRATION, encoding="utf-8") as f:
        cal = json.load(f)

    # Pull sigma from Stage 1 calibration. Field name per the calibration JSON.
    # Fallback: use the locked 339.49 if the key varies.
    stage_1_sigma = cal.get("sigma_pooled") or cal.get("pooled_sd") or 339.49
    print(f"Stage 1 pooled SD (upper bound on paired diff SD): {stage_1_sigma:.4f}", flush=True)
    print(f"Registered threshold: ±{PRIMARY_THRESHOLD_LOCKED} units", flush=True)
    print(f"Z (95% CI): {Z_95}", flush=True)
    print(f"N (coherent-declared subset): {N_PAIRS}", flush=True)

    # MDE computation under upper bound
    mde_upper_bound = PRIMARY_THRESHOLD_LOCKED + Z_95 * (stage_1_sigma / math.sqrt(N_PAIRS))

    # Illustrative MDEs under hypothesized tighter paired SDs
    hypothetical_paired_sds = [339.49, 200.0, 150.0, 100.0, 75.0, 50.0, 30.0]
    scenarios = []
    for sd in hypothetical_paired_sds:
        mde = PRIMARY_THRESHOLD_LOCKED + Z_95 * (sd / math.sqrt(N_PAIRS))
        scenarios.append({
            "assumed_paired_sd": sd,
            "mde_for_supported_verdict": round(mde, 2),
        })

    print("\nMDE scenarios (what effect size the rule REQUIRES to declare SUPPORTED):", flush=True)
    for s in scenarios:
        print(f"  paired SD = {s['assumed_paired_sd']:>6.1f}  →  MDE = {s['mde_for_supported_verdict']:>7.2f} units", flush=True)

    # Context: seed 22 regression showed hot - reactive = -60.65 (one exterior sample)
    seed_22_delta = -60.65
    print(f"\nContext (non-pre-reg, exterior sample):", flush=True)
    print(f"  seed 22 regression: hot - reactive = {seed_22_delta}", flush=True)
    print(f"  |seed_22_delta| = {abs(seed_22_delta)} < any MDE above", flush=True)
    print(f"  If pool effect size clusters near seed 22, likely WITHIN_THRESHOLD verdict → TOST equivalence → REJECTED", flush=True)

    report = {
        "schema_version": "mde_report_v1_2026-10-15",
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "pre_reg_reference": "eleventh addendum §1 (MDE under registered primary-metric rule)",
        "regime_sha_python_text_lf": "77b0097d95d61b8d5430b870a45889477e5006fc5443600aa6233456e8387f87",
        "stage_1_pooled_sd": stage_1_sigma,
        "primary_threshold_locked": PRIMARY_THRESHOLD_LOCKED,
        "z_95": Z_95,
        "n_paired": N_PAIRS,
        "mde_upper_bound_using_stage_1_sd": round(mde_upper_bound, 4),
        "mde_scenarios_by_hypothesized_paired_sd": scenarios,
        "verdict_rule_rephrased": (
            "ABOVE_THRESHOLD: paired-difference mean > MDE (where MDE depends on actual paired SD "
            "which we cannot compute pre-Phase-5). Upper bound MDE = 207 units using Stage 1 pooled SD."
        ),
        "three_outcome_classes": {
            "SUPPORTED": "CI entirely outside ±101.85 (requires true effect > MDE given actual paired SD)",
            "EQUIVALENCE_via_TOST": "CI entirely inside ±101.85 (small effect OR small SD concentrating CI in band). Architecture-claim REJECTED-as-equivalent.",
            "INCONCLUSIVE": "CI straddles ±101.85 threshold (large paired SD + mid-range effect)",
        },
        "non_pre_reg_exterior_context": {
            "seed_22_regression_delta": seed_22_delta,
            "note": "Exterior sample only. If pool effects cluster near seed 22's magnitude, EQUIVALENCE_via_TOST is the likely verdict."
        },
        "pre_phase_5_discipline": (
            "This report uses only Stage 1 calibration SD (committed pre-reg artifact). "
            "No Stage 2 arm outcomes consulted. Actual paired SD on burn_integral differences "
            "will be computed by phase_5_analysis.py from Phase 3-4 output."
        ),
    }

    OUTPUT.write_text(json.dumps(report, indent=2, default=str), encoding="utf-8")
    print(f"\nReport: {OUTPUT}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
