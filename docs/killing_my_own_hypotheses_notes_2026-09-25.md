# Killing My Own Hypotheses: Notes from The Crack

These are the Sep 25, 2026 pre-registration notes (text extracted from the PDF). They describe findings that died on the way to the Stage 2 test. They were prepared for publication; as far as the author can tell they were not posted. The Stage 2 result is in the accompanying LessWrong draft.

---

Killing My Own Hypotheses: Notes from The Crack




 Killing My Own Hypotheses: Notes from The
 Crack
 Sep 25, 2026 · ​@Harley Robinson


 The claim and how it dies
 The claim: an agent with a coherent observer, one that predicts its own states, does work
 that a matched constant perturbation cannot reproduce. If it can't, the architecture is a
 filter, not a mind.

 The kill criterion was set before any results: compare the hot-observer arm against the
 matched-perturbation arm on sacrifice survival. If |hot − matched| / pooled_sd falls below
 0.3, the claim dies.

 This post is mostly about what died on the way there. The central test has not run yet, and
 I want the failures public before the result is, whichever way it goes.


 Setup
 The testbed is v37.3 of Society Womb, a multi-agent simulation of roughly 500 agents.
 Each agent can carry an Observer that tracks its own predictions and, once coherent,
 modulates five behavior channels.

 Coherence is declared when prediction variance stays below a threshold τ for at least 50
 steps. The original gate watched four channels: C, burn_rate, trauma_arrival and
 recovery_time. A sweep set τ = 0.0106 as a provisional pass.

 The planned comparison has four arms:


 Arm What it tests

 no_observer Baseline survival

 matched_perturbation Same behavior shifts, no prediction behind them

 hot_observer The claim

 sharp_observer A stricter observer variant
Killing My Own Hypotheses: Notes from The Crack




 Standing rules: one redesign per finding, no τ change without a sweep, and the test suite
 never shrinks.


 What died
 Five problems surfaced before the central test could run. Each one would have made a
 positive result meaningless.


 Finding What looked true What was actually true

 Unbuilt harness Stage 1 was done The arm harness was designed but
 never built. Assumed, not verified.

 Stochastic gate Observers would cohere Variance ran ~4 orders of
 magnitude above τ. Two channels
 had random targets no predictor
 could learn. Gate narrowed to C and
 burn_rate.

 F6: coherence decays Coherent agents stay Median variance hit ~4.2τ by step
 coherent 2500 and ~54τ by step 5000 on a
 typical seed. Coherence was
 declared early, while C dominated,
 then burn_rate took over.

 F13: distress drives Distress predicts which Killed. Distress fraction was exactly
 formation agents cohere 1.0 in all 24 formation events, AUC
 0.500. The threshold could only fire
 under sustained pressure, so the
 measure was 1.0 by construction.

 F12: paired agents Coherent pairs were two Within-pair correlation r = 0.99996.
 observations Pair members shared a trauma seed,
 so they were copies. Effective N
 dropped to ~0.3 per seed.


 One more: seed 42, our working seed for a week, was a 1-in-20 outlier. Across 20 seeds
 only 5 produced any coherence, usually in the first pair around step 123. Seed 42 cohered
 at step 1846 on different agents.
Killing My Own Hypotheses: Notes from The Crack




 What survives
 The central claim is untested, not refuted. What survived is the design for testing it.

 The positional confound turned out to be seed-driven: the same five seeds cohere
 regardless of birth stagger, and one pair dominates each. Because the paired design is
 symmetric across arms, that confound cancels, which unblocks Stage 1.

 Still open:

 The narrowed gate needs its own τ; 0.0106 was set for the old gate
 F6 decay has to be fixed or demoted before coherence means anything
 F12 means roughly 130 seeds for 40 independent coherent agents
 Process-order randomization, filed as a non-blocking follow-up

 The Stage 1.5 pre-registration will be published the day it locks.


 Lessons on method
 Most of what nearly fooled me was plumbing, not theory.

 Verify that the thing ran. A correct design is not a built harness. Check for output on
 disk, not a memory of writing the code.
 Write traces to disk. One run's numbers lived only in a console and a letter. Console
 output is not evidence.
 Test more than one seed early. A single working seed can be an outlier for weeks
 without anyone noticing.
 Check measures for tautology. If a threshold can only fire under a condition,
 measuring that condition afterward tells you nothing.
 Count independent observations, not agents. Shared randomness turns two agents
 into one.
 Set the kill line first. Every finding above was judged against criteria written before the
 data.

 I'm an independent researcher without a lab. The only credibility available to me is
 showing the work, including the parts that died.
