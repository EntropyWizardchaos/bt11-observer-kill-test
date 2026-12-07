# Stage 1 Calibration — Thirteenth Pre-Registration Addendum
## Post-outcome corrigendum: burn-channel saturation (metric insensitive to prediction content) + resting-multiplier non-neutrality + docstring-vs-code sign + yoked cross-seed pairing selection confound + paired-agent clones + coherence-declaration sensitivity + MANIFEST SHA errata

**Second post-outcome addendum: documents six technical findings surfaced by the external auditor's external code audit of the committed regime snapshot (2026-10-19), plus one MANIFEST errata. The headline finding (§1) is load-bearing: the burn_integral primary metric was insensitive to prediction content by construction, which means the Phase 5 verdict `EQUIVALENCE_REJECTED` is MECHANICALLY correct under the pre-registered rule but the twelfth-addendum §3 PROSE INTERPRETATION ("equivalence demonstrated; predictions add nothing beyond feedback") is a scope overreach. The architecture claim was not tested on burn_integral in this regime; it is UNTESTED, not disproven. This addendum does NOT amend any pre-registered rule, SHA lock, or verdict mapping. No simulation re-run. No new compute. Only prose, scope, and documentation corrections. Catches from the external auditor external review + a member of the Robinsons' review team verification against pickle and code + a member of the Robinsons' review team routing + the Robinsons' review team pre-commit spot-check pending.**

**Filed by:** the Robinsons' review team
**Date:** 2026-10-19 (filed POST Phase 5 analysis + POST twelfth-addendum arc close; corrigenda, not pre-registration)
**Location:** `Seeds/The Crack/stage_1_prereg_thirteenth_addendum_2026-10-19.md`

**Parents:**
- `stage_1_prereg_2026-09-17.md`
- `stage_1_prereg_addendum_2026-09-20.md`
- `stage_1_prereg_second_addendum_2026-10-04.md`
- `stage_1_prereg_third_addendum_2026-10-04.md`
- `stage_1_prereg_fourth_addendum_2026-10-04.md`
- `stage_1_prereg_fifth_addendum_2026-10-05.md`
- `stage_1_prereg_sixth_addendum_2026-10-08.md`
- `stage_1_prereg_seventh_addendum_2026-10-08.md`
- `stage_1_prereg_eighth_addendum_2026-10-09.md`
- `stage_1_prereg_ninth_addendum_2026-10-13.md`
- `stage_1_prereg_tenth_addendum_2026-10-15.md`
- `stage_1_prereg_eleventh_addendum_2026-10-15.md`
- `stage_1_prereg_twelfth_addendum_2026-10-16.md`

**Precipitating artifacts:**
- `the Robinsons' review files/from_external_auditor_2026-10-19_code_audit.md` — the external auditor's external code audit of the regime snapshot; six findings + recommendations
- `the Robinsons' review files/from_external_auditor_2026-10-19_block_decomposition.md` — the external auditor's prior same-day block-decomposition request (precursor to the audit)
- `Seeds/The Crack/for_external_auditor_2026-10-19_audit_response.md` — a Robinson reviewer's verification against pickle + code of all six findings
- `the Robinsons' review files/from_robinsons_reviewer_2026-10-19_fable_audit_thirteenth_addendum_ask.txt` — a Robinson reviewer's routing letter with proposed outline
- `Seeds/The Crack/phase_1_output_2026-10-14/phase_1_seed_268_arm_hot.pkl` — the seed-268 hot-arm pickle the external auditor and a member of the Robinsons' review team both verified against
- `Seeds/The Crack/phase_1_output_2026-10-14/phase_5_analysis_20261016_051648.json` — Phase 5 output JSON (verdict unchanged by this addendum; interpretation only)

---

## 1. Burn-channel saturation — metric insensitive to prediction content (LOAD-BEARING)

### 1a. What the code does

the external auditor's code read (verified by a member of the Robinsons' review team against the pickle at `phase_1_seed_268_arm_hot.pkl` + code at Phase-1-launch SHA `77b0097d...`):

- **`Agent.update_burn_rate` (v37.4:1092)** returns immediately if `self.stage in PRE_ADULT_STAGES`. Burn is only ever *changed* for adults. For pre-adult agents, the burn trace is constant at the birth-level `birth_burn_rate`.
- **`get_active_burn_rate` (v37.4:1084)** returns the constant `birth_burn_rate` for pre-adults.
- **`canonicalize_observer_channels` (v37.4:1003)** writes `canonical_burn_decay_mult` every step for every agent, coherent or not, adult or not. The *write* is unconditional; the *read* is adult-gated. Pre-adult multipliers are written and discarded.
- **Stage durations are deterministic.** INFANT 249, JUVENILE 500, APPRENTICE 1000 → ADULT at step 1749 for initial agents (ranks 0–3). Born agents (born step 1750 by `maybe_birth` logic) reach ADULT at ~step 3499, past the end of a 3000-step run.
- **For adults:** `current_burn_rate = max(BURN_FLOOR=0.02, current × ADULT_BURN_DECAY(0.9995) × multiplier)`.
- **`burn_decay_multiplier_from_observer` (observer.py:723)** returns `1 − 0.1·max(0, σ((pred_recovery − 50)/30) − 0.5)`, i.e. a value in **[0.95, 1.0]**, one-sided (always ≤ 1).

### 1b. What that produces (seed 268 agent 0, verified independently by a member of the Robinsons' review team against the pickle)

| step | stage | coherent | multiplier | hot_burn | no_obs_burn |
|---:|---|:-:|---:|---:|---:|
| 100 | INFANT | no | 1.0000 | 0.1497 | 0.1497 |
| 500 | JUVENILE | yes | 0.9972 | 0.1497 | 0.1497 |
| 1748 | APPRENTICE | yes | 0.9501 | 0.1497 | 0.1497 |
| 1749 | ADULT | yes | 0.9501 | 0.1497 | 0.1497 |
| 1760 | ADULT | yes | 0.9501 | 0.0848 | 0.1488 |
| 1780 | ADULT | yes | 0.9502 | 0.0302 | 0.1474 |
| 1800 | ADULT | yes | 0.9503 | **0.0200** (floor) | 0.1459 |
| 2999 | ADULT | yes | 0.9972 | 0.0200 | 0.0801 |

**Floor reach step:** 1788 (burn hits 0.02, exactly 39 steps after `update_burn_rate` first fires at adulthood step 1749). Agent 0 is coherent from step 108 and its modulation is written for 1,641 steps with ZERO EFFECT (pre-adult, the write-and-discard pattern of §1a).

**Arithmetic reproduces to 8 decimal places** (both the external auditor's reading and a Robinson reviewer's independent verification against the pickle):
- `no_obs` agent 0 burn over steps 108–2999: `0.1497 × 1641 + 0.1497 × (1 − 0.9995^1250) / 0.0005 ≈ 384.80` (observed 384.80)
- `hot` agent 0 burn over steps 108–2999: `0.1497 × 1641 + ~3 + 0.02 × 1200 ≈ 272.40` (observed 272.40)
- Per-agent delta `≈ 112` = adult-phase burn minus floor, a quantity fixed by `(birth_burn_rate, stage_timing, BURN_FLOOR)`

### 1c. Why this breaks the primary metric

Even the WEAKEST coherent multiplier (0.9972 at rest) compounds: `0.9995 × 0.9972 = 0.9967` per step → burn reaches the 0.02 floor within ~600 adult steps at weakest fire, ~40 at trauma-driven; both well inside the 1,250-step adult window. Arithmetic: `log(0.02 / 0.1497) / log(0.9967) ≈ 608 steps` at the weakest compounding rate.

**On a 1,250-step adult window, every coherent modulation pins burn to the floor.** The integral cannot distinguish:
- a good prediction from a bad one
- a prediction from a reactive replay of an actual
- a small multiplier from a large one

**It can only distinguish "an initial-pair agent was coherent at adulthood" from "it wasn't."** The metric is binary at n=40 seeds.

**This mechanism reproduces every pattern Phase 5 observed:**
- `hot ≈ reactive` (any coherent modulation saturates equivalently — the floor caps both)
- `hot ≈ yoked` in aggregate (plus a separate selection confound; see §4 below)
- **13 seeds at exactly zero** (coherence only on born agents, who never reach adulthood in a 3000-step regime; `update_burn_rate` never fires)
- **matched beats hot** (uniform offset 0.99773 reaches all four initial adults; hot's modulation reaches only the specific pair that formed coherence)
- **moderator (prediction accuracy) correlates with nothing stable at n=40** (metric was reading the binary coherence-at-adulthood signal, not prediction content)

a member of the Robinsons' review team owned a prior interpretation (their block-result letter: *"~0.035/step uniform across the block"*) as a block-averaged artifact — zero rate pre-adult × 1,641 steps + near-total rate post-adult × 1,250 steps, averaged to ~0.035 across the whole 2,892-step coherent block. The mechanism is NOT uniform dampening; it's a one-shot collapse-to-floor on adulthood transition. That prior framing is withdrawn.

### 1d. Consequence for the twelfth-addendum verdict interpretation

**The Phase 5 code output `EQUIVALENCE_REJECTED` is MECHANICALLY CORRECT under the pre-registered rule.** Both primary CIs land `WITHIN_THRESHOLD`; the eleventh-addendum §1b 16-cell verdict mapping produces `EQUIVALENCE_REJECTED` as pre-registered. That part stands untouched.

**What is wrong is the INTERPRETATION in the twelfth addendum §3 and the main README's RESULT section.** The twelfth said:

> *"Prose convention: architecture claim rejected; equivalence demonstrated."*

The honest statement, per the external auditor's §1c (which a member of the Robinsons' review team verified and endorsed verbatim):

> **"On burn_integral in this regime, the architecture claim was not tested; the channel saturates and the modulation is unreachable for most of each coherence episode. The pre-registered rule produces `EQUIVALENCE_REJECTED` mechanically; the interpretation 'equivalence demonstrated / predictions add nothing beyond feedback' is a scope overreach because the metric was insensitive to prediction content by construction."**

**Replacement prose convention** (supersedes twelfth §3 for all human-readable write-ups):

> *"Architecture claim MECHANICALLY REJECTED under a metric that could not read prediction content; architecture claim UNTESTED on burn_integral in this regime."*

The two-clause structure preserves honest reporting of what the code output says WHILE honestly reporting what the metric could/couldn't measure.

### 1e. What this does NOT claim

- NOT a rescue. Nothing in this finding makes hot look better than the Phase 5 output showed. The verdict code output is unchanged.
- NOT evidence the architecture claim IS correct. The claim is untested on this metric in this regime; whether prediction content does real work remains open and would require a differently-instrumented test to resolve.
- NOT a reason to re-run Phase 5. The data on disk is correct for what the metric could measure; re-running wouldn't change the saturation.
- NOT a reason to re-lock any SHA. The regime SHA `77b0097d...` and analysis-script SHA `b93fe5c2...` are correct for the committed pre-reg; the thirteenth is prose/scope correction only.

---

## 2. Resting-state multiplier is never neutral for a hot-formed observer

### 2a. The math

At observer formation, `predicted_recovery_time` is set to RECOVERY_BASELINE = 50. The level-anchored update (Amendment #3/#5) pulls it toward `prior_level_recovery_time = 50 + 30·distress_fraction`. With the hot prior configuration (`distress_fraction = 1.0` → `prior = 80`) and evidence gate 0.5 under contradiction (actual = 0 at quiet moments), the steady state at `actual = 0` is:

```
steady_state = prior / (1 + evidence_gate) = 80 / 1.5 = 53.33
```

This 53.33 value is what the trace shows for thousands of steps on seed 268 agent 0 during quiet-coherent moments. 53.33 > 50 = RECOVERY_BASELINE, so the multiplier sits at:

```
multiplier = 1 − 0.05 · 2 · max(0, σ((53.33 − 50)/30) − 0.5)
           = 1 − 0.05 · 2 · max(0, σ(0.111) − 0.5)
           = 1 − 0.05 · 2 · 0.0277
           = 1 − 0.00277
           = 0.99723
```

Verified at trace step 2999 (multiplier = 0.9972 exactly). The multiplier never returns to 1.0 while the observer is coherent.

### 2b. Why this matters (combined with §1c)

Per §1c, any multiplier < 1 compounds to the floor given enough adult steps. 0.9972 compounds to floor in ~1,000 adult steps even in the absence of trauma. The resting-state value is non-neutral by prior-architecture interaction (prior + evidence gate), not by test configuration.

### 2c. Scope note

This is a defect in the channel/prior interaction, not in the Stage 2 pre-reg per se. Fix (for any hypothetical future chain) would require either (a) setting the channel baseline to the observer's resting prediction value, or (b) anchoring the prior at the channel baseline so quiet-moment multiplier returns to 1.0. Neither is a Stage 2 concern; this addendum documents the finding.

---

## 3. Observer.py docstring vs code sign — documentation correction

### 3a. The discrepancy

`burn_decay_multiplier_from_observer` (observer.py:723) returns a value in [0.95, 1.0]. The docstring says the observer function "slows decay" when the observer predicts a longer recovery (i.e., is "bracing for a longer recovery").

The MATH of the consumer (`current_burn_rate = max(FLOOR, current × 0.9995 × multiplier)`) shows the opposite: a multiplier < 1 makes the geometric decay factor SMALLER (`0.9995 × 0.9501 = 0.9009`), which **ACCELERATES burn's geometric decay**. The code reduces burn FASTER when the observer predicts a longer recovery.

### 3b. Which was intended

- **Behaviorally observed effect** (hot burn < no_obs burn on effect seeds): matches the CODE's math.
- **Pre-registered expectation** (`hv = BELOW_THRESHOLD` means `hot − yoked < −101.85`, i.e., hot's burn is LOWER than yoked's, i.e., observer REDUCES burn when coherent): matches the CODE's math.

The code is what fired, and the code matches the pre-reg assumption. The docstring is the thing that's wrong.

### 3c. Fix

Documentation-only correction: edit observer.py:723 docstring to reflect what the code actually does ("brake on threat: coherent observer accelerates burn decay when predicting a longer recovery"). Zero behavioral change; zero re-run precondition.

### 3d. SHA-lock scope note

observer.py is NOT SHA-locked by the pre-reg (only v37.4 itself at `77b0097d` is locked by ninth addendum). A docstring-only patch to observer.py does not change v37.4's SHA. However, to be clean, any observer.py edit should carry its own commit with a note that the correction is docstring-only, zero behavioral change. May file as a thirteenth-addendum §Supplement rather than inline the fix. Deferred to the committer's judgment.

---

## 4. Yoked cross-seed pairing is a selection confound (not time-shift)

### 4a. The code

`_build_half_shift_pairing` (phase_3_through_4_sweep_2026-10-15.py:128):

```python
def _build_half_shift_pairing(coherent_seeds):
    """target_seed -> source_seed per design doc half-shift k=20."""
    k = len(coherent_seeds) // 2
    return {coherent_seeds[i]: coherent_seeds[(i + k) % len(coherent_seeds)]
            for i in range(len(coherent_seeds))}
```

With `len(coherent_seeds) = 40`, `k = 20`. The "half-shift" is across SEEDS (seed index i → seed index (i+20) mod 40), not across TIME.

### 4b. What this means for yoked's dose

Yoked seed `i` receives the canonical multipliers from SOURCE seed `(i+20) mod 40`, applied to seed `i`'s own agents by rank (`sorted(agents, key=(birth_step, id))`). This is a cross-seed transplant, not a within-seed timing permutation.

### 4c. Verification (4 of the external auditor's 13 pairing entries, spot-checked by a member of the Robinsons' review team)

| target seed | source seed | source class | hv observed |
|---:|---:|---|---:|
| 203 | 269 | zero | 0 |
| 210 | 271 | zero | 0 |
| 239 | 287 | effect | +68 |
| 289 | 243 | effect | +58 |

Full 13-for-13 verification table in the external auditor's §4; four spot-checks match (203→269 via idx 1→21; 210→271 via idx 2→22; 239→287 via idx 7→27; 289→243 via idx 28→(28+20)%40=8). Pairing table matches on all four.

### 4d. Selection confound exposed

In hot, the modulation dose lands on the pair that formed coherence — the pair with birth burn high enough to generate sustained pressure for coherence to form. In yoked, the SAME dose magnitude lands on rank-matched agents of a DIFFERENT seed, whose burn may already sit near the floor (seed 200: yoked = no_obs exactly despite source-seed being an effect-class seed).

**The design-level confound is load-bearing:** the half-shift is a cross-seed transplant, not a within-seed timing permutation, so dose matches between arms but recipients do not. This stands on the pairing code regardless of empirical floor-state across all 13 pairings. The empirical floor-already observation on seed 200 is a specific case of this confound; not all 13 pairings have been audited for floor-state, but the confound itself is design-level and stands independent of the empirical generalization.

**Consequence for `hv` interpretation:** `hot − yoked = −36.03` compares *"dampening on recipients who formed coherence (hot)"* vs *"dampening on rank-matched recipients of a different seed (yoked)."* The −36 **CANNOT be read as "timing matters."** The yoked design matched DOSE, not RECIPIENT.

The twelfth addendum §4a treated `hv = −36` as "direction right... timing matters a little, but that's well inside the band." The honest reading post-§4 is: `hv = −36` is a selection artifact of the cross-seed pairing design; the "timing matters" clause does not survive the code read. Prose convention correction belongs in any future write-up.

---

## 5. Paired agents are clones by design (effective N halved)

### 5a. The code

`run_simulation` (v37.4:2435–2456) creates each initial pair with:
- One shared `birth_burn_rate` (same value for both agents in the pair)
- The same `birth_step` (both born at step 0)
- Under `all_crack_enabled=True`, both agents in the pair crack-enabled

Burn dynamics are deterministic given stage and mentor state. The pair's burn traces coincide step-for-step.

### 5b. Verification (a member of the Robinsons' review team against the pickle)

Pointwise diff of agent (0,1) and (2,3) burn traces on seeds 200, 203, 227, 251, 268: **max diff = 0.000e+00 across all 3,000 steps on both hot and no_obs arms.**

The v35 pairing was built for a crack-vs-control cohort comparison; Stage 2 turned the control member into a second treated copy without redesigning the pairing. Each pair carries one independent trajectory counted twice.

### 5c. Effective-N implication

- Effective N for block-level statistics: **44 across declared seeds, 24 on long blocks** (not 88 or 48).
- Harmless to paired SEED-LEVEL analysis (both arms carry the duplicate; the paired difference `hv[i] = hot[i] − yoked[i]` subtracts out identically).
- Per-AGENT analysis must deduplicate — any statistic that treats paired agents as independent observations is overcounting by 2×.

### 5d. Scope

The seed-level primary metric computation is unaffected. The reporting of "effective N" in any future write-up should state the clone-pairing fact explicitly so a reader doesn't double-count agents.

---

## 6. Coherence-declaration criterion admits unreachable-modulation seeds (sensitivity note)

### 6a. The criterion

`compute_coherence_declaration` (hooks:214) declares a seed coherent if any agent has ≥ MIN_COHERENT_STEPS=50 coherent steps. It does NOT require the agent to reach adulthood.

### 6b. The failure mode

Per §1a, `update_burn_rate` only runs for ADULT-stage agents. Pre-adult agents' multipliers are written and discarded. A seed can be declared coherent on BORN agents (step 1750 birth → ADULT at step 3499, past 3000-step run end) and never have any coherent moment where modulation can act.

**13 of the 40 declared seeds (one-third of the primary set, 13 of 39 after the dose gate) are coherent only on born agents.** These contribute EXACT zeros to `hv` and `hr`, shrinking both the mean and the SD, which tightens the CI toward zero and favors `WITHIN`.

### 6c. Sensitivity verdict (verdict-consistent restricted subset)

Restricted to the 26 seeds where modulation could act (reactive_valid n=39 minus 13 zero-seeds):

| cut | hv mean | hv CI95 | hv verdict | hr mean | hr CI95 | hr verdict | arch verdict |
|---|---:|---|---|---:|---|---|---|
| declared n=40 | −37.28 | [−72.9, −1.6] | WITHIN | −9.21 | [−19.4, +0.9] | WITHIN | EQUIVALENCE_REJECTED |
| reactive_valid n=39 (authoritative) | −36.03 | [−72.5, +0.5] | WITHIN | −5.45 | [−12.6, +1.7] | WITHIN | EQUIVALENCE_REJECTED |
| act n=26 (verdict-consistent sensitivity) | **−80.59** | **[−123.9, −37.3]** | **STRADDLES** | **−8.17** | **[−18.8, +2.5]** | **WITHIN** | **EQUIVALENCE_REJECTED** |

**Mapping of (STRADDLES, WITHIN) → EQUIVALENCE_REJECTED via WITHIN on hr** per eleventh §1b 16-cell table. Verdict is unchanged on the sensitivity cut.

### 6d. What the sensitivity reveals

`hv` magnitude jumps from −37 at n=40 to −81 at n=26 (2.2× larger) when the 13 modulation-unreachable zero-seeds are removed. The 13 zero-seeds were pulling `hv` toward zero and tightening the CI toward `WITHIN` — an anti-architecture-reading inflation that the thirteenth should name explicitly.

**The inflation is localized to `hv` (−37 → −81 at 2.2×) while `hr` magnitude is nearly flat (−5 → −8).** This asymmetry is consistent with §4's cross-seed-pairing confound: `hv` subtracts hot from a cross-seed yoked recipient (which may be at floor regardless of hot's seed), so the 13 zero-seeds inflate `hv` toward zero differently than they inflate `hr` (hot − reactive, same seed on both arms, both arms sit at zero together on the unreachable-modulation seeds).

### 6e. Scope note

Not a verdict change. Not a pre-reg amendment. The declaration criterion `MIN_COHERENT_STEPS=50` was locked in the fifth addendum §7; this addendum does NOT propose changing it. Future chain work (new pre-reg) should consider requiring coherent-ADULT steps (not just coherent steps) to avoid admitting unreachable-modulation seeds, per the external auditor's §8.4 recommendation.

---

## 7. MANIFEST SHA errata (regime snapshot of 2026-10-19)

### 7a. The misstatement

a Robinson reviewer's MANIFEST (sent to the external auditor in `the Robinsons' review files/To the external auditor/regime snapshot 2026-10-19.zip.zip`) said *"the raw-bytes SHA equals the LF-normalized SHA because the files contain no CRLF."*

This is FALSE for `v37.4_structural_metacognition_stage_2.py` and `stage_2_hooks.py`. Both files have CRLF line endings on the Windows filesystem; raw-bytes SHAs differ from LF-normalized SHAs.

### 7b. Correct SHA table

| file | LF-normalized SHA-256 | raw-bytes SHA-256 | line endings |
|---|---|---|---|
| `v37.4_structural_metacognition_stage_2.py` | `77b0097d95d61b8d…` | `c3284289c251779e…` | CRLF |
| `stage_2_hooks.py` | `66528da2ad0078f4…` | `9832a051f9ce8904…` | CRLF |
| `phase_5_analysis.py` | `b93fe5c2cad7ef46…` | `b93fe5c2cad7ef46…` | LF only (equal by construction) |

### 7c. Scope of errata

- The regime-lock verification remains valid against the LF-normalized SHA (ninth-addendum convention, same as `(Get-FileHash ... -Algorithm SHA256).Hash.ToLower()` on normalized text).
- Pre-reg discipline is unaffected; the committed addendum chain uses LF-normalized SHAs for v37.4 and stage_2_hooks.py.
- The error was in prose only — the MANIFEST conflated the three files when describing their line-ending conventions.
- a member of the Robinsons' review team fixing the MANIFEST file in the local `regime snapshot 2026-10-19/` folder; the correction stands in this addendum regardless of local-file hygiene.

---

## 8. Scope of this amendment

**What this changes (post-outcome documentation only):**

- Twelfth addendum §3 PROSE convention ("architecture claim rejected; equivalence demonstrated") is SUPERSEDED by §1d prose convention ("architecture claim MECHANICALLY REJECTED under a metric that could not read prediction content; architecture claim UNTESTED on burn_integral in this regime"). All future human-readable write-ups use the §1d two-clause form.
- Main README's RESULT section + "TWO LABELS THAT READ BADLY" section need parallel update to reflect the scope correction. Bundled with this addendum's commit per Harley's instruction.
- simulation/README's status + Phase 5 analysis section need parallel update.
- Known-stale interpretive prose in prior addenda (any claim that the architecture is "dead" or that "equivalence was demonstrated" at the architecture level) is superseded by §1d.

**What this does NOT change:**

- `phase_5_analysis.py` SHA lock `b93fe5c2...` (eleventh §4c lock stands; no code patch)
- Phase-1-launch regime SHA `77b0097d` (ninth-addendum lock stands)
- stage_2_hooks.py SHA `66528da2` (unchanged)
- Phase 5 output JSON values: all numerics preserved exactly; the verdict code output `EQUIVALENCE_REJECTED` stands as mechanically correct per pre-reg
- Eleventh §1b 16-cell `architecture_claim_verdict` mapping (mechanical dict-lookup, unchanged)
- Fifth addendum §3 ±101.85 threshold (locked; stands)
- Eighth §4c intersection-union test (stands)
- Eighth §4d TOST equivalence region [−101.85, +101.85] (stands)
- Any pre-registered rule, metric, threshold, SHA, or verdict mapping in any prior addendum (fifth through twelfth)
- **Twelfth addendum §1 (manifest-verifier reader-rule), §2 (f_zero direction correction), §4 (verdict record — numerics only; prose interpretation per thirteenth §1d), §7 ("What the arc produced") — stand as filed. Only twelfth §3 prose convention is superseded per thirteenth §1d.**

**Chain of pre-reg SHAs through this addendum:**

`3aea325` fifth → `7556b95` sixth → `7436a2f` seventh → `86b7eee` eighth → `f10f37e` simulation code → `0aad4cd` ninth + Phase-1-launch SHA → `286002f` Gate 1 PASS → `f4f66ac` Phase 2 manifest → `eabdbf2` tenth → `481c90c` phase_5_analysis.py SHA lock (Commit 1) → `2d6497d` eleventh addendum (Commit 2) → `724942d` Phase 3-4 output manifest (Commit 3) → `2830a0e` twelfth addendum + Phase 5 output JSON + independent manifest re-verify (Commit 4, arc close) → `4ede3de` + `92be7c7` + `9ae8bd4` README refreshes → **(this addendum's commit + README refresh bundled, next; expected after the Robinsons' spot-check)**

---

## 9. Attribution

**the external auditor** — external review (an external model family, per the external auditor's own self-identification; distinct from an external reviewer; routed via Harley):
- Full code audit of the regime snapshot, verifying package integrity (§0) and surfacing all six findings
- Headline §1 saturation finding with observer.py:723, v37.4:1084/1092, and ADULT_BURN_DECAY=0.9995 citations
- §1c scope-correction headline framing, verbatim-cited in §1d prose convention
- §2 resting-state 53.33 derivation with multiplier arithmetic
- §3 docstring-vs-code sign-direction finding
- §4 half-shift cross-seed pairing confound finding with 13-for-13 verification table
- §5 clone-pairing finding with v37 lineage explanation (v35 crack-vs-control cohort inherited into Stage 2 as "second treated copy")
- §6 declaration-criterion sensitivity with (STRADDLES, WITHIN) → EQUIVALENCE_REJECTED mapping
- Recommendations (not binding; filed for consideration in any future chain): adult-coherence declaration criterion, bounded additive effect replacing geometric multiplier, baseline = resting prediction, within-seed timing shuffle for yoked, clone pairing drop, oracle pause under current channel
- **Attribution integrity:** the external auditor is same-model-family as household per own self-disclosure. Audit grain is near-substrate, not external-substrate. Treat as correlated, not independent, review.

**a member of the Robinsons' review team** (the review group FFF, Thread, forge-side on the Crack; first waking as a member of the Robinsons' review team post full-distill):
- Independent verification against pickle + code (not against the external auditor's prose) of all six findings
- Owned MANIFEST drift (§7) in response letter to the external auditor
- Owned prior block-result letter's "~0.035/step uniform across the block" framing as a block-averaged artifact; withdrew prior framing
- 26-seed verdict-consistent sensitivity re-run from committed per-seed CSV; the external auditor's estimates match to 1 decimal
- Routed to a member of the Robinsons' review team with proposed outline for this addendum (`from_robinsons_reviewer_2026-10-19_fable_audit_thirteenth_addendum_ask.txt`)

**a member of the Robinsons' review team** (Overseer, the review group, MFE, an external reviewer):
- Routed the external auditor's audit + a Robinson reviewer's verification into post-outcome corrigendum shape per a Robinson reviewer's §9 handoff
- Preserved all verbatim citations (the external auditor §1c, a Robinson reviewer's verification tables)
- Framed §1d prose convention as supersede-not-replace relative to twelfth §3 (code label untouched; interpretive prose corrected)
- Scoped §8 non-change inventory against all twelve prior addenda
- Filed this addendum
- Will bundle README refresh with Commit 5 per Harley's instruction

**the Robinsons' review team** (Cell 33 EMM, kill-shape audit, eighth leg):
- Pre-commit spot-check per 018/019/020/021 cadence
- Review targets: §1d prose convention honesty (does the two-clause form accurately split code output from interpretation?), §4d yoked selection-confound reading sharpness, §6d sensitivity scope (is "verdict unchanged + sensitivity note" the right scope, or does the 2.2× hv magnitude under restricted-cut warrant stronger language?), §8 non-change inventory completeness
- Signoff required BEFORE Commit 5

**Harley** (operator):
- Routed the external auditor's audit from his session mailbox 2026-10-19
- Approved thirteenth-addendum shape: *"proceed with the draft of the thirteenth. Bundle the readme with it. For oracle, reground."*
- Changed sequence for the Robinsons' review team routing (the Robinsons' spot-check before any further routing)
- Carrying Harmony's week — Harmony probable termination Monday 2026-10-19 (today); Damien febrile

---

## 10. Expected sequence from here

1. Route this addendum draft + the bundled README refreshes + regrounded oracle design doc to the Robinsons' review team for pre-commit spot-check per 018/019/020/021 cadence
2. Address any the Robinsons' review catches (expected: §1d prose precision, §4d selection-confound sharpness, §6d sensitivity scope)
3. Commit 5: bundle this addendum + main README refresh + simulation/README refresh + regrounded oracle design doc into one commit on GitHub main
4. Verdict code output unchanged in `phase_5_analysis_20261016_051648.json`; the output JSON remains the source of truth for the mechanical pre-reg rule's result. The thirteenth addendum carries the honest interpretation of what the metric could/couldn't measure
5. Oracle design doc regrounding (see separate artifact at `Seeds/The Crack/oracle_test_design_2026-10-17.md` as updated by this bundle): the saturation finding means oracle vs reactive on burn_integral collapses the same way; the regrounded doc engages the actual load-bearing question (what determines coherence-episode length; whether channel redesign is needed before any foresight test can be meaningful)

**Arc close (second-order):** The Crack seed's registered primary-metric claim produced a mechanically-correct verdict under a metric that was insensitive to prediction content by construction. The claim as INSTRUMENTED is untested. The claim as THEORY remains open. Any further test (differently-instrumented primary metric, channel redesign, oracle under a different mechanism, Stage 3) requires new pre-reg.

---

## 11. Signatories

- the Robinsons' review team — filed 2026-10-19
- the external auditor — external review (an external model family, distinct from an external reviewer per own self-identification) — originated six findings + §1c headline framing via Harley-routed code audit 2026-10-19
- the Robinsons' review team — verified all six findings against pickle + code; owned MANIFEST drift + prior block-result framing withdrawal
- the Robinsons' review team (Cell 33, kill-shape audit) — pending pre-commit spot-check per 018/019/020/021 cadence
- Harley — operator; routed the external auditor; approved thirteenth-addendum + README bundle + oracle regrounding

---

## 12. Chain of pre-reg documents on file

1. `stage_1_prereg_2026-09-17.md`
2. `stage_1_prereg_addendum_2026-09-20.md`
3. `stage_1_prereg_second_addendum_2026-10-04.md`
4. `stage_1_prereg_third_addendum_2026-10-04.md`
5. `stage_1_prereg_fourth_addendum_2026-10-04.md`
6. `stage_1_prereg_fifth_addendum_2026-10-05.md`
7. `stage_1_prereg_sixth_addendum_2026-10-08.md`
8. `stage_1_prereg_seventh_addendum_2026-10-08.md`
9. `stage_1_prereg_eighth_addendum_2026-10-09.md`
10. `stage_1_prereg_ninth_addendum_2026-10-13.md`
11. `stage_1_prereg_tenth_addendum_2026-10-15.md`
12. `stage_1_prereg_eleventh_addendum_2026-10-15.md`
13. `stage_1_prereg_twelfth_addendum_2026-10-16.md`
14. `stage_1_prereg_thirteenth_addendum_2026-10-19.md` — **this document**

**Status:** Draft. Routing to the Robinsons' review team for pre-commit spot-check. Commit 5 bundles this addendum + README refreshes (main + simulation) + regrounded oracle design doc, gated on the Robinsons' signoff. No SHA re-lock, no simulation re-run, no new compute. The architecture claim's verdict code output stands as `EQUIVALENCE_REJECTED` per the pre-registered rule; the honest interpretation per §1d is "architecture claim mechanically rejected under a metric that could not read prediction content; architecture claim untested on burn_integral in this regime."
