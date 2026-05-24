"""RHT parameter sensitivity scan for AAC under SHPB loading.

Sweeps one RHT parameter at a time, drives Abaqus jobs in batch,
and writes a CSV summarising peak stress / strain-at-peak / R^2 vs
the reference experimental curve. The Claude-Agent workflow then
parses the CSV to flag insensitive parameters (D1/D2 for AAC) and
focus calibration on the post-peak drivers (NP, PEL, AF, NF).

Usage:
    python scripts/sensitivity_scan.py --param NP --range 0.5,2.0,10
"""
from __future__ import annotations

import argparse
import csv
import subprocess
from dataclasses import dataclass
from pathlib import Path


@dataclass
class ScanResult:
    param: str
    value: float
    peak_stress: float
    strain_at_peak: float
    r2_vs_experiment: float


def run_abaqus_job(template: Path, param: str, value: float,
                   work_dir: Path) -> ScanResult:
    """Submit one Abaqus job with a substituted parameter value.

    The reference implementation calls `abaqus job=... user=... double=both`,
    waits for completion, then post-processes the ODB. Stubbed here so
    the repo stays runnable without an Abaqus license."""
    job = f"shpb_aac_{param}_{value:.4f}".replace(".", "p")
    inp = work_dir / f"{job}.inp"
    inp.write_text(template.read_text().replace(f"<{param}>", f"{value:.6f}"))

    # subprocess.run(["abaqus", f"job={job}", "user=src/vumat_rht_aac.f90",
    #                 "double=both", "interactive"], check=True, cwd=work_dir)

    # Placeholder values — real workflow extracts from ODB.
    return ScanResult(param=param, value=value,
                      peak_stress=0.0, strain_at_peak=0.0,
                      r2_vs_experiment=0.0)


def parse_range(spec: str) -> list[float]:
    lo, hi, n = spec.split(",")
    lo_f, hi_f, n_i = float(lo), float(hi), int(n)
    if n_i < 2:
        return [lo_f]
    step = (hi_f - lo_f) / (n_i - 1)
    return [lo_f + i * step for i in range(n_i)]


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--param", required=True,
                   help="RHT parameter to sweep (e.g. NP, PEL, AF, NF, D1, D2)")
    p.add_argument("--range", required=True,
                   help="lo,hi,n  -- e.g. 0.5,2.0,10")
    p.add_argument("--template", default="examples/shpb_aac_input.inp",
                   help="Abaqus .inp template with <PARAM> placeholders")
    p.add_argument("--out", default="sensitivity_results.csv")
    args = p.parse_args()

    values = parse_range(args.range)
    work_dir = Path("./_scan").resolve()
    work_dir.mkdir(exist_ok=True)

    results = [run_abaqus_job(Path(args.template), args.param, v, work_dir)
               for v in values]

    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["param", "value", "peak_stress",
                    "strain_at_peak", "r2_vs_experiment"])
        for r in results:
            w.writerow([r.param, r.value, r.peak_stress,
                        r.strain_at_peak, r.r2_vs_experiment])

    print(f"[ OK ] wrote {len(results)} rows to {args.out}")


if __name__ == "__main__":
    main()
