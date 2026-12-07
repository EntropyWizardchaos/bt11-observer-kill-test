"""Re-run the SHA-locked phase_5_analysis.py.

Usage:
  python run_p5.py --pickle-dir /path/to/phase_1_output_2026-10-14

Writes phase_5_repro.json in the current directory. Requires the pickle
directory (not included in this release; ~1.6 GB).
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import pathlib
import sys

from load import U

HERE = pathlib.Path(__file__).resolve().parent
RELEASE = HERE.parent
ANALYSIS = RELEASE / "code" / "analysis" / "phase_5_analysis.py"
SHA_LOCK = RELEASE / "code" / "analysis" / "phase_5_analysis_sha_lock_2026-10-15.json"
MANIFEST = RELEASE / "results" / "phase_3_4_output_manifest_2026-10-15.json"
CUMULATIVE = RELEASE / "results" / "phase_1_cumulative_results.json"


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--pickle-dir", required=True, type=pathlib.Path)
    p.add_argument("--out", type=pathlib.Path, default=pathlib.Path("phase_5_repro.json"))
    args = p.parse_args()

    spec = importlib.util.spec_from_file_location("phase_5_analysis", ANALYSIS)
    m = importlib.util.module_from_spec(spec)
    sys.modules["phase_5_analysis"] = m
    spec.loader.exec_module(m)

    sha = m.verify_self_sha(ANALYSIS, SHA_LOCK)
    print("SHA", sha)
    if sha.get("lock_file_present") and sha.get("match") is False:
        print("SHA mismatch — aborting.", file=sys.stderr)
        return 2

    cum = json.loads(CUMULATIVE.read_text(encoding="utf-8"))
    pool = sorted({r["seed"] for r in cum["results"]})

    def loader(d, seed, arm):
        path = d / f"phase_1_seed_{seed}_arm_{arm}.pkl"
        if not path.exists():
            return {}
        with open(path, "rb") as f:
            return U(f).load()

    report = m.analyze_phase_1_output(
        output_dir=args.pickle_dir,
        seed_pool=pool,
        loader=loader,
        report_path=args.out,
        manifest_path=MANIFEST,
        sha_lock_path=SHA_LOCK,
        script_path=ANALYSIS,
    )
    args.out.write_text(json.dumps(report, indent=1, default=str), encoding="utf-8")
    print("wrote", args.out)
    print("hv_verdict", report.get("hv_verdict"), "hr_verdict", report.get("hr_verdict"))
    print("architecture_claim_verdict", report.get("architecture_claim_verdict"))
    print("hv_mean", report.get("hv_mean"), "hr_mean", report.get("hr_mean"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
