"""Fix: MODE_HOT invariant was checking formation_events (requires log_formation=True).
Change to check channel_snapshots' observer_exists field (populated whenever log_channels=True)."""
from pathlib import Path
V = Path(r"CODE_VERSIONS_DIR\v37.4_structural_metacognition_stage_2.py")
s = V.read_text(encoding="utf-8")
old = (
    "    if arm_mode == 'hot':\n"
    "        if not formation_events:\n"
    "            raise AssertionError(\n"
    "                f\"MODE_HOT invariant failed on seed {seed}: no observer ever formed. \"\n"
    "                f\"Arm did not exercise the observer pathway.\"\n"
    "            )\n"
)
new = (
    "    if arm_mode == 'hot':\n"
    "        # v37.4 Stage 2: check channel_snapshots observer_exists (populated whenever\n"
    "        # log_channels=True) rather than formation_events (requires log_formation=True).\n"
    "        _ever_formed = any(s.get('observer_exists', False) for s in channel_snapshots) if channel_snapshots else bool(formation_events)\n"
    "        if not _ever_formed:\n"
    "            raise AssertionError(\n"
    "                f\"MODE_HOT invariant failed on seed {seed}: no observer ever formed. \"\n"
    "                f\"Arm did not exercise the observer pathway.\"\n"
    "            )\n"
)
if old not in s:
    print("Anchor not found. Halt.")
    import sys; sys.exit(1)
V.write_text(s.replace(old, new), encoding="utf-8")
print("MODE_HOT invariant patched to use channel_snapshots.")
