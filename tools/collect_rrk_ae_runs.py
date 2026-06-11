"""Collect RRK fixed-depth AE fit outputs after cloud runs."""

from __future__ import annotations

import argparse
import csv
import glob
import json
import math
import os
from pathlib import Path
from typing import Any, Dict, List, Optional


def _read_json(path: Path) -> Optional[Dict[str, Any]]:
    if not path.exists():
        return None
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def _read_csv(path: Path) -> List[Dict[str, Any]]:
    if not path.exists():
        return []
    with path.open("r", newline="", encoding="utf-8") as f:
        return [dict(row) for row in csv.DictReader(f)]


def _float(value: Any, default: float = math.nan) -> float:
    try:
        if value in ("", None):
            return default
        return float(value)
    except Exception:
        return default


def _int(value: Any, default: int = 0) -> int:
    try:
        if value in ("", None):
            return default
        return int(float(value))
    except Exception:
        return default


def _join(values: List[Any]) -> str:
    return ",".join(str(v) for v in values)


def _parse_gate_count(value: Any) -> Dict[str, int]:
    if isinstance(value, dict):
        return {str(k): _int(v) for k, v in value.items()}
    if value in ("", None):
        return {}
    try:
        js = json.loads(str(value))
        if isinstance(js, dict):
            return {str(k): _int(v) for k, v in js.items()}
    except Exception:
        return {}
    return {}


def _gate_total(value: Any) -> int:
    return sum(_parse_gate_count(value).values())


def _fit_effective(fit: Dict[str, Any]) -> bool:
    warnings = fit.get("fit_warning", [])
    if not isinstance(warnings, list):
        warnings = [str(warnings)] if warnings not in ("", None) else []
    return "zero_success_all_powers" not in warnings and "boundary_solution_p0" not in warnings


def _fit_path_candidates(root: Path, pattern: str) -> List[Path]:
    pattern = str(pattern or "").strip()
    if not pattern:
        pattern = "**/fit/fixed_depth_ae_fit.json"
    if "**" in pattern:
        paths = list(root.glob(pattern))
    else:
        paths = [Path(p) for p in glob.glob(str(root / pattern))]
        if not paths and pattern == os.path.join("*", "fit", "fixed_depth_ae_fit.json"):
            paths = list(root.glob("**/fit/fixed_depth_ae_fit.json"))
    return sorted({p.resolve() for p in paths if p.exists()})


def _rows_from_run(run_dir: Path, fit: Dict[str, Any], run_js: Optional[Dict[str, Any]]) -> List[Dict[str, Any]]:
    if run_js is not None:
        quantum = run_js.get("quantum", {}) if isinstance(run_js.get("quantum", {}), dict) else {}
        rows = quantum.get("rows", [])
        if isinstance(rows, list) and rows:
            return [dict(r) for r in rows]
    input_path = Path(str(fit.get("input", "")))
    if str(input_path) and not input_path.is_absolute():
        input_path = Path.cwd() / input_path
    if input_path.exists():
        return _read_csv(input_path)
    return _read_csv(run_dir / "rrk_quantum_rows.csv")


def _summarize_fit(path: Path) -> Optional[Dict[str, Any]]:
    fit = _read_json(path)
    if fit is None:
        return None
    run_dir = path.parent.parent
    run_js = _read_json(run_dir / "rrk_smoke_results.json")
    rows = _rows_from_run(run_dir, fit, run_js)
    quantum = run_js.get("quantum", {}) if isinstance(run_js, dict) and isinstance(run_js.get("quantum", {}), dict) else {}

    powers = fit.get("powers_used", [])
    if not powers:
        powers = sorted({_int(r.get("m")) for r in rows})
    shots_values = [_int(r.get("shots")) for r in rows if _int(r.get("shots")) > 0]
    total_success = sum(_int(r.get("success_count")) for r in rows)
    total_shots = sum(shots_values)
    depths = [_int(r.get("circuit_depth")) for r in rows if _int(r.get("circuit_depth")) > 0]
    qubits = [_int(r.get("qubit_count")) for r in rows if _int(r.get("qubit_count")) > 0]
    gate_totals = [_gate_total(r.get("gate_count")) for r in rows]
    max_gate_idx = 0
    if gate_totals:
        max_gate_idx = max(range(len(gate_totals)), key=lambda i: gate_totals[i])

    ci = fit.get("confidence_interval", ["", ""]) if isinstance(fit.get("confidence_interval", []), list) else ["", ""]
    warnings = fit.get("fit_warning", [])
    if not isinstance(warnings, list):
        warnings = [str(warnings)] if warnings not in ("", None) else []

    selected = run_js or {}
    exact = selected.get("exact", {}) if isinstance(selected.get("exact", {}), dict) else {}
    sampler_type = quantum.get("sampler_type") or selected.get("sampler_type") or (rows[0].get("sampler_type", "") if rows else "")
    backend_method = quantum.get("backend_method") or selected.get("backend_method") or (rows[0].get("backend_method", "") if rows else "")
    return {
        "run_dir": str(run_dir),
        "fit_json": str(path),
        "p_target": selected.get("selected_p_target", fit.get("exact_p", "")),
        "layers": _join(selected.get("layers", exact.get("layers", []))) if isinstance(selected.get("layers", exact.get("layers", [])), list) else selected.get("layers", ""),
        "eta": selected.get("selected_eta", exact.get("eta", "")),
        "powers": _join([_int(x) for x in powers]),
        "shots_per_power": shots_values[0] if shots_values and all(x == shots_values[0] for x in shots_values) else _join(shots_values),
        "total_shots": fit.get("total_shots", total_shots),
        "total_success_count": total_success,
        "p_mle": fit.get("p_mle", ""),
        "ci_low": ci[0] if len(ci) > 0 else "",
        "ci_high": ci[1] if len(ci) > 1 else "",
        "exact_p": fit.get("exact_p", exact.get("p_rare_exact", "")),
        "relative_deviation_vs_exact": fit.get("relative_deviation_vs_exact", ""),
        "fit_warnings": ";".join(warnings),
        "fit_effective": _fit_effective(fit),
        "sampler_type": sampler_type or "unknown",
        "backend_method": backend_method or "unknown",
        "total_oracle_calls": fit.get("total_oracle_calls", ""),
        "actual_fixed_depth_AE_total_oracle_calls": fit.get("total_oracle_calls", ""),
        "max_oracle_calls_per_shot": max((_int(r.get("oracle_calls")) for r in rows), default=""),
        "max_circuit_depth": max(depths) if depths else "",
        "max_gate_count_total": max(gate_totals) if gate_totals else "",
        "max_gate_count_json": json.dumps(_parse_gate_count(rows[max_gate_idx].get("gate_count")), sort_keys=True) if rows and gate_totals else "",
        "qubit_count": max(qubits) if qubits else "",
        "total_wall_time_sec": quantum.get("total_wall_time_sec", ""),
        "profile_csv": fit.get("likelihood_profile_csv", ""),
    }


def _write_csv(path: Path, rows: List[Dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "p_target",
        "layers",
        "eta",
        "powers",
        "shots_per_power",
        "total_shots",
        "total_success_count",
        "p_mle",
        "ci_low",
        "ci_high",
        "exact_p",
        "relative_deviation_vs_exact",
        "fit_warnings",
        "fit_effective",
        "sampler_type",
        "backend_method",
        "total_oracle_calls",
        "actual_fixed_depth_AE_total_oracle_calls",
        "max_oracle_calls_per_shot",
        "max_circuit_depth",
        "max_gate_count_total",
        "max_gate_count_json",
        "qubit_count",
        "total_wall_time_sec",
        "profile_csv",
        "fit_json",
        "run_dir",
    ]
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for row in rows:
            w.writerow({k: row.get(k, "") for k in fieldnames})


def build_argparser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="Collect RRK fixed-depth AE run fits.")
    ap.add_argument("--root", default=os.path.join("outputs", "extension", "rrk", "runs"))
    ap.add_argument("--pattern", default=os.path.join("**", "fit", "fixed_depth_ae_fit.json"))
    ap.add_argument("--outdir", default=os.path.join("outputs", "extension", "rrk", "runs_summary"))
    ap.add_argument("--out-csv", default="")
    ap.add_argument("--out-json", default="")
    return ap


def main() -> int:
    args = build_argparser().parse_args()
    root = Path(args.root)
    fit_paths = _fit_path_candidates(root, args.pattern)
    rows = [row for row in (_summarize_fit(path) for path in fit_paths) if row is not None]
    rows = sorted(rows, key=lambda r: (_float(r.get("p_target"), math.inf), str(r.get("sampler_type")), str(r.get("run_dir"))))

    outdir = Path(args.outdir)
    out_csv = Path(args.out_csv) if args.out_csv else outdir / "rrk_ae_runs_summary.csv"
    out_json = Path(args.out_json) if args.out_json else outdir / "rrk_ae_runs_summary.json"
    _write_csv(out_csv, rows)
    out_json.parent.mkdir(parents=True, exist_ok=True)
    with out_json.open("w", encoding="utf-8") as f:
        json.dump({"phase": "rrk_ae_runs_summary", "root": str(root), "rows": rows}, f, indent=2, ensure_ascii=False, allow_nan=False)

    list_path = outdir / "rrk_ae_fit_json_paths.txt"
    list_path.parent.mkdir(parents=True, exist_ok=True)
    list_path.write_text("\n".join(str(p) for p in fit_paths) + ("\n" if fit_paths else ""), encoding="utf-8")

    print(f"Wrote {out_csv}")
    print(f"Wrote {out_json}")
    print(f"Wrote {list_path}")
    if not rows:
        print("No RRK AE fit JSON files found under outputs\\extension\\rrk\\runs yet.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
