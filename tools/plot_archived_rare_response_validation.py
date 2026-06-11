"""Plot validation summaries for archived rare-response MPS postprocess."""

from __future__ import annotations

import argparse
import csv
import math
import os
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple


def _float(value: Any, default: Optional[float] = None) -> Optional[float]:
    try:
        text = str(value).strip()
        if text == "":
            return default
        return float(text)
    except Exception:
        return default


def _read_csv(path: Path) -> List[Dict[str, Any]]:
    with path.open("r", newline="", encoding="utf-8") as f:
        return [dict(row) for row in csv.DictReader(f)]


def _required_histories(p: float, rel_error: float) -> float:
    if p <= 0.0:
        return math.inf
    return max((1.0 - p) / ((rel_error ** 2) * p), 0.0)


def _unique_sorted(rows: Iterable[Dict[str, Any]], key: str) -> List[float]:
    vals = {_float(row.get(key)) for row in rows}
    return sorted(v for v in vals if v is not None)


def _plot_detect_z(rows: List[Dict[str, Any]], outdir: Path) -> Path:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    by_step: Dict[int, Dict[int, float]] = defaultdict(dict)
    for row in rows:
        step = int(float(row.get("steps", 0) or 0))
        bond = int(float(row.get("bond", 0) or 0))
        z = _float(row.get("Z_detect_reach"))
        if step and bond and z is not None:
            by_step[step][bond] = z

    plt.figure()
    for step in sorted(by_step):
        bonds = sorted(by_step[step])
        zs = [by_step[step][b] for b in bonds]
        plt.plot(bonds, zs, marker="o", label=f"steps={step}")
    plt.axhline(3.0, color="gray", linestyle="--", linewidth=1)
    plt.axhline(-3.0, color="gray", linestyle="--", linewidth=1)
    plt.xlabel("MPS max bond")
    plt.ylabel("Detect-reach Z score")
    plt.title("Detect-reach MPS validation vs bond")
    plt.grid(True, alpha=0.3)
    plt.legend()
    path = outdir / "detect_reach_z_vs_bond.png"
    plt.savefig(path, dpi=180, bbox_inches="tight")
    plt.close()
    return path


def _plot_rare_rel_dev(rows: List[Dict[str, Any]], outdir: Path) -> Path:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    by_series: Dict[Tuple[int, float], Dict[int, float]] = defaultdict(dict)
    for row in rows:
        step = int(float(row.get("steps", 0) or 0))
        target = _float(row.get("p_target"))
        bond = int(float(row.get("bond", 0) or 0))
        rel = _float(row.get("relative_deviation_rare"))
        if step and target is not None and bond and rel is not None:
            by_series[(step, target)][bond] = rel

    plt.figure()
    for (step, target), vals in sorted(by_series.items()):
        bonds = sorted(vals)
        rels = [vals[b] for b in bonds]
        plt.plot(bonds, rels, marker="o", label=f"s={step}, p={target:.0e}")
    plt.axhline(0.0, color="gray", linewidth=1)
    plt.xlabel("MPS max bond")
    plt.ylabel("Rare-response relative deviation")
    plt.title("Rare-response weighted validation vs bond")
    plt.grid(True, alpha=0.3)
    if len(by_series) <= 10:
        plt.legend(fontsize=8)
    path = outdir / "rare_response_relative_deviation_vs_bond.png"
    plt.savefig(path, dpi=180, bbox_inches="tight")
    plt.close()
    return path


def _plot_target_vs_rare(rows: List[Dict[str, Any]], outdir: Path) -> Path:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    # Use the highest-bond row per step for readability.
    by_step: Dict[int, List[Dict[str, Any]]] = defaultdict(list)
    for row in rows:
        step = int(float(row.get("steps", 0) or 0))
        if step:
            by_step[step].append(row)

    plt.figure()
    for step, step_rows in sorted(by_step.items()):
        max_bond = max(int(float(r.get("bond", 0) or 0)) for r in step_rows)
        selected = [r for r in step_rows if int(float(r.get("bond", 0) or 0)) == max_bond]
        selected = sorted(selected, key=lambda r: _float(r.get("p_target"), 0.0) or 0.0)
        xs = [_float(r.get("p_target")) for r in selected]
        ys = [_float(r.get("p_rare_Q")) for r in selected]
        xs2 = [x for x, y in zip(xs, ys) if x is not None and y is not None]
        ys2 = [y for x, y in zip(xs, ys) if x is not None and y is not None]
        if xs2:
            plt.loglog(xs2, ys2, marker="o", label=f"steps={step}, bond={max_bond}")
    targets = _unique_sorted(rows, "p_target")
    if targets:
        plt.loglog(targets, targets, color="gray", linestyle="--", linewidth=1, label="ideal y=x")
    plt.xlabel("Target rare-response probability")
    plt.ylabel("Weighted MPS rare-response probability")
    plt.title("Weighted rare-response linear postprocess")
    plt.grid(True, which="both", alpha=0.3)
    plt.legend(fontsize=8)
    path = outdir / "p_target_vs_p_rare_q.png"
    plt.savefig(path, dpi=180, bbox_inches="tight")
    plt.close()
    return path


def _plot_naive_mc(rows: List[Dict[str, Any]], outdir: Path) -> Path:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    targets = _unique_sorted(rows, "p_target")
    plt.figure()
    for rel_error in (0.5, 0.2, 0.1):
        ys = [_required_histories(float(p), rel_error) for p in targets]
        plt.loglog(targets, ys, marker="o", label=f"R={rel_error:g}")
    plt.xlabel("Target rare-response probability")
    plt.ylabel("Naive analog MC required histories")
    plt.title("Naive analog MC cost vs rare-response target")
    plt.grid(True, which="both", alpha=0.3)
    plt.legend()
    path = outdir / "naive_analog_mc_required_histories.png"
    plt.savefig(path, dpi=180, bbox_inches="tight")
    plt.close()
    return path


def build_argparser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="Plot archived rare-response validation figures.")
    ap.add_argument("--csv", default=os.path.join("outputs", "extension", "rare_response", "archived_validation", "archived_highbond_rare_response.csv"))
    ap.add_argument("--outdir", default=os.path.join("outputs", "extension", "rare_response", "archived_validation", "figures"))
    return ap


def main() -> int:
    args = build_argparser().parse_args()
    rows = _read_csv(Path(args.csv))
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    paths = [
        _plot_detect_z(rows, outdir),
        _plot_rare_rel_dev(rows, outdir),
        _plot_target_vs_rare(rows, outdir),
        _plot_naive_mc(rows, outdir),
    ]
    for path in paths:
        print(f"Wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
