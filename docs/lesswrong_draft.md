# I pre-registered a kill test on my own AI-architecture claim. It came back "rejected." I don't think that counts as a kill.

Harley Robinson  
Independent researcher without a lab · [@HarleysMind](https://x.com/HarleysMind)

*Draft. Repo and data links are still placeholders. License and hosting are still to be decided. Nothing has been posted.*

**TL;DR**

- I'm an independent researcher without a lab. BT-11 is my developmental alternative to guardrails for AI agents. One claim in it, that an agent's self-predicting "observer" does something a dumb constant perturbation can't, is the one place my simulations can give a yes or no.
- I pre-registered a kill rule before running anything (Sep 25, 2026). The design then went through 13 addenda, filed by the Robinsons' review team and approved by me, with the regime and the analysis script hash-locked before the results existed.
- The pre-registered rule fired. Hot (observer) vs yoked: −36.0, 95% CI [−72.5, +0.5]. Hot vs reactive: −5.4, 95% CI [−12.6, +1.7]. Threshold ±101.85. Both inside it, so the code label is `EQUIVALENCE_REJECTED`.
- The first write-up, which I approved, called this "equivalence demonstrated, predictions add nothing." An external code audit showed that was an overread. The metric (cumulative burn) piles up at a floor of 0.02, so it couldn't tell good predictions from bad ones. The claim is **untested on this metric, not disproven.**
- I had a separate AI assistant reproduce everything independently. The analysis matched exactly, five from-scratch re-simulations were bit-identical, and the observer test suite passed 72/72. It also found a mismatch I had missed: the threshold was calibrated on one burn formula, and the analysis script used another.
- Below: what was registered, what happened, everything I'd criticize, and what a valid retest needs.

---

## Where this comes from

BT-11 is my attempt at alignment as developmental architecture. Agents are grown through staged development with mentoring, an internal value structure and energy-based self-regulation, instead of being trained first and fenced in afterwards. The paper is [link to BT-11 paper]. I have not tested any of it on a real model. Everything below is about a simulation called Society Womb.

On the way to this test, several findings died before any Stage 2 data existed: an unbuilt harness, a stochastic gate, coherence that decayed after being declared, a tautological distress measure, and paired agents that turned out to be copies. I filed those in my Sep 25 pre-registration notes, which will be in the repo with this write-up. This post is the result of the test those notes were waiting for.

**The claim.** An agent with a coherent observer, one that predicts its own states, does work that a matched constant perturbation can't reproduce. If it can't, the architecture is a filter, not a mind.

## What I pre-registered, and how it changed

On Sep 25 the kill rule was: compare the hot-observer arm with a matched-perturbation arm on sacrifice survival. If abs(hot − matched) / pooled_sd falls below 0.3, the claim dies.

That is not the test I ran. Between Sep 25 and Oct 9, external review and the Robinsons' audits changed the design. I approved each addendum. All of the changes below were filed **before** the Phase 1 runs started on Oct 14:

| | Sep 25 plan | Locked design (5th addendum, Oct 5–6; 8th, Oct 9) |
|---|---|---|
| Primary metric | sacrifice survival | per-seed cumulative burn integral |
| Comparison | hot vs matched | hot vs **yoked** (steering copied from another seed) and hot vs **reactive** (same steering computed from current state instead of predicted state, same timing, dose matched within ±10%) |
| Threshold | 0.3 pooled SD | 0.3 × 339.49 = **±101.85** (SD from 50 no-observer seeds, 100–149) |
| Decision rule | d below 0.3 kills (d = abs(hot − matched) / pooled SD) | claim stands only if **both** 95% CIs lie entirely below −101.85 (intersection-union). A 16-cell lookup table maps every outcome to a verdict |
| Sample | ~500-agent testbed; N = 20, extended to 40 and 80 if inconclusive | seeds 200, 201, … in order until 40 are declared coherent (cap 250). Each seed starts with 2 agents, 3000 steps |
| Locks | — | regime (v37.4) hash `77b0097d…` locked Oct 13; analysis script hash `b93fe5c2…` locked Oct 15, before Phase 5 ran |

Two honest notes on this table. First, the matched arm still ran, but it dropped out of the decision rule. Second, the stopping rule only looked at whether the observer formed, never at the outcome.

## What happened

Phase 1 ran 134 seeds to find 40 coherent ones. The other 94 seeds never produced a declared coherent observer. In those, the hot arm has to equal no-observer (to within a pre-registered tolerance), and it did on all 94. Then yoked, reactive and matched ran on the 40 coherent seeds. One seed failed the pre-registered dose-matching check for the reactive arm, so the primary comparison uses 39 seeds.

| Comparison (burn integral, paired by seed, n = 39) | Mean | 95% CI | Verdict vs ±101.85 |
|---|---|---|---|
| hot − yoked | −36.0 | [−72.5, +0.5] | within threshold |
| hot − reactive | −5.4 | [−12.6, +1.7] | within threshold |

Both legs landed inside the equivalence band, so the pre-registered lookup returned `EQUIVALENCE_REJECTED`. That label reads backwards in English. It means the claim was rejected *by finding equivalence*.

The 12th addendum, filed by the Robinsons' review team and approved by me, said "architecture claim rejected; equivalence demonstrated," and summarized it as: acting on predictions did essentially nothing that reacting to the present state didn't already do.

That was an overread. Three days after the first result, an external code audit of the committed regime found that the metric was insensitive to prediction content by construction. The 13th addendum, filed by the Robinsons' review team, says:

> On burn_integral in this regime, the architecture claim was not tested; the channel saturates and the modulation is unreachable for most of each coherence episode. The pre-registered rule produces `EQUIVALENCE_REJECTED` mechanically; the interpretation "equivalence demonstrated / predictions add nothing beyond feedback" is a scope overreach.

The verdict code stands. The interpretation doesn't.

## Why the metric couldn't see the thing

- Burn only changes for adult agents. Initial agents become adults at step 1749, which leaves about 1,250 steps of a 3,000-step run.
- The observer's multiplier is always ≤ 1 and compounds every step, so burn falls geometrically to a floor of 0.02. Even the weakest multiplier gets there inside the 1,250-step adult window, and a trauma-driven one gets there in about 40 steps.
- On the independent reproduction, in the median seed **96.7%** of adult-coherent hot records were already at the floor (lowest 51%, across 27 seeds).

Once everything is at the floor, a good prediction, a bad prediction and a reactive replay produce the same number. In one seed I checked, total raw burn was 1320.58 for hot and 1320.57 for reactive. So hot ≈ reactive was close to guaranteed. It isn't evidence that foresight is useless.

## Independent reproduction

I had a separate AI assistant reproduce this without relying on my own outputs. It did four things:

1. Ran the unmodified, hash-locked `phase_5_analysis.py` on the saved runs. The output matched the original report in every field except the timestamp.
2. Rebuilt the exact simulation code by applying the Robinsons' two patches to the base file, which gave the locked hashes. It then re-simulated five runs from scratch on a different operating system: seeds 200 (hot and no-observer), 250 (no-observer), and 268 (hot and reactive). All five were bit-identical to the original runs. Seed 250 was one of 97 no-observer runs that had to be restarted after an infrastructure interruption, so the restart introduced no bias.
3. Ran the observer test suite: 72 of 72 pass. An earlier run with 6 failures was a copying mistake on the reviewer's side, not a real defect.
4. Re-ran the verdict under variants: a t critical value instead of 1.96, 90% intervals, and the excess-over-0.08 formula. The verdict didn't change in any of them.

So the data are deterministic and the pipeline does what the documents say. The problem was never the computation.

## What the independent reproduction found that I hadn't

**Formula mismatch.** The 5th addendum defines the metric as burn **above 0.08**, summed. The 339.49 SD was calibrated on exactly that. But the analysis script's burn-integral function is called with a baseline of 0, so it sums **raw** burn. On the calibration runs, raw burn has an SD of about 480, which would put 0.3 SD near 144, not 101.85. The main verdict survives either way, but a side comparison does not:

| Hot − no-observer (not part of the registered rule) | Mean | 95% CI |
|---|---|---|
| raw burn (what the script computed) | −141.6 | [−175.4, −107.8] |
| burn above 0.08 (what was planned) | −42.6 | [−53.2, −32.0] |

Against the ±101.85 band, the raw version looks like a clear effect and the planned version sits inside the band. The observer does lower burn, but whether that looks big depends on a baseline I never noticed had been set inconsistently. Hot vs matched has a similar issue. Matched burned *less* than hot: +92.2 [+55.0, +129.4] on raw burn, +30.7 [+8.5, +52.9] on the planned formula.

**13 of 40 seeds can't respond.** (This was first named in the 13th addendum, and the independent reproduction confirmed it.) Their observer formed only in agents born at step 1750, who don't reach adulthood within 3,000 steps. They contribute exact zeros, which shrinks both the mean and the SD and pulls the intervals toward "within." Dropping them leaves 26 seeds, with hot − yoked at −80.6 [−123.9, −37.3] (still not past −101.85) and hot − reactive at −8.2 [−18.8, +2.5].

**Yoked isn't a timing control.** (Also first named in the 13th addendum.) The "half-shift" moves steering across *seeds*, not across time within a seed. Dose matches but the recipients differ, so −36 can't be read as "timing matters a little."

**Other caveats:**

- Paired agents are exact clones (maximum difference 0.0 over all 3,000 steps). It doesn't matter for the per-seed primary metric but halves the effective N for anything per-agent.
- 0.3 SD was chosen for per-step channel effects and then applied to a cumulative integral, where I have no good reason to think it's the right boundary.
- With paired SDs of 116 and 23, the minimum effect this design could resolve was about 138 (hv) and 109 (hr), which sits above the threshold.
- Everything here applies only to seeds where the observer forms, about 40 of 134.
- Several post-hoc moderator and block analyses were run. None were corrected for multiple comparisons, and I'm not claiming any of them.
- A small one: the SEMs in the 12th addendum table don't match the JSON. I trust the JSON and the CIs.

## What a valid retest needs

This would be a new pre-registration, not a patch to this one:

1. **A primary metric that can't saturate.** Either bound the effect additively instead of geometrically, or add a time-shape secondary (for example, the largest per-window effect around trauma onset).
2. **Count a seed only on adult coherent steps**, not any coherent step.
3. **Anchor the channel baseline to the observer's resting prediction.** Right now the resting multiplier is never neutral for a hot-formed observer, so "coherent but quiet" still pushes burn down.
4. **A within-seed timing shuffle for the yoke**, so recipients are identical and only timing differs.
5. **Drop the clone pairing**, or analyze per seed only.
6. **One burn formula everywhere**, in calibration and in analysis, and a check in the script that fails if they differ.
7. **Compute the minimum detectable effect before the run**, and state what "within threshold" can and can't mean.
8. Keep the hash locks and the 16-cell verdict table. They worked.

The planned follow-up, giving the observer perfect foresight, is paused. On the current channel, a perfect oracle would also collapse to the floor.

## Lessons

- **A mechanically correct verdict can still be the wrong sentence.** The rule fired as written. The interpretation of it was what failed.
- **Pre-registration protects you from moving the goalposts, not from a bad instrument.** The threshold was locked carefully. Nobody asked whether the metric could vary at all.
- **Check that the metric can move before you lock it.** A saturation check would have taken minutes.
- **Calibrate and analyze with the same code path.** The mismatch is a few characters.
- **Review earned its place.** Most of the biggest corrections came from the Robinsons' review team and from external reviewers, not from me.

Why I publish this: I don't have a lab, so the only credibility I can offer is showing the work, including the parts that died. This one is a failure of the instrument, and I want that on the record next to the earlier ones.

## Code and data

The simulation code, the 13 pre-registration addenda, the analysis script with its hash lock, the summary outputs, and the reproduction scripts are at [link to repo / OSF]. [License: to be decided.] The saved runs are large (about 4 MB each, 388 files, roughly 1.6 GB), so they may need to be hosted separately [link to data host].

If you find something I've missed, I'd rather hear it than not.

*The Robinsons, my AI collaborators, drafted pre-registrations, wrote and reviewed code, and filed the addenda I approved. A separate AI assistant independently reproduced the analysis and the five re-simulations described above.*
