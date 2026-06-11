"""Prepare rare-response boundary CSVs and optional Matplotlib figures."""

from __future__ import annotations

import argparse
import csv
import glob
import json
import math
import os
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional


def _float_or_none(value: Any) -> Optional[float]:
    if value is None:
        return None
    text = str(value).strip()
    if text == "":
        return None
    try:
        return float(text)
    except ValueError:
        return None


def _required_histories(p: float, rel_error: float) -> float:
    p = float(p)
    if p <= 0.0:
        return math.inf
    return max((1.0 - p) / ((float(rel_error) ** 2) * p), 0.0)


def _read_csv_rows(paths: Iterable[Path]) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    for path in paths:
        if not path.exists():
            continue
        with path.open("r", newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                row["_source_csv"] = str(path)
                rows.append(dict(row))
    return rows


def _read_json(path: Path) -> Dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def _discover_rare_csvs(inputs: List[str]) -> List[Path]:
    if inputs:
        out: List[Path] = []
        for item in inputs:
            matches = glob.glob(item)
            if matches:
                out.extend(Path(x) for x in matches)
            else:
                out.append(Path(item))
        return sorted(set(out))
    return sorted(
        Path(x)
        for x in glob.glob(
            os.path.join("outputs", "extension", "rare_response", "targets", "rare_response_targets_s*.csv")
        )
    )


def _mc_lookup(paths: List[str]) -> Dict[float, Dict[str, Any]]:
    out: Dict[float, Dict[str, Any]] = {}
    for item in paths:
        for match in glob.glob(item):
            js = _read_json(Path(match))
            p_target = _float_or_none(js.get("p_target"))
            if p_target is not None:
                out[float(p_target)] = js
    return out


def _nearest_mc(mc: Dict[float, Dict[str, Any]], p_target: float) -> Optional[Dict[str, Any]]:
    if not mc:
        return None
    best_key = min(mc.keys(), key=lambda x: abs(math.log10(x) - math.log10(p_target)))
    if abs(math.log10(best_key) - math.log10(p_target)) < 1e-9:
        return mc[best_key]
    return None


def build_boundary_rows(rare_rows: List[Dict[str, Any]], mc: Dict[float, Dict[str, Any]]) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    for row in rare_rows:
        p_target = _float_or_none(row.get("p_target"))
        if p_target is None:
            continue
        p_detect = _float_or_none(row.get("p_detect_reach"))
        eta = _float_or_none(row.get("eta"))
        weighted_mc = _nearest_mc(mc, p_target)
        out.append(
            {
                "steps": row.get("steps", ""),
                "p_detect_reach": "" if p_detect is None else p_detect,
                "p_target": p_target,
                "eta": "" if eta is None else eta,
                "feasible": row.get("feasible", ""),
                "naive_MC_required_histories_R=0.5": _required_histories(p_target, 0.5),
                "naive_MC_required_histories_R=0.2": _required_histories(p_target, 0.2),
                "naive_MC_required_histories_R=0.1": _required_histories(p_target, 0.1),
                "weighted_MC_histories": "" if weighted_mc is None else weighted_mc.get("histories", ""),
                "weighted_MC_SE": "" if weighted_mc is None else weighted_mc.get("se_rare_weighted", ""),
                "future_AE_oracle_queries": "",
                "source_csv": row.get("_source_csv", ""),
            }
        )
    return out


def _write_csv(path: Path, rows: List[Dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "steps",
        "p_detect_reach",
        "p_target",
        "eta",
        "feasible",
        "naive_MC_required_histories_R=0.5",
        "naive_MC_required_histories_R=0.2",
        "naive_MC_required_histories_R=0.1",
        "weighted_MC_histories",
        "weighted_MC_SE",
        "future_AE_oracle_queries",
        "source_csv",
    ]
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for row in rows:
            w.writerow({k: row.get(k, "") for k in fieldnames})


def _plot(rows: List[Dict[str, Any]], outdir: Path) -> List[Path]:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    out_paths: List[Path] = []
    feasible = [
        r
        for r in rows
        if str(r.get("feasible", "")).lower() in ("true", "1", "yes")
        and _float_or_none(r.get("eta")) is not None
    ]
    if feasible:
        xs = [_float_or_none(r["p_target"]) for r in feasible]
        ys = [_float_or_none(r["eta"]) for r in feasible]
        plt.figure()
        plt.loglog(xs, ys, marker="o")
        plt.xlabel("Target rare response probability")
        plt.ylabel("Response efficiency eta")
        plt.title("Rare-response thinning factor")
        plt.grid(True, which="both", alpha=0.3)
        path = outdir / "p_target_vs_eta.png"
        plt.savefig(path, dpi=180, bbox_inches="tight")
        plt.close()
        out_paths.append(path)

    if rows:
        xs = [_float_or_none(r["p_target"]) for r in rows]
        plt.figure()
        for rel in ("0.5", "0.2", "0.1"):
            ys = [_float_or_none(r[f"naive_MC_required_histories_R={rel}"]) for r in rows]
            plt.loglog(xs, ys, marker="o", label=f"R={rel}")
        plt.xlabel("Target rare response probability")
        plt.ylabel("Naive MC required histories")
        plt.title("Naive MC cost boundary")
        plt.grid(True, which="both", alpha=0.3)
        plt.legend()
        path = outdir / "p_target_vs_naive_mc_histories.png"
        plt.savefig(path, dpi=180, bbox_inches="tight")
        plt.close()
        out_paths.append(path)

    weighted = [r for r in rows if _float_or_none(r.get("weighted_MC_SE")) is not None]
    if weighted:
        xs = [_float_or_none(r["p_target"]) for r in weighted]
        ys = [_float_or_none(r["weighted_MC_SE"]) for r in weighted]
        plt.figure()
        plt.loglog(xs, ys, marker="o")
        plt.xlabel("Target rare response probability")
        plt.ylabel("Weighted MC standard error")
        plt.title("Weighted MC rare-response reference")
        plt.grid(True, which="both", alpha=0.3)
        path = outdir / "p_target_vs_weighted_mc_se.png"
        plt.savefig(path, dpi=180, bbox_inches="tight")
        plt.close()
        out_paths.append(path)

    return out_paths


def build_argparser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="Plot/preprocess rare-response advantage boundaries.")
    ap.add_argument("--rare-targets-csv", nargs="*", default=[], help="CSV paths or globs. Defaults to outputs/extension/rare_response/targets/*.csv.")
    ap.add_argument("--mc-rare-json", nargs="*", default=[], help="Optional rare MC results.json paths or globs.")
    ap.add_argument("--outdir", default=os.path.join("outputs", "extension", "rare_response", "boundary_reference"))
    ap.add_argument("--no-plots", action="store_true")
    return ap


def main() -> int:
    args = build_argparser().parse_args()
    outdir = Path(args.outdir)
    csv_paths = _discover_rare_csvs(args.rare_targets_csv)
    rare_rows = _read_csv_rows(csv_paths)
    mc = _mc_lookup(args.mc_rare_json)
    rows = build_boundary_rows(rare_rows, mc)
    out_csv = outdir / "rare_response_boundary.csv"
    _write_csv(out_csv, rows)
    print(f"Wrote {out_csv}")

    if not args.no_plots and rows:
        try:
            paths = _plot(rows, outdir)
            for path in paths:
                print(f"Wrote {path}")
        except Exception as exc:
            print(f"Skipped plots: {exc!r}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
