"""Collect weighted rare-response MC outputs into a compact summary."""

from __future__ import annotations

import argparse
import csv
import glob
import json
import math
import os
import subprocess
from pathlib import Path
from typing import Any, Dict, List


def _read_json(path: Path) -> Dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def _float(value: Any, default: float = 0.0) -> float:
    try:
        if value in ("", None):
            return default
        if str(value).lower() == "inf":
            return math.inf
        return float(value)
    except Exception:
        return default


def _cmd(args: List[Any]) -> str:
    return subprocess.list2cmdline([str(x) for x in args])


def _flatten(path: Path, js: Dict[str, Any]) -> Dict[str, Any]:
    p_weighted = _float(js.get("p_rare_weighted_hat"))
    se_weighted = _float(js.get("se_rare_weighted"))
    rel_se = "" if p_weighted <= 0.0 else se_weighted / p_weighted
    req = js.get("naive_MC_required_histories", {}) if isinstance(js.get("naive_MC_required_histories", {}), dict) else {}
    return {
        "path": str(path),
        "steps": int(js.get("steps", 0) or 0),
        "histories": int(js.get("histories", 0) or 0),
        "seed": int(js.get("seed", 0) or 0),
        "p_target": js.get("p_target", ""),
        "eta": js.get("eta", ""),
        "p_detect_reach_hat": js.get("p_detect_reach_hat", ""),
        "analog_rare_count": js.get("analog_rare_count", ""),
        "detect_reach_count": js.get("detect_reach_count", ""),
        "p_rare_analog_hat": js.get("p_rare_analog_hat", ""),
        "p_rare_weighted_hat": js.get("p_rare_weighted_hat", ""),
        "se_rare_weighted": js.get("se_rare_weighted", ""),
        "relative_se_weighted": rel_se,
        "naive_MC_required_histories_R=0.5": req.get("R=0.5", ""),
        "naive_MC_required_histories_R=0.2": req.get("R=0.2", ""),
        "naive_MC_required_histories_R=0.1": req.get("R=0.1", ""),
        "feasible": js.get("feasible", ""),
        "reason": js.get("reason", ""),
    }


def _write_csv(path: Path, rows: List[Dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "steps",
        "histories",
        "seed",
        "p_target",
        "eta",
        "p_detect_reach_hat",
        "detect_reach_count",
        "analog_rare_count",
        "p_rare_analog_hat",
        "p_rare_weighted_hat",
        "se_rare_weighted",
        "relative_se_weighted",
        "naive_MC_required_histories_R=0.5",
        "naive_MC_required_histories_R=0.2",
        "naive_MC_required_histories_R=0.1",
        "feasible",
        "reason",
        "path",
    ]
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for row in rows:
            w.writerow({k: row.get(k, "") for k in fieldnames})


def _write_recommendations(path: Path, python_cmd: str, histories: int, targets: List[float], steps: List[int]) -> None:
    lines = [
        "@echo off",
        "REM Recommended weighted rare-response MC commands.",
        "REM These are not launched automatically.",
        "",
    ]
    for step in steps:
        for target in targets:
            label = f"{target:.0e}".replace("+", "").replace("-", "m")
            lines.append(
                _cmd(
                    [
                        python_cmd,
                        "tools\\rare_response_mc.py",
                        "--steps",
                        step,
                        "--histories",
                        histories,
                        "--seed",
                        1234,
                        "--p-target",
                        f"{target:g}",
                        "--outdir",
                        f"outputs\\extension\\rare_response\\mc_runs\\recommended_s{step}_h{histories}_target{label}_seed1234",
                    ]
                )
            )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_argparser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="Collect weighted rare-response MC outputs.")
    ap.add_argument("--root", default=os.path.join("outputs", "extension", "rare_response", "mc_runs"))
    ap.add_argument("--outdir", default=os.path.join("outputs", "extension", "rare_response", "mc_summary"))
    ap.add_argument("--recommended-histories", type=int, default=50000)
    ap.add_argument("--recommended-targets", default="1e-6,1e-7,1e-8,1e-9,1e-10")
    ap.add_argument("--recommended-steps", default="12,15")
    ap.add_argument("--python", default="python")
    return ap


def main() -> int:
    args = build_argparser().parse_args()
    root = Path(args.root)
    rows = [_flatten(Path(p), _read_json(Path(p))) for p in glob.glob(str(root / "*" / "results.json"))]
    rows = sorted(rows, key=lambda r: (int(r.get("steps", 0)), _float(r.get("p_target")), int(r.get("histories", 0))))

    outdir = Path(args.outdir)
    out_csv = outdir / "weighted_rare_mc_summary.csv"
    _write_csv(out_csv, rows)

    targets = [float(x.strip()) for x in str(args.recommended_targets).split(",") if x.strip()]
    steps = [int(x.strip()) for x in str(args.recommended_steps).split(",") if x.strip()]
    rec = outdir / "recommended_weighted_rare_mc_commands.cmd"
    _write_recommendations(rec, args.python, int(args.recommended_histories), targets, steps)

    with (outdir / "weighted_rare_mc_summary.json").open("w", encoding="utf-8") as f:
        json.dump(
            {
                "phase": "weighted_rare_mc_summary",
                "rows": rows,
                "recommendation_file": str(rec),
                "notes": [
                    "Existing MC outputs were collected only.",
                    "Recommended commands were generated but not launched.",
                ],
            },
            f,
            indent=2,
            ensure_ascii=False,
            allow_nan=False,
        )
    print(f"Wrote {out_csv}")
    print(f"Wrote {rec}")
    if not rows:
        print("No rare-response MC results found; use the recommendation file to create short references.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
