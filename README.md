# BT-11 observer kill test — public release

Harley Robinson (@HarleysMind), independent researcher without a lab.

The Robinsons, Harley's AI collaborators, drafted the pre-registrations, wrote
and reviewed the simulation and analysis code, and filed the addenda Harley
approved. A separate AI assistant independently reproduced the analysis and
five from-scratch re-simulations in December 2026.

This folder is the code, pre-registration chain, summary results,
reproduction scripts, and the March 2026 paper for the Society Womb / The
Crack Stage 2 observer test.
It accompanies the LessWrong draft in `docs/lesswrong_draft.md`.

**License:** MIT (see `LICENSE`).

## Paper

`paper/BT-11_Paper_March_2026.pdf`

## What is not in this folder

The raw saved runs (~1.6 GB of pickles) are not in this repo and are
available on request. You can check the included
`results/phase_5_analysis_20261016_051648.json` and `repro/phase_5_repro.json`
without them. Re-running the analysis script or the bit-identical
re-simulations requires the pickle pack.

Also excluded, on purpose:

- Personal origin-story notes and household mail / "soul file" material
- Correspondence that could not be cleaned of private or household detail
- `__pycache__` and other build artifacts
- Older Society Womb versions not used in this test

## Layout

```
paper/         March 2026 paper
docs/          LessWrong draft, independent review, Sep 25 notes, design docs, pre-reg + 13 addenda
code/sim/      Locked v37.4 simulation, hooks, observer.py, and tests
code/sim/pre_phase1_lock/   The same files before the last two patches, so the lock can be re-derived
code/patches/  Patch scripts (Task D and Task F produce the Phase-1-launch hashes)
code/analysis/ SHA-locked phase_5_analysis.py, its lock file, wrappers
code/harness/  Phase 1 / 3–4 sweep and calibration scripts
results/       Cumulative Phase 1 table, Phase 5 JSON, manifests, calibration
repro/         Portable reproduction scripts and the reviewer's output
```

## Hashes (Python-text, LF-normalized SHA-256)

These are the pre-registered locks. Verify them before trusting a result.

| File | SHA-256 (LF-normalized) | Role |
|---|---|---|
| `code/sim/v37.4_structural_metacognition_stage_2.py` | `77b0097d95d61b8d5430b870a45889477e5006fc5443600aa6233456e8387f87` | Phase-1-launch regime (9th addendum) |
| `code/sim/stage_2_hooks.py` | `66528da2ad0078f4dd68e87a19b9ed2210ab10602b7e4e5e48a24bdf6878ae65` | Hooks at Phase 3–4 manifest time |
| `code/analysis/phase_5_analysis.py` | `b93fe5c2cad7ef466e8c7b56105db3d556b6ba4a6ffafb457c4a16a8f860a89d` | Analysis script (11th addendum) |
| `code/sim/pre_phase1_lock/v37.4_structural_metacognition_stage_2.py` | `dbbdc6bd73061a0e95dfcc5521c9ff92b95c863aa895c2d70fd155f40bfb7c6f` | v37.4 before Task D + Task F |
| `code/sim/pre_phase1_lock/stage_2_hooks.py` | `092c8442749e8d6ee8f652566e35f06630c76a56fe64fef1c7467200f2a4c5aa` | Hooks before Task D |

`observer.py` is not SHA-locked by the pre-registration. The copy here is the one
used with the locked regime; its LF SHA-256 is
`9b052e566f0fccf0d780dab04511845f3a53c6b075723aa6e2e025f0479249d2`.

Verify a file with:

```bash
python -c "import hashlib,pathlib,sys; b=pathlib.Path(sys.argv[1]).read_bytes().replace(b'\r\n',b'\n').replace(b'\r',b'\n'); print(hashlib.sha256(b).hexdigest())" path/to/file.py
```

## How to reproduce

Environment used for the independent reproduction (December 2026):

- Python 3.13
- `numpy` 2.5, `jax` 0.12 (CPU), `pytest`, `scipy` (only for the optional t-interval check)

A virtual environment is enough:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install numpy "jax[cpu]" pytest scipy
```

### 1. Check the locked hashes

```bash
python -c "import hashlib,pathlib
p=pathlib.Path('code/sim/v37.4_structural_metacognition_stage_2.py')
b=p.read_bytes().replace(b'\r\n',b'\n')
print(hashlib.sha256(b).hexdigest())"
# expect 77b0097d95d61b8d5430b870a45889477e5006fc5443600aa6233456e8387f87
```

### 2. Run the observer tests (no pickles needed)

```bash
cd code/sim
# tests import sibling modules; run from this directory
python -m pytest -q tests
# expected: 72 passed
```

### 3. Re-derive the Phase-1-launch SHA from the pre-lock copies (optional)

The two patches that move v37.4 from `dbbdc6bd…` to `77b0097d…` are
`code/patches/v37_4_task_d_reactive_arm_patch.py` and
`code/patches/v37_4_task_f_snapshot_schema_patch.py`. In this release their
hard-coded Windows paths have been replaced with the placeholders
`CODE_VERSIONS_DIR`. Point those paths at a copy of `code/sim/pre_phase1_lock/`
and run Task D, then Task F. The resulting LF SHA-256 of the sim file should be
`77b0097d…`, and hooks should be `66528da2…`.

### 4. Re-run Phase 5 analysis (needs the pickle pack)

```bash
cd repro
python run_p5.py --pickle-dir /path/to/phase_1_output_2026-10-14
# expect: SHA match true, hv_verdict WITHIN_THRESHOLD, hr_verdict WITHIN_THRESHOLD,
#         architecture_claim_verdict EQUIVALENCE_REJECTED
#         hv_mean ≈ -36.0308, hr_mean ≈ -5.4465
```

The included `repro/phase_5_repro.json` is the output of that run and matches
`results/phase_5_analysis_20261016_051648.json` in every field except the timestamp.

Without the pickles you can still read those two JSON files.

### 5. Re-simulate a seed (needs the pickle pack, jax, ~60–90 seconds per run)

```bash
cd repro
python resim.py 200 hot --pickle-dir /path/to/phase_1_output_2026-10-14
# expect: max|burn diff| 0.0
```

The included `repro/resim_*.out` files record bit-identical results for seeds
200 (hot, no_obs), 250 (no_obs), and 268 (hot, reactive).

## A note on comments in hash-locked source

The locked simulation, hooks, observer, and analysis files are byte-for-byte
copies of the files that produced the result. **They were not edited**, because
changing them would break the SHA locks.

That means some comments still use individual collaborator names, and the
v37.4 header still contains two brief personal lines (a dated night-shift
note, and a one-line childhood origin for a design idea). Those lines are
historical comments, not part of the scientific record of the test. They are
left in place only to keep the hashes honest. Prose documents in `docs/` have
been edited so that the AI collaborators are credited collectively as
"the Robinsons."

Original Windows absolute paths in unlocked scripts (`C:\Users\…`) were
replaced with placeholders such as `CODE_VERSIONS_DIR` and `CRACK_DIR` in this
release.

## Contact

Harley Robinson · [@HarleysMind](https://x.com/HarleysMind)

## Demo

[Chromatic Eigenvector](demo/eigenvector/) is an interactive demo of the BT-11 eigenvector.
