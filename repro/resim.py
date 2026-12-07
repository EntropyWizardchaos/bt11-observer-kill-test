"""Re-simulate one (seed, arm) against the locked v37.4 and compare to a pickle.

Usage:
  python resim.py 200 hot --pickle-dir /path/to/phase_1_output_2026-10-14

Needs: numpy, jax (CPU is fine). The pickle directory is not in this release.
"""
from __future__ import annotations

import argparse
import importlib.util
import io
import sys
import time
from pathlib import Path

from load import load_pickle

HERE = Path(__file__).resolve().parent
SIM = HERE.parent / "code" / "sim" / "v37.4_structural_metacognition_stage_2.py"


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("seed", type=int)
    p.add_argument("arm", choices=["hot", "no_obs", "reactive", "yoked", "matched"])
    p.add_argument("--pickle-dir", required=True, type=Path)
    args = p.parse_args()

    sys.path.insert(0, str(SIM.parent))
    spec = importlib.util.spec_from_file_location("v37_4", SIM)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["v37_4"] = mod
    spec.loader.exec_module(mod)

    kw = dict(
        seed=args.seed,
        all_crack_enabled=(args.arm in ("hot", "reactive")),
        n_steps=3000,
        arm_mode=args.arm,
        log_channels=True,
        render_plots=False,
        trace_buffer={},
    )
    if args.arm == "reactive":
        hot = load_pickle(args.pickle_dir / f"phase_1_seed_{args.seed}_arm_hot.pkl")
        kw["replay_coherence_timeline"] = {
            (x["agent_id"], x["step"]): x["observer_coherent"]
            for x in hot["channel_snapshots"]
        }

    buf = io.StringIO()
    orig = sys.stdout
    sys.stdout = buf
    t0 = time.time()
    try:
        res = mod.run_simulation(**kw)
    finally:
        sys.stdout = orig

    ref = load_pickle(args.pickle_dir / f"phase_1_seed_{args.seed}_arm_{args.arm}.pkl")
    a, b = res["channel_snapshots"], ref["channel_snapshots"]
    mx = max(abs(x["actual_burn_rate"] - y["actual_burn_rate"]) for x, y in zip(a, b))
    print(
        args.seed, args.arm,
        "secs %.0f" % (time.time() - t0),
        "n", len(a), len(b),
        "max|burn diff|", mx,
        "burnsum", sum(x["actual_burn_rate"] for x in a), sum(y["actual_burn_rate"] for y in b),
        "coh", sum(x["observer_coherent"] for x in a), sum(y["observer_coherent"] for y in b),
    )
    return 0 if mx == 0.0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
