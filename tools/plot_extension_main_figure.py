"""Create the paper main figure for the rare-response / RRK extension.

The source tables were produced by several postprocessing stages, and their
field names are not always identical.  The helper functions below therefore
map paper-facing names such as ``p_mle`` to summary-table variants such as
``rrk_p_mle`` when needed.
"""

from __future__ import annotations

import argparse
import csv
import math
import os
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple


DEFAULT_TARGETS: Tuple[float, ...] = (1e-6, 1e-7, 1e-8, 1e-9, 1e-10)


INPUT_DEFAULTS = {
    "full3d": os.path.join("outputs", "extension", "final", "tables", "table_full3d_rare_response_validation.csv"),
    "weighted_mc": os.path.join("outputs", "extension", "final", "tables", "table_weighted_mc_rare_response.csv"),
    "rrk_table": os.path.join("outputs", "extension", "final", "tables", "table_rrk_ae_advantage_boundary.csv"),
    "boundary_summary": os.path.join("outputs", "extension", "rrk", "advantage_boundary", "advantage_boundary_summary.csv"),
}


def _read_csv(path: Path) -> List[Dict[str, Any]]:
    if not path.exists():
        raise FileNotFoundError(f"Required input file not found: {path}")
    with path.open("r", newline="", encoding="utf-8") as f:
        return [dict(row) for row in csv.DictReader(f)]


def _float(value: Any, default: float = math.nan) -> float:
    try:
        if value in ("", None):
            return default
        return float(value)
    except Exception:
        return default


def _parse_targets(text: str) -> Tuple[float, ...]:
    values = []
    for item in str(text).split(","):
        item = item.strip()
        if not item:
            continue
        value = float(item)
        if value <= 0.0:
            raise ValueError(f"targets must be positive probabilities: {item}")
        values.append(value)
    if not values:
        raise ValueError("at least one target probability is required")
    return tuple(sorted(set(values), reverse=True))


def _target_label(value: float) -> str:
    return f"1e{int(round(math.log10(value)))}"


def _target_text(value: float) -> str:
    return f"1e{int(round(math.log10(value)))}"


def _is_close_target(value: Any, target: float) -> bool:
    x = _float(value)
    if not math.isfinite(x) or x <= 0.0:
        return False
    return abs(math.log10(x) - math.log10(target)) < 1e-9


def _rows_for_target(rows: Iterable[Dict[str, Any]], target: float) -> List[Dict[str, Any]]:
    return [row for row in rows if _is_close_target(row.get("p_target"), target)]


def _target_set(rows: Iterable[Dict[str, Any]], targets: Sequence[float]) -> set[float]:
    found: set[float] = set()
    for row in rows:
        for target in targets:
            if _is_close_target(row.get("p_target"), target):
                found.add(target)
    return found


def _first_float(row: Dict[str, Any], keys: Sequence[str], default: float = math.nan) -> float:
    for key in keys:
        value = _float(row.get(key))
        if math.isfinite(value):
            return value
    return default


def _first_text(row: Dict[str, Any], keys: Sequence[str]) -> str:
    for key in keys:
        value = row.get(key)
        if value not in ("", None):
            return str(value)
    return ""


def _truthy(value: Any) -> bool:
    return str(value).strip().lower() in {"1", "true", "yes", "y"}


def _row_has_quantum_fit(row: Dict[str, Any]) -> bool:
    if not row:
        return False
    sampler = _first_text(row, ("sampler_type", "rrk_sampler_type")).lower()
    if sampler != "quantum_circuit":
        return False
    return all(
        math.isfinite(_first_float(row, keys)) and _first_float(row, keys) > 0.0
        for keys in (
            ("p_mle", "rrk_p_mle"),
            ("ci_low", "rrk_ci_low"),
            ("ci_high", "rrk_ci_high"),
        )
    )


def _best_weighted_row(rows: List[Dict[str, Any]], target: float) -> Dict[str, Any]:
    candidates = _rows_for_target(rows, target)
    if not candidates:
        return {}

    def score(row: Dict[str, Any]) -> Tuple[float, float, float]:
        histories = _float(row.get("histories"), -math.inf)
        rel_se = _float(row.get("relative_se_weighted"), math.inf)
        steps = _float(row.get("steps"), -math.inf)
        return (histories, -rel_se, steps)

    # Some tables contain short smoke-test rows.  Prefer the largest history
    # count, then the smallest weighted-MC relative SE for the plotted series.
    return max(candidates, key=score)


def _best_rrk_row(rows: List[Dict[str, Any]], target: float) -> Dict[str, Any]:
    candidates = _rows_for_target(rows, target)
    if not candidates:
        return {}

    def score(row: Dict[str, Any]) -> Tuple[int, int, float]:
        sampler = _first_text(row, ("sampler_type", "rrk_sampler_type")).lower()
        quantum = 1 if sampler == "quantum_circuit" else 0
        effective = 1 if _truthy(_first_text(row, ("actual_RRK_AE_fit_effective", "fit_effective"))) else 0
        shots = _float(row.get("shots_per_power"), _float(row.get("total_shots"), 0.0))
        return (quantum, effective, shots)

    # Panel B must use quantum-circuit rows.  If a future table accidentally
    # lacks that sampler label, the highest-scoring row remains a fallback.
    return max(candidates, key=score)


def _best_boundary_row(rows: List[Dict[str, Any]], target: float) -> Dict[str, Any]:
    candidates = _rows_for_target(rows, target)
    if not candidates:
        return {}

    def score(row: Dict[str, Any]) -> Tuple[int, int]:
        sampler = _first_text(row, ("rrk_sampler_type", "sampler_type")).lower()
        quantum = 1 if sampler == "quantum_circuit" else 0
        run_exists = 1 if _truthy(row.get("actual_RRK_AE_run_exists")) else 0
        return (quantum, run_exists)

    return max(candidates, key=score)


def _choose_value(rows: Sequence[Dict[str, Any]], keys: Sequence[str], default: float = math.nan) -> float:
    for row in rows:
        if not row:
            continue
        value = _first_float(row, keys)
        if math.isfinite(value):
            return value
    return default


def _format_advantage(value: float) -> str:
    if not math.isfinite(value) or value <= 0.0:
        return ""
    if value < 100:
        return f"{value:.1f}x"
    return f"{value:.0f}x"


def _build_plot_data(
    full3d_rows: List[Dict[str, Any]],
    weighted_rows: List[Dict[str, Any]],
    rrk_rows: List[Dict[str, Any]],
    boundary_rows: List[Dict[str, Any]],
    targets: Sequence[float],
) -> Tuple[List[Dict[str, float]], List[Dict[str, float]], List[Dict[str, float]]]:
    resource_rows: List[Dict[str, float]] = []
    rrk_estimate_rows: List[Dict[str, float]] = []
    weighted_estimate_rows: List[Dict[str, float]] = []

    for target in targets:
        weighted = _best_weighted_row(weighted_rows, target)
        rrk = _best_rrk_row(rrk_rows, target)
        boundary = _best_boundary_row(boundary_rows, target)
        full3d = _rows_for_target(full3d_rows, target)
        full3d_best = full3d[0] if full3d else {}

        preferred = (rrk, boundary, weighted, full3d_best)
        resource_rows.append(
            {
                "p_target": target,
                "naive_mc_histories": _choose_value(preferred, ("naive_MC_required_histories_R=0.1",)),
                "weighted_mc_histories": _choose_value(
                    (rrk, boundary, weighted),
                    ("weighted_MC_histories_used", "weighted_MC_histories", "histories"),
                ),
                "ideal_rrk_oracle_calls": _choose_value(
                    (rrk, boundary),
                    ("ideal_RRK_oracle_calls", "RRK_oracle_calls"),
                ),
                "actual_ae_oracle_calls": _choose_value(
                    (rrk, boundary),
                    ("actual_fixed_depth_AE_total_oracle_calls",),
                ),
                "actual_ae_advantage": _choose_value(
                    (rrk, boundary),
                    ("query_advantage_ratio_actual_fixed_depth_R=0.1",),
                ),
            }
        )

        rrk_estimate_rows.append(
            {
                "p_target": target,
                "exact": _choose_value((rrk, boundary), ("exact_p", "rrk_exact_p"), target),
                "p_mle": _choose_value((rrk, boundary), ("p_mle", "rrk_p_mle")),
                "ci_low": _choose_value((rrk, boundary), ("ci_low", "rrk_ci_low")),
                "ci_high": _choose_value((rrk, boundary), ("ci_high", "rrk_ci_high")),
                "has_quantum_ae_fit": 1.0 if _row_has_quantum_fit(rrk) or _row_has_quantum_fit(boundary) else 0.0,
            }
        )

        weighted_estimate_rows.append(
            {
                "p_target": target,
                "p_weighted": _choose_value(
                    (weighted, full3d_best),
                    ("p_rare_weighted_hat", "p_rare_Q"),
                ),
                "se_weighted": _choose_value(
                    (weighted, full3d_best),
                    ("se_rare_weighted", "SE_rare_Q"),
                ),
            }
        )

    return resource_rows, rrk_estimate_rows, weighted_estimate_rows


def _setup_matplotlib():
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import LogLocator, NullFormatter

    plt.rcParams.update(
        {
            "font.family": "Times New Roman",
            "font.serif": ["Times New Roman"],
            "mathtext.fontset": "stix",
            "font.size": 23.0,
            "axes.titlesize": 29.5,
            "axes.labelsize": 27.0,
            "legend.fontsize": 25.0,
            "xtick.labelsize": 25.0,
            "ytick.labelsize": 25.0,
            "axes.linewidth": 1.45,
            "lines.linewidth": 3.65,
            "lines.markersize": 13.0,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
        }
    )
    return plt, LogLocator, NullFormatter


def _valid_series(rows: List[Dict[str, float]], ykey: str) -> Tuple[List[float], List[float]]:
    pairs = []
    for row in rows:
        x = row["p_target"]
        y = row.get(ykey, math.nan)
        if math.isfinite(x) and math.isfinite(y) and x > 0.0 and y > 0.0:
            pairs.append((x, y))
    return [x for x, _ in pairs], [y for _, y in pairs]


def plot_figure(
    resource_rows: List[Dict[str, float]],
    rrk_estimate_rows: List[Dict[str, float]],
    weighted_estimate_rows: List[Dict[str, float]],
    targets: Sequence[float],
    outdir: Path,
) -> Tuple[Path, Path]:
    plt, LogLocator, NullFormatter = _setup_matplotlib()
    import numpy as np

    colors = {
        "naive": "#8E0F31",
        "accent": "#D98380",
        "actual": "#024163",
        "ideal": "#77AECD",
        "truth": "#303030",
        "ci": "#B8C7CD",
    }

    fig, (ax_a, ax_b) = plt.subplots(1, 2, figsize=(20.8, 7.75), constrained_layout=True)

    x_ticks = list(targets)
    x_labels = [_target_label(x) for x in x_ticks]
    x_min = min(targets)
    x_max = max(targets)

    resource_styles = [
        ("naive_mc_histories", "Naive analog MC (R=0.1)", "o", "-", colors["naive"], 1.0, 13.4),
        ("ideal_rrk_oracle_calls", "Ideal RRK oracle calls", "^", "--", colors["ideal"], 1.0, 15.2),
        ("actual_ae_oracle_calls", "Fixed-depth AE-MLE calls", "D", "-", colors["actual"], 1.0, 14.4),
    ]
    for key, label, marker, linestyle, color, alpha, markersize in resource_styles:
        xs, ys = _valid_series(resource_rows, key)
        ax_a.plot(
            xs,
            ys,
            marker=marker,
            linestyle=linestyle,
            color=color,
            alpha=alpha,
            markersize=markersize,
            markeredgecolor="white",
            markeredgewidth=1.15,
            label=label,
        )

    for idx, row in enumerate(resource_rows):
        x = row["p_target"]
        y = row.get("actual_ae_oracle_calls", math.nan)
        label = _format_advantage(row.get("actual_ae_advantage", math.nan))
        if not label or not math.isfinite(y):
            continue
        ax_a.annotate(
            label,
            xy=(x, y),
            xytext=(0, -24),
            textcoords="offset points",
            fontsize=23.0,
            color="#000000",
            ha="center",
            va="top",
        )

    ax_a.set_title("Resource comparison", pad=14)
    ax_a.set_xlabel("Target probability (log scale)")
    ax_a.set_ylabel("Resource metric (log scale)")
    ax_a.set_xscale("log")
    ax_a.set_yscale("log")
    ax_a.set_xlim(x_max * 2.0, x_min * 0.5)
    ax_a.set_ylim(4e2, 2.0e13)
    ax_a.set_xticks(x_ticks)
    ax_a.set_xticklabels(x_labels)
    ax_a.xaxis.set_minor_locator(LogLocator(base=10.0, subs=()))
    ax_a.yaxis.set_minor_locator(LogLocator(base=10.0, subs=range(2, 10)))
    ax_a.yaxis.set_minor_formatter(NullFormatter())
    ax_a.grid(True, which="major", color="#d5d5d5", linewidth=0.85, alpha=0.76)
    ax_a.grid(False, which="minor")
    ax_a.legend(loc="upper left", frameon=False, handlelength=3.1, borderaxespad=0.16, labelspacing=0.58)
    ax_a.text(-0.15, 1.06, "(a)", transform=ax_a.transAxes, fontsize=35.0, fontweight="bold")

    rrk_valid = [
        row
        for row in rrk_estimate_rows
        if all(
            math.isfinite(row.get(key, math.nan)) and row.get(key, math.nan) > 0.0
            for key in ("p_target", "exact", "p_mle", "ci_low", "ci_high")
        )
    ]
    norm_values: List[float] = [1.0]
    if rrk_valid:
        xs = [row["p_target"] for row in rrk_valid]
        ys = [row["p_mle"] / row["exact"] for row in rrk_valid]
        lows = [row["ci_low"] / row["exact"] for row in rrk_valid]
        highs = [row["ci_high"] / row["exact"] for row in rrk_valid]
        norm_values.extend(ys)
        norm_values.extend(lows)
        norm_values.extend(highs)
        order = np.argsort(np.log10(xs))
        log_x = np.log10(np.array(xs, dtype=float))[order]
        x_grid = np.logspace(log_x[0], log_x[-1], 160)
        grid_log = np.log10(x_grid)
        low_grid = np.interp(grid_log, log_x, np.array(lows, dtype=float)[order])
        high_grid = np.interp(grid_log, log_x, np.array(highs, dtype=float)[order])
        ax_b.fill_between(
            x_grid,
            low_grid,
            high_grid,
            color=colors["ci"],
            alpha=0.24,
            linewidth=0.7,
            edgecolor=colors["ci"],
            zorder=2,
        )
        ax_b.plot(
            xs,
            ys,
            marker="o",
            linestyle="-",
            color=colors["actual"],
            markersize=15.0,
            markeredgecolor="white",
            markeredgewidth=1.15,
            label="RRK AE-MLE, 95% CI",
            zorder=4,
        )

    ax_b.axhline(1.0, linestyle="--", color=colors["truth"], linewidth=1.9, alpha=0.95, label="Exact reference", zorder=1)
    ax_b.set_title("Normalized AE-MLE accuracy", pad=14)
    ax_b.set_xlabel("Target probability (log scale)")
    ax_b.set_ylabel("AE-MLE estimate / exact target")
    ax_b.set_xscale("log")
    ax_b.set_xlim(x_max * 2.0, x_min * 0.5)
    ax_b.set_ylim(0.92, 1.06)
    ax_b.set_xticks(x_ticks)
    ax_b.set_xticklabels(x_labels)
    ax_b.xaxis.set_minor_locator(LogLocator(base=10.0, subs=()))
    ax_b.grid(True, which="major", color="#d5d5d5", linewidth=0.85, alpha=0.76)
    ax_b.grid(False, which="minor")
    ax_b.legend(loc="upper right", frameon=False, handlelength=2.9, borderaxespad=0.16, labelspacing=0.62)
    ax_b.text(-0.15, 1.06, "(b)", transform=ax_b.transAxes, fontsize=35.0, fontweight="bold")

    for ax in (ax_a, ax_b):
        for spine in ("top", "right"):
            ax.spines[spine].set_visible(True)
            ax.spines[spine].set_linewidth(1.45)
        ax.tick_params(axis="both", which="major", length=6.0, width=1.15, top=False, right=False, labeltop=False, labelright=False)
        ax.tick_params(axis="both", which="minor", length=3.3, width=0.85, top=False, right=False)

    outdir.mkdir(parents=True, exist_ok=True)
    png_path = outdir / "extension_main_figure.png"
    pdf_path = outdir / "extension_main_figure.pdf"
    fig.savefig(png_path, dpi=300, bbox_inches="tight")
    fig.savefig(pdf_path, bbox_inches="tight")
    plt.close(fig)
    return png_path, pdf_path


def build_argparser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="Plot the paper main figure for the rare-response / RRK extension.")
    ap.add_argument("--full3d", default=INPUT_DEFAULTS["full3d"])
    ap.add_argument("--weighted-mc", default=INPUT_DEFAULTS["weighted_mc"])
    ap.add_argument("--rrk-table", default=INPUT_DEFAULTS["rrk_table"])
    ap.add_argument("--boundary-summary", default=INPUT_DEFAULTS["boundary_summary"])
    ap.add_argument("--targets", default=",".join(f"{x:g}" for x in DEFAULT_TARGETS))
    ap.add_argument("--outdir", default=os.path.join("outputs", "extension", "final", "figures"))
    return ap


def main() -> int:
    args = build_argparser().parse_args()
    targets = _parse_targets(args.targets)
    paths = {
        "full3d": Path(args.full3d),
        "weighted_mc": Path(args.weighted_mc),
        "rrk_table": Path(args.rrk_table),
        "boundary_summary": Path(args.boundary_summary),
    }

    full3d_rows = _read_csv(paths["full3d"])
    weighted_rows = _read_csv(paths["weighted_mc"])
    rrk_rows = _read_csv(paths["rrk_table"])
    boundary_rows = _read_csv(paths["boundary_summary"])

    resource_rows, rrk_estimate_rows, weighted_estimate_rows = _build_plot_data(
        full3d_rows,
        weighted_rows,
        rrk_rows,
        boundary_rows,
        targets,
    )
    png_path, pdf_path = plot_figure(
        resource_rows,
        rrk_estimate_rows,
        weighted_estimate_rows,
        targets,
        Path(args.outdir),
    )

    found_by_file = {
        "full3d": _target_set(full3d_rows, targets),
        "weighted_mc": _target_set(weighted_rows, targets),
        "rrk_table": _target_set(rrk_rows, targets),
        "boundary_summary": _target_set(boundary_rows, targets),
    }
    found_all = set(targets).issubset(set().union(*found_by_file.values()))
    missing = [target for target in targets if target not in set().union(*found_by_file.values())]
    missing_ae_fit = [
        row["p_target"]
        for row in rrk_estimate_rows
        if row.get("has_quantum_ae_fit", 0.0) < 0.5
        or not all(
            math.isfinite(row.get(key, math.nan)) and row.get(key, math.nan) > 0.0
            for key in ("p_mle", "ci_low", "ci_high")
        )
    ]

    print("Input files used:")
    for key, path in paths.items():
        row_count = {
            "full3d": len(full3d_rows),
            "weighted_mc": len(weighted_rows),
            "rrk_table": len(rrk_rows),
            "boundary_summary": len(boundary_rows),
        }[key]
        found_text = ", ".join(_target_text(x) for x in targets if x in found_by_file[key]) or "none"
        print(f"  - {path} ({row_count} rows; targets: {found_text})")
    print(f"All target probabilities found: {'yes' if found_all else 'no'}")
    if missing:
        print("Missing target probabilities: " + ", ".join(_target_text(x) for x in missing))
    if missing_ae_fit:
        print("Missing quantum-circuit AE fit targets: " + ", ".join(_target_text(x) for x in missing_ae_fit))
    else:
        print("Missing quantum-circuit AE fit targets: none")
    print("Output figure paths:")
    print(f"  - {png_path}")
    print(f"  - {pdf_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
