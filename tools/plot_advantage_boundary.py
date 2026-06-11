"""Plot rare-response advantage boundary figures from the Stage 4 summary."""

from __future__ import annotations

import argparse
import csv
import math
import os
from pathlib import Path
from typing import Any, Dict, List


def _read_csv(path: Path) -> List[Dict[str, Any]]:
    with path.open("r", newline="", encoding="utf-8") as f:
        return [dict(row) for row in csv.DictReader(f)]


def _float(value: Any, default: float = math.nan) -> float:
    try:
        if value in ("", None):
            return default
        return float(value)
    except Exception:
        return default


def _series(rows: List[Dict[str, Any]], ykey: str) -> tuple[List[float], List[float]]:
    pairs = []
    for row in rows:
        x = _float(row.get("p_target"))
        y = _float(row.get(ykey))
        if not math.isnan(x) and not math.isnan(y) and x > 0.0 and y > 0.0:
            pairs.append((x, y))
    pairs = sorted(pairs)
    return [x for x, _ in pairs], [y for _, y in pairs]


def _setup_matplotlib():
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    return plt


def plot_all(rows: List[Dict[str, Any]], outdir: Path) -> List[Path]:
    plt = _setup_matplotlib()
    outdir.mkdir(parents=True, exist_ok=True)
    paths: List[Path] = []

    x, y05 = _series(rows, "naive_MC_required_histories_R=0.5")
    _, y02 = _series(rows, "naive_MC_required_histories_R=0.2")
    _, y01 = _series(rows, "naive_MC_required_histories_R=0.1")
    if x:
        fig, ax = plt.subplots(figsize=(7.0, 4.5))
        ax.loglog(x, y05, marker="o", label="R=0.5")
        ax.loglog(x, y02, marker="s", label="R=0.2")
        ax.loglog(x, y01, marker="^", label="R=0.1")
        ax.set_title("Naive MC Histories vs Target Probability")
        ax.set_xlabel("Target probability")
        ax.set_ylabel("Required histories")
        ax.grid(True, which="both", alpha=0.3)
        ax.legend()
        fig.tight_layout()
        path = outdir / "naive_mc_histories_vs_target.png"
        fig.savefig(path, dpi=180)
        plt.close(fig)
        paths.append(path)

    x, y = _series(rows, "RRK_oracle_calls")
    if x:
        fig, ax = plt.subplots(figsize=(7.0, 4.5))
        ax.loglog(x, y, marker="o", color="#2364aa")
        ax.set_title("RRK AE Oracle Calls vs Target Probability")
        ax.set_xlabel("Target probability")
        ax.set_ylabel("Oracle calls at first maximum")
        ax.grid(True, which="both", alpha=0.3)
        fig.tight_layout()
        path = outdir / "rrk_oracle_calls_vs_target.png"
        fig.savefig(path, dpi=180)
        plt.close(fig)
        paths.append(path)

    x, y = _series(rows, "query_advantage_ratio_R=0.1")
    if x:
        fig, ax = plt.subplots(figsize=(7.0, 4.5))
        ax.loglog(x, y, marker="o", color="#2a9d8f", label="R=0.1")
        x2, y2 = _series(rows, "query_advantage_ratio_R=0.2")
        x5, y5 = _series(rows, "query_advantage_ratio_R=0.5")
        if x2:
            ax.loglog(x2, y2, marker="s", color="#e9c46a", label="R=0.2")
        if x5:
            ax.loglog(x5, y5, marker="^", color="#e76f51", label="R=0.5")
        ax.set_title("Query Advantage Ratio vs Target Probability")
        ax.set_xlabel("Target probability")
        ax.set_ylabel("Naive MC histories / RRK AE oracle calls")
        ax.grid(True, which="both", alpha=0.3)
        ax.legend()
        fig.tight_layout()
        path = outdir / "query_advantage_ratio_vs_target.png"
        fig.savefig(path, dpi=180)
        plt.close(fig)
        paths.append(path)

    fit_rows = [r for r in rows if str(r.get("actual_RRK_AE_run_exists", "")).lower() == "true"]
    exact = [_float(r.get("rrk_exact_p")) for r in fit_rows]
    mle = [_float(r.get("rrk_p_mle")) for r in fit_rows]
    valid = [(e, m) for e, m in zip(exact, mle) if not math.isnan(e) and not math.isnan(m) and e > 0.0 and m > 0.0]
    if valid:
        fig, ax = plt.subplots(figsize=(6.0, 5.0))
        xs = [e for e, _ in valid]
        ys = [m for _, m in valid]
        ax.loglog(xs, ys, marker="o", linestyle="", color="#264653", label="RRK AE fit")
        lo = min(xs + ys) * 0.5
        hi = max(xs + ys) * 2.0
        ax.loglog([lo, hi], [lo, hi], linestyle="--", color="#555555", label="Exact")
        ax.set_title("RRK AE Estimate vs Exact Probability")
        ax.set_xlabel("Exact probability")
        ax.set_ylabel("MLE probability")
        ax.grid(True, which="both", alpha=0.3)
        ax.legend()
        fig.tight_layout()
        path = outdir / "rrk_ae_estimate_vs_exact.png"
        fig.savefig(path, dpi=180)
        plt.close(fig)
        paths.append(path)

    return paths


def build_argparser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="Plot advantage boundary figures.")
    ap.add_argument(
        "--summary",
        default=os.path.join("outputs", "extension", "rrk", "advantage_boundary", "advantage_boundary_summary.csv"),
    )
    ap.add_argument("--outdir", default=os.path.join("outputs", "extension", "rrk", "advantage_boundary", "figures"))
    return ap


def main() -> int:
    args = build_argparser().parse_args()
    rows = _read_csv(Path(args.summary))
    paths = plot_all(rows, Path(args.outdir))
    for path in paths:
        print(f"Wrote {path}")
    if not paths:
        print("No plottable rows found.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
