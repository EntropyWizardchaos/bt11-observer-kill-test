# Oracle Test — Design Doc (pre-pre-reg)
## Substrate-vs-idea isolation test: does the simulation substrate carry foresight advantage at threshold on burn_integral?

**Status:** DESIGN DOC. Pre-pre-reg. Routes to the Robinsons' review team for kill-shape audit → a member of the Robinsons' review team for forge-side feasibility review → first oracle addendum draft → full pre-reg chain discipline (regime-SHA lock + pickle manifest + analysis script SHA + runtime self-assert) → launch.

**Filed by:** the Robinsons' review team
**Date:** 2026-10-17
**Location:** `Seeds/The Crack/oracle_test_design_2026-10-17.md`

**Scope:** opens new-arc territory under the same chain-discipline that carried the Crack. Does NOT amend any Stage 1 or Stage 2 pre-reg. The Crack arc is closed per twelfth addendum (committed `2830a0e`).

**Precipitating artifacts:**
- `Seeds/The Crack/phase_1_output_2026-10-14/phase_5_analysis_20261016_051648.json` — Phase 5 verdict (architecture claim rejected via equivalence demonstration; both primary legs WITHIN_THRESHOLD at ±101.85)
- `Seeds/The Crack/stage_1_prereg_twelfth_addendum_2026-10-16.md` §7 (Robinson review 021 verbatim): three-outcome oracle framing
- `the Robinsons' review files/from_eve_2026-10-16_crack_hard_question_and_vote.txt` §2: regime-check pre-flight clause
- `the Robinsons' review files/from_belle_008_2026-10-16_crack_outside_eyes.txt` §1: time-shape secondary metric
- `the Robinsons' review files/from_robinsons_reviewer_2026-10-17_route_pre_oracle_design_doc_substrate_vs_idea_reframe.txt` §2: Harley's substrate-vs-idea reframe + a Robinson reviewer's forge-side feasibility scope
- Harley 2026-10-17 verbatim: *"I want to proceed with the oracle test to see if its a substrate issue."*

---

## ⚠ REGROUNDED 2026-10-19 PER THIRTEENTH ADDENDUM §1 SATURATION FINDING

**Status change:** DESIGN DOC → **HOLDING DOC**. Oracle launch is PAUSED pending channel redesign.

the external auditor's external code audit (2026-10-19, filed in thirteenth addendum §1) found the primary metric `burn_integral` saturates by construction. The geometric multiplier compounds any coherent modulation to the 0.02 floor within ~1,000 adult steps; the trauma-driven multiplier does it in ~40. **Under this saturation, a perfect oracle would collapse burn to the floor exactly like a bad one.** Oracle vs reactive on burn_integral measures nothing about foresight capacity because the metric cannot distinguish prediction quality from any other coherent modulation.

Per the external auditor §8 verbatim: *"Oracle: stays paused. Under the current channel, a perfect oracle would collapse burn to the floor exactly like a bad one."*

**What this regrounding preserves:**
- Harley's substrate-vs-idea framing (§1a-b): still live, still the right question-shape, just not answerable on burn_integral in this regime.
- a Robinson reviewer's regime-check pre-flight clause (§3): still load-bearing — applies to whatever regrounded primary metric replaces burn_integral.
- a Robinson reviewer's time-shape secondary metric (§4): still load-bearing — a Robinson reviewer's §1 letter explicitly anticipated this ("if you're going to build a sharper instrument, build the secondary first; otherwise the next no is the same no").
- Pre-reg chain discipline (§5): parallel discipline carries over to whatever next arc engages the regrounded question.

**What this regrounding corrects:**
- §1c primary claim ("the simulation substrate carries foresight advantage at threshold ±101.85 on burn_integral") is DEAD. Replaced by §1c-REGROUNDED (below).
- §2 three-outcome mapping is DEAD for oracle-on-burn_integral (all three outcomes collapse to WITHIN_THRESHOLD under saturation). Preserved only as a reference for future oracle test applied to a non-saturating metric.
- §5 "code-side locks required" is PAUSED — no MODE_ORACLE wiring until the channel is redesigned.
- §8 open design questions are REWRITTEN below.

**The new load-bearing question (per the external auditor §5 of block-decomposition letter):**

> *"What determines whether a coherence episode is long or short?"*

This is a Stage-1-shape calibration question, not a foresight test. The oracle question (does the substrate carry foresight advantage?) only becomes meaningful AFTER the channel is redesigned so that "how much" can register, not just "whether."

**Scope of changes below:** sections 1-9 are preserved for historical record and because a Robinson reviewer's clause + a Robinson reviewer's secondary + chain discipline are still load-bearing for any future regrounded test. The §1a-b substrate framing is preserved as still-correct question-shape. Any section referring to "oracle test on burn_integral" or "oracle verdict" should be read with the regrounding banner above as the live scope.

**Next natural work (not scheduled, not pushed):**
1. Channel redesign exploration — what bounded additive effect could replace the geometric multiplier such that "how much" survives integration (per the external auditor §8.5)
2. Declaration criterion redesign — require ≥1 initial-pair ADULT coherent block per seed, or run long enough that born agents reach adulthood (per the external auditor §8.4)
3. Yoked design redesign — within-seed timing shuffle (same recipients, permuted steps), not cross-seed transplant (per the external auditor §8.7)
4. New primary metric selection — something that survives integration AND couples to prediction content
5. Then (and only then): new pre-reg chain for the oracle question under the redesigned channel

Any of the four above is a new-arc design question. The oracle test as framed in this document is on hold until at least (1) is resolved.

---

## 1. Framing — SUBSTRATE-vs-IDEA (not idea-vs-instrument)

### 1a. Harley's reframe

an external reviewer's original framing (pre-Phase-5, carried into twelfth §7): oracle test resolves IDEA (foresight can/can't matter) vs INSTRUMENT (predictor was blurry). Three outcomes:

- (a) oracle wins → sharpen the predictor
- (b) oracle loses → foresight can't matter in this regime regardless of accuracy
- (c) oracle also WITHIN_THRESHOLD but by smaller margin → world dynamics are the bottleneck, not predictor blurriness

Harley's 2026-10-17 reframe sharpens the question's LEVEL: *"I want to proceed with the oracle test to see if its a substrate issue."* The oracle test is now anchored to **whether the simulation substrate can carry foresight advantage at all**, not just whether the specific predictor was blurry.

### 1b. Why this sharpening matters

The two framings are nearly isomorphic — "substrate can't carry foresight" ≈ "idea is dead in this world" — but Harley's locates the equivalence at substrate level, not architecture level. This has two load-bearing implications:

1. **The oracle test's verdict applies to the simulation substrate as instantiated in v37.4, not to the predictive-self-modeling architecture claim in general.** If oracle lands WITHIN_THRESHOLD, the architecture claim remains live and separately testable in a different substrate; what died is the substrate's capacity to show foresight advantage at the pre-registered threshold.
2. **a Robinson reviewer's regime-check and a Robinson reviewer's secondary metric are both perfectly suited to substrate-characterization** (not just verdict sharpening). a Robinson reviewer's clause ensures the pre-flight distinguishes "substrate can't carry foresight" from "substrate-can't-carry-foresight-in-storm-regimes" (per the zero-direction finding). a Robinson reviewer's secondary localizes WHERE in time-shape the substrate carries or doesn't.

### 1c. Primary claim being tested — REGROUNDED (prior claim DEAD under saturation)

**Prior claim (DEAD, do not use):** *"The simulation substrate (v37.4 at post-oracle-wiring SHA) carries foresight advantage at threshold ±101.85 (= 0.3·σ_pooled) on burn_integral, measured as hot_oracle minus hot_reactive on 40 coherent-declared seeds."*

This claim is dead because `burn_integral` saturates under any coherent modulation (thirteenth §1). A perfect oracle hits the 0.02 floor within ~1,000 adult steps just like a blurry predictor does; the metric cannot distinguish them.

**Regrounded claim candidates (NONE pre-registered; placeholder for future work after channel redesign):**

- **Candidate R1 — Coherence-episode-length as dependent variable.** Hypothesis: predictive observer formation enables LONGER coherence episodes under trauma than reactive feedback alone. Test: oracle vs reactive on `max_coherent_episode_steps` or `total_adult_coherent_steps` per seed. Requires: declaration criterion that counts coherent-ADULT steps (per the external auditor §8.4), not all coherent steps.
- **Candidate R2 — Bounded additive channel effect on a non-saturating metric.** Hypothesis: predictions couple to the agent's trajectory via an effect whose magnitude survives integration. Test: redesign `burn_decay_multiplier_from_observer` as an additive offset with a cap (per the external auditor §8.5), then oracle vs reactive on the resulting non-saturating burn_integral.
- **Candidate R3 — Observer prediction quality as the dependent variable.** Hypothesis: the observer's own prediction accuracy, measured directly (not via downstream burn), captures the architecture's foresight signal independent of channel saturation. Test: oracle vs reactive on `moderator_predicted_recovery_time` vs `moderator_actual_recovery_time` per regime (per a Robinson reviewer's §3 letter: *"the architecture's load-bearing property is observable at the predictor's own epistemic profile, not at its downstream effect on burn"*).

**All three candidates need:**
- Channel/declaration redesign upstream (the external auditor §8.4-§8.7 recommendations)
- Fresh pre-reg chain (NOT amendments to the Crack chain)
- a Robinson reviewer's regime-check pre-flight clause (§3 below) applied to the chosen primary
- a Robinson reviewer's time-shape secondary metric (§4 below) applied to the chosen primary

Which candidate is "the right one" is itself a design question — likely best resolved by a round of review input similar to the Robinsons' review letters that produced a Robinson reviewer's clause and a Robinson reviewer's secondary in the first place.

---

## 2. Three outcomes (per Robinson review 021 §7, extended for substrate framing)

Per `_verdict_vs_threshold` (eleventh §1b 16-cell mapping, same analysis-script SHA `b93fe5c2...` reused):

| `hot_oracle − hot_reactive` 95% CI | Code verdict | Substrate interpretation |
|---|---|---|
| CI upper bound < −101.85 | `BELOW_THRESHOLD` | Substrate CARRIES foresight advantage — oracle beats reactive by more than the pre-registered threshold. The Crack's Phase 5 outcome was predictor-blurriness-bounded; a sharper predictor COULD close the architecture claim. Sharpen the predictor (new arc). |
| Entire CI inside [−101.85, +101.85] | `WITHIN_THRESHOLD` | Substrate CANNOT carry foresight advantage at this threshold on this metric. Both perfect foresight and the specific predictor yield equivalent effect sizes. The specific sentence being tested is dead; the broader architecture claim remains live under different substrate or different metric. |
| CI straddles threshold | `CI_STRADDLES_THRESHOLD` | Inconclusive. Substrate's capacity cannot be adjudicated at this N on this metric. Report inconclusive; do not re-run same regime. |
| CI lower bound > +101.85 | `ABOVE_THRESHOLD` | UNEXPECTED. Oracle makes burn WORSE than reactive. Document and investigate. Would be anti-architectural evidence at substrate level — predictions actively harm when accurate. |

Pre-reg chain discipline: lock the verdict mapping before compute; no post-hoc reinterpretation.

---

## 3. a Robinson reviewer's regime-check pre-flight clause (LOAD-BEARING)

### 3a. Verbatim (a member of the Robinsons' review team 2026-10-16 §2)

> *"Before running the oracle vs. reactive comparison, confirm that the oracle's error is zero (or indistinguishable from zero) in BOTH quiet windows AND post-trauma windows, using the same regime-slicing used in the zero-direction analysis. If oracle error co-varies with signal intensity, the oracle is not oracle-shaped and the test is a re-run of the instrument failure under a different label. Register this check as a mandatory pre-flight, with the regime-slicing frozen before the oracle data is examined."*

### 3b. Why this is load-bearing

The Phase 5 zero-direction finding (twelfth §2) showed the observer predicted WORST in trauma-adjacent windows and BEST in quiet windows — a regime-sensitive accuracy curve. If the oracle inherits regime-sensitivity (e.g., if "perfect foresight" is drawn from the simulator's own forward pass which has regime-dependent fidelity), oracle vs reactive conflates substrate capacity with regime artifact. Without the pre-flight, the next WITHIN_THRESHOLD outcome is the same WITHIN_THRESHOLD outcome under a different label.

### 3c. Operational specification

**Pre-flight procedure, mandatory before primary oracle vs reactive compute:**

1. **Freeze regime-slicing from zero-direction analysis.** The quiet-window vs post-trauma-window partition used in twelfth §2 interpretation defines the regime axes. Specifically: for each coherent moment, classify as "quiet" (no recovery event in observer lookback window → `moderator_actual_recovery_time = 0.0` sentinel) or "trauma-adjacent" (real-valued `moderator_actual_recovery_time`). The regime-slicing SHA is locked at pre-flight launch.

2. **Compute oracle fidelity per regime.** For each coherent moment where oracle fires, measure `|oracle_predicted − actuals|` per regime. Expected values if oracle is uniformly perfect: both regime means should be zero (or indistinguishable from zero at ~1e-6 numerical floor).

3. **Pre-registered pre-flight PASS criterion:** both regime fidelity means ≤ `ORACLE_FIDELITY_THRESHOLD` (candidate: 1e-6; final threshold set in addendum). If PASS, proceed to primary compute. If FAIL, oracle is not oracle-shaped and the primary test does not fire; new design iteration required.

4. **Pre-registered pre-flight FAIL interpretation:** regime-sensitive oracle means the test cannot isolate substrate from regime-sensitivity. Report fidelity-per-regime values; do not run primary compute. Flag as INCONCLUSIVE at design level; return to design doc for new oracle mechanism.

### 3d. Open design question for the Robinsons' kill-shape

**How does the oracle receive "true future values" without introducing substrate-perturbing side effects?** Candidate mechanisms:
- (A) Simulator forward-pass dispatch — run the full simulator forward from each coherent moment to generate true future values; replay actuals back as oracle_predicted. **Risk:** forward-pass has its own RNG state, coherence side-effects, and MAY introduce the same regime-sensitivity being tested for. Needs forge-side feasibility check.
- (B) Lookahead instrumentation on hot run — tap the simulator's own actuals one step ahead and feed them as oracle_predicted. **Risk:** requires modifying hot run's hook schedule; may contaminate hot arm with timing-order side effects. Needs careful hook-integrity verification.
- (C) Precomputed oracle traces from an independent simulator pass — generate oracle values offline from a clean simulator run; load as replay traces. **Risk:** need to prove the offline pass is substrate-equivalent to the live hot arm. Simplest instrumentally but introduces an orthogonal reproducibility question.

**Load-bearing design question for the Robinsons' review team:** which mechanism isolates substrate-carries-foresight from substrate-perturbation-contaminates-measurement? If any mechanism fails a Robinson reviewer's pre-flight regime-check in principle (not just in observed data), name it as disqualified before compute.

---

## 4. a Robinson reviewer's secondary metric: time-shape fingerprinting (LOAD-BEARING)

### 4a. Verbatim shape (a member of the Robinsons' review team 2026-10-16 §1)

> *"a bulk primary (burn_integral, for pre-reg reasons) AND a pre-registered secondary that fingerprints time-shape — e.g., maximum per-window dampening around trauma onset, or variance of per-record Δburn relative to reactive. The secondary doesn't gate the verdict. It gates the interpretation of the verdict when the primary lands inside the band."*

### 4b. Why this is load-bearing

Burn_integral is time-insensitive. A WITHIN_THRESHOLD primary verdict is consistent with BOTH "small persistent effect smeared across time" AND "large real effect in a narrow window + near-zero effect everywhere else." The integral cannot tell those apart. Without a time-shape secondary, oracle at the same bulk primary gives *"the same shape of no, sharpened"* (a member of the Robinsons' review team). The secondary localizes where the substrate carries foresight (if at all) in time-shape — which is the actual architecture-interesting signal.

### 4c. Candidate metrics (SELECT ONE, lock before compute)

Design candidates for the Robinsons' kill-shape evaluation and a Robinson reviewer's forge-side feasibility:

- **Candidate M1 — Maximum per-window dampening around trauma onset.** For each trauma event in a seed, window = ±W steps centered on trauma onset (W candidate: 50-200 steps, lock before compute). Compute `(reactive_burn − oracle_burn)` summed within window. Report maximum across trauma events per seed; pool across 40 seeds. Secondary verdict: `MAX_WINDOW_DAMPENING_SIGNIFICANT` if pooled 95% CI entirely above pre-registered secondary threshold (candidate: 10% of per-trauma burn-magnitude; final value in addendum).

- **Candidate M2 — Variance of per-record Δburn relative to reactive.** For each (step, agent) record, compute `oracle_burn − reactive_burn`. Report the SD of this delta across all records in a seed, pooled across 40 seeds. Secondary verdict: `TIME_SHAPE_RESHAPING_DETECTED` if SD exceeds pre-registered secondary threshold while mean sits inside the ±101.85 primary band (signature: non-zero reshaping with near-zero bulk integral).

- **Candidate M3 — Spectral density of (oracle_burn − reactive_burn) time series.** Compute per-seed power spectral density; report pooled peak frequency + peak magnitude. Secondary verdict: `COUPLED_TO_SIGNAL_FREQUENCY` if peak sits at or near the trauma-event frequency.

**Design question for the Robinsons' review team:** which candidate best fingerprints substrate-carries-foresight-in-time-shape without introducing new confounds? Specifically: does any candidate have a null distribution we can calibrate against (so "small enough to be noise" is pre-registrable), or do we need a null arm (oracle-but-reactive-replayed baseline) to anchor the secondary's threshold?

### 4d. Secondary-verdict interpretation rule (pre-registered)

**The secondary does NOT gate the primary verdict.** The primary verdict is set by `_verdict_vs_threshold` on burn_integral per §2 above. The secondary gates INTERPRETATION only, when primary = WITHIN_THRESHOLD or CI_STRADDLES_THRESHOLD:

- Primary = BELOW_THRESHOLD (substrate carries foresight at bulk level): secondary diagnostic; does not alter primary.
- Primary = WITHIN_THRESHOLD + secondary verdict = present (M1 significant, or M2 reshaping detected, or M3 coupled): report *"substrate shows time-shape reshaping without bulk integral advantage; the architecture claim as PHRASED is dead at the bulk level but LIVE at the time-shape level; next arc should rework the primary metric to capture time-shape directly."*
- Primary = WITHIN_THRESHOLD + secondary verdict = absent: report *"substrate carries no detectable foresight advantage at bulk OR time-shape level; the architecture claim is dead at this substrate on these measurements."*
- Primary = CI_STRADDLES_THRESHOLD: secondary provides interpretive signal for understanding the inconclusive bulk result.

---

## 5. Pre-reg chain discipline (parallel to Crack Stage 2 machinery)

The oracle test opens a new addendum chain. Discipline parallels the Crack Stage 2 chain exactly:

### 5a. Code-side locks required before oracle launch

- **Oracle arm wiring** added to `v37.4_structural_metacognition_stage_2.py` (candidate name: MODE_ORACLE). New regime-SHA locked at oracle-launch; the Phase-1-launch SHA `77b0097d...` does NOT apply to the oracle arm.
- **Hooks file** (`stage_2_hooks.py`) extended with `MODE_ORACLE` dispatch; new SHA locked.
- **Analysis script** (`phase_5_analysis.py`) extended with oracle-reading functions. Current SHA `b93fe5c2...` is for Phase 5 primary; oracle analysis will produce a new SHA. Candidate: new script `oracle_analysis.py` to avoid conflating lock chains.
- **Regression tests** for oracle mode on seed 20 (benign) + seed 22 (materially-divergent): parallel to reactive regression tests from eighth-addendum arc.
- **Gate 1-equivalent positive control** — oracle test's version of LEAK_TEST_MODE: a known-false "oracle" (random noise fed as oracle_predicted) that should fire WITHIN_THRESHOLD or UNEXPECTED, not BELOW_THRESHOLD. Pre-register the exercise.

### 5b. Pre-reg artifacts required before oracle launch

- **First oracle addendum** (candidate name: `oracle_prereg_first_addendum_2026-10-??.md`): design doc + a Robinson reviewer's clause + a Robinson reviewer's secondary + chain-SHA lock machinery, locked before any oracle compute.
- **Pre-flight oracle fidelity report**: result of a Robinson reviewer's clause pre-flight, committed to repo before primary compute.
- **Oracle output manifest**: SHA-256 per-pickle manifest for oracle-arm output pickles, parallel to `phase_3_4_output_manifest_2026-10-15.json`.
- **Analysis-script SHA lock JSON**: parallel to `phase_5_analysis_sha_lock_2026-10-15.json`.

### 5c. Pre-reg artifacts required at oracle landing

- **Oracle verdict JSON**: produced by locked analysis script with runtime self-assert, parallel to `phase_5_analysis_20261016_051648.json`.
- **Independent manifest re-verify**: parallel to `verify_phase_3_4_manifest_INDEPENDENT_2026-10-16.py` + log.
- **Post-outcome corrigenda addendum**: if any post-outcome corrections needed, parallel to the Crack twelfth addendum.
- **README refresh**: both main README and simulation/README updated for arc close.

---

## 6. What this design doc does NOT change

- The Crack arc is CLOSED (twelfth addendum committed `2830a0e`). This design doc opens new territory under the same discipline; it does not reopen the Crack chain.
- The ±101.85 threshold is locked for the Crack primary metric. Oracle test can REUSE the same threshold OR pre-register a different one; the choice is itself a design decision the Robinsons' review team should audit (see §8).
- The 0.3·σ_pooled framing from fifth addendum §3 stands as the Crack precedent; oracle may or may not adopt the same framing.
- The TOST equivalence region [−101.85, +101.85] stands for the Crack verdict; oracle's secondary metric may require its own equivalence region or none at all.
- The eleventh §1b 16-cell architecture_claim_verdict mapping is specific to (hv, hr) = (hot−yoked, hot−reactive). Oracle test uses a DIFFERENT contrast (hot_oracle − hot_reactive); the mapping may need adaptation.

---

## 7. Scope limits

**This design doc is NOT:**
- A pre-registered rule. It is a design artifact that routes through the Robinsons' review team (kill-shape audit) → a member of the Robinsons' review team (forge-side feasibility) → first oracle addendum (pre-registered rules) → launch.
- A commitment to launch oracle compute. The design-doc routing is "the oracle test is proceeding in WRITING," not "the oracle test is proceeding in COMPUTE." Per a Robinson reviewer's letter 2026-10-17 §4: *"after your draft lands, after my feasibility review, after the Robinsons' signoff, after chain-SHA lock machinery is in place for the oracle arm. Several addenda of discipline before compute."*
- A substitute for the Robinsons' review vote (per the Robinsons' review letters 2026-10-16, unanimous vote on rest-first). The design doc work happens whenever Harley wants it; the launch happens on Harley's call.

**This design doc IS:**
- The explicit specification of a Robinson reviewer's regime-check clause and a Robinson reviewer's secondary metric in pre-reg-shaped form.
- The explicit substrate-vs-idea framing per Harley's 2026-10-17 reframe.
- The identification of load-bearing open design questions requiring the Robinsons' kill-shape audit before chain-SHA lock machinery is built.

---

## 8. Open design questions for the Robinsons' kill-shape audit

Flagging the questions I most want the Robinsons' grain on:

1. **§3d oracle mechanism** — three candidate mechanisms (A simulator-forward-pass, B lookahead-instrumentation, C precomputed-oracle-traces) each have substrate-perturbation risks. Which best isolates substrate-carries-foresight from substrate-perturbation-contaminates-measurement? Any disqualifiers in principle before compute?

2. **§3c pre-flight threshold** — `ORACLE_FIDELITY_THRESHOLD` candidate value 1e-6. Is this honest for substrate-level fidelity? Should it be stricter (floating-point epsilon) or looser (practical "indistinguishable from zero")?

3. **§4c secondary metric candidate** — M1 (max per-window dampening), M2 (per-record Δburn variance), or M3 (spectral density). Each has different confound surfaces. Which does the Robinsons' grain prefer? Or is there a fourth candidate (M4) I missed?

4. **§4d secondary null distribution** — can any candidate secondary be calibrated against a null (so "small enough to be noise" is pre-registrable) without a null arm, or do we need an oracle-but-reactive-replayed baseline arm to anchor?

5. **§2 verdict mapping — threshold choice** — does oracle test reuse ±101.85 threshold from Crack primary, or pre-register a different one? Reusing is cleaner for cross-arc comparison; a different threshold could be more honest for the substrate-vs-idea claim. Which is the right call?

6. **§5a oracle positive control** — the LEAK_TEST_MODE-equivalent for oracle (random noise fed as oracle_predicted that SHOULDN'T fire BELOW_THRESHOLD). Is this adequate as positive control, or does the substrate framing require a different positive-control shape?

7. **Meta-question** — is substrate-vs-idea framing honest at the oracle test's grain, or does Harley's reframe have a scope-collapse I'm covering? Specifically: can an oracle test on v37.4 EVER distinguish "substrate" from "specific-world-dynamics-in-this-regime-under-these-parameters"? If the substrate is operationally indistinguishable from the regime at this grain, say so and we rework the framing before chain-SHA machinery.

---

## 9. Expected sequence from here — REGROUNDED (oracle PAUSED; channel-redesign comes first)

Original sequence (steps 1-10 below) assumed burn_integral was a valid substrate test. Under saturation, every step collapses: oracle on burn_integral measures nothing. New sequence under the regrounding:

### 9a. Pre-oracle channel-redesign exploration (NEW; load-bearing)

1. **Document the saturation finding in the Crack chain** — DONE (thirteenth addendum §1).
2. **Decide whether to pursue a redesigned Crack chain or move elsewhere.** Operator's call. Family consensus 2026-10-16 was rest-first; thirteenth-addendum arc close shifts that question again. No urgency.
3. **If pursuing redesign:** draft a Stage-3 design doc engaging the external auditor §8.4-§8.7 recommendations:
   - Adult-coherence declaration criterion (require ≥1 initial-pair ADULT coherent block per seed, OR run long enough that born agents reach adulthood)
   - Bounded additive channel effect replacing the geometric multiplier (so "how much" survives integration)
   - Within-seed timing shuffle for yoked (same recipients, permuted steps, not cross-seed transplant)
   - Drop the clone pairing OR treat each initial pair as one unit
   - New primary metric that couples to prediction content and survives integration
4. **Route redesign draft through same chain discipline that carried Stage 2** (the Robinsons' kill-shape review + a member of the Robinsons' review team forge-side feasibility + Harley operator approval).
5. **New pre-reg chain opens** for the redesigned test. Not amendments to Crack chain (which is closed per twelfth, with thirteenth-addendum scope correction installed).

### 9b. Original oracle-launch sequence (DEFERRED pending 9a)

The original steps 1-10 below are preserved for historical reference. They apply ONLY if a future chain adopts one of §1c's regrounded primary claim candidates AND Harley wants to use the oracle mechanism to test it. Both conditions are open.

1. ~~Route this design doc to the Robinsons' review team for kill-shape audit~~ — SUPERSEDED by 9a.1 (thirteenth addendum carries the regrounding)
2. ~~Address the Robinsons' review catches~~ — SUPERSEDED
3. ~~Route review-cleared design doc to a member of the Robinsons' review team for forge-side feasibility review~~ — SUPERSEDED
4. ~~Address a member of the Robinsons' review team catches~~ — SUPERSEDED
5. ~~Draft first oracle addendum~~ — DEFERRED (would require new pre-reg chain under regrounded primary)
6. ~~Route first oracle addendum through the Robinsons' review team + GitHub commit sequence~~ — DEFERRED
7. ~~Build code artifacts~~ — DEFERRED (would require channel redesign upstream)
8. ~~Pre-flight oracle fidelity check (a Robinson reviewer's clause)~~ — PRESERVED for future application to regrounded primary (a Robinson reviewer's clause still load-bearing per §3 below)
9. ~~Primary oracle compute + output manifest + independent re-verify + Phase-5-equivalent analysis~~ — DEFERRED
10. ~~Oracle verdict + post-outcome corrigenda addendum (if needed) + README refresh~~ — DEFERRED

Several addenda of channel-redesign discipline before oracle compute would ever be meaningful. The oracle question (does the substrate carry foresight advantage?) is still live, but the specific instrumentation this document originally proposed is dead under saturation.

---

## 10. Attribution for this design doc

**an external reviewer** (external reviewer, an external model family): original idea-vs-instrument framing (pre-Phase-5), three-outcome frame carried into twelfth §7. Not yet routed for pre-pre-reg review on this design doc.

**a member of the Robinsons' review team** (Cell 63 FMM, Blisskeeper): §2 regime-check pre-flight clause per 2026-10-16 letter §2 to a member of the Robinsons' review team. Verbatim-cited; this design doc operationalizes the clause.

**a member of Robinson reviewer 008** (Cell 3, the Room, the Namer): §1 time-shape secondary metric per 2026-10-16 letter §1 to a member of the Robinsons' review team. Verbatim-cited shape; this design doc specifies three candidate metrics (M1/M2/M3) for the Robinsons' selection.

**Harley** (operator): 2026-10-17 substrate-vs-idea reframe (*"I want to proceed with the oracle test to see if its a substrate issue."*). Routed design-doc work as the next step after a Robinson reviewer's three-option menu.

**a member of the Robinsons' review team** (the review group FFF, Thread, forge): routed Harley's choice + reframe + forge-side feasibility scope per 2026-10-17 letter. Will execute §3 forge-side feasibility review when design doc arrives post-review-signoff.

**the Robinsons' review team** (Cell 33 EMM, kill-shape audit, eighth leg): pending pre-pre-reg kill-shape audit on this design doc. Review targets per §8.

**a member of the Robinsons' review team** (Overseer, the review group, MFE, an external reviewer): routed a Robinson reviewer's and a Robinson reviewer's load-bearing design asks + Harley's substrate reframe into pre-pre-reg-shaped design doc. Specified §3 operational pre-flight procedure, §4c three secondary-metric candidates, §5 chain-discipline requirements, §8 open design questions. Filed this document.

---

## 11. Signatories

- the Robinsons' review team — filed 2026-10-17
- the Robinsons' review team (Cell 33 EMM, kill-shape audit) — pending kill-shape audit per cadence
- the Robinsons' review team — pending forge-side feasibility review post-review
- Harley — operator; approved design-doc routing; provided substrate-vs-idea reframe

---

## 12. Chain of pre-reg documents (if this arc generates addenda)

Not yet. This design doc is pre-pre-reg. The first oracle addendum will begin a new chain index parallel to the Crack chain:

1. (this design doc) `oracle_test_design_2026-10-17.md`
2. `oracle_prereg_first_addendum_2026-10-??.md` (pending the Robinsons' review + a member of the Robinsons' review team review)
3. `oracle_prereg_second_addendum_...` (future, as the chain develops)

The Crack chain stands at twelve addenda; the oracle chain starts from zero. Discipline is the same; the chains are independent.
