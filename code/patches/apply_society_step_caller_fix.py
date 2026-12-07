"""One-off patch: update society_step caller in run_simulation to pass arm hooks."""
from pathlib import Path
V = Path(r"CODE_VERSIONS_DIR\v37.4_structural_metacognition_stage_2.py")
s = V.read_text(encoding="utf-8")
old = ("        # Society step (dynamics + safety/curiosity + burn rate)\n"
       "        promo_events, cd = society_step(agents, t, scarcity, social_shame_map,\n"
       "                                        injected_shame_map, cultural_memory,\n"
       "                                        collective_memory)\n")
new = ("        # Society step (dynamics + safety/curiosity + burn rate)\n"
       "        # v37.4 Stage 2: pass arm hooks through so Hook Site 2 fires at the right place.\n"
       "        promo_events, cd = society_step(agents, t, scarcity, social_shame_map,\n"
       "                                        injected_shame_map, cultural_memory,\n"
       "                                        collective_memory,\n"
       "                                        arm_mode=arm_mode,\n"
       "                                        trace_buffer=trace_buffer,\n"
       "                                        trace_dict=trace_dict,\n"
       "                                        mu_c_dict=mu_c_dict,\n"
       "                                        step_rank_snapshot=step_rank_snapshot)\n")
if old not in s:
    print("Anchor not found. Halt.")
    import sys; sys.exit(1)
V.write_text(s.replace(old, new), encoding="utf-8")
print("Caller patched.")
