"""Add agent.D_eff to channel_snapshots so diagnostic can measure dampening firing rate post-hoc."""
from pathlib import Path
V = Path(r"CODE_VERSIONS_DIR\v37.4_structural_metacognition_stage_2.py")
s = V.read_text(encoding="utf-8")
old = (
    "                    'refusal_prob_canonical': a.canonical_refusal_chance,\n"
    "                    'refusal_prob_ref_cost_0_1': a.refusal_prob_ref_cost_0_1,\n"
    "                })\n"
)
new = (
    "                    'refusal_prob_canonical': a.canonical_refusal_chance,\n"
    "                    'refusal_prob_ref_cost_0_1': a.refusal_prob_ref_cost_0_1,\n"
    "                    'D_eff': float(a.D_eff),  # v37.4 for dampening-firing-rate diagnostic\n"
    "                    'taught_D_caution': a.taught_D_caution,  # v37.4 for effective_D_caution reconstruction\n"
    "                })\n"
)
if old not in s:
    print("Anchor not found. Halt.")
    import sys; sys.exit(1)
V.write_text(s.replace(old, new), encoding="utf-8")
print("D_eff and taught_D_caution added to channel_snapshots.")
