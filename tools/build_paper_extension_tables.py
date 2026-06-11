"""Build paper-facing CSV tables for the rare-response extension."""

from __future__ import annotations

import argparse
import csv
import json
import math
import os
from pathlib import Path
from typing import Any, Dict, List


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


def _target_key(value: Any) -> str:
    v = _float(value)
    return str(value) if math.isnan(v) else f"{v:.12e}"


def _target_set(text: str) -> set[str]:
    return {_target_key(x.strip()) for x in str(text).split(",") if x.strip()}


def _ratio(numerator: Any, denominator: Any) -> Any:
    n = _float(numerator)
    d = _float(denominator)
    if math.isnan(n) or math.isnan(d) or d <= 0.0:
        return ""
    return n / d


def _write_csv(path: Path, rows: List[Dict[str, Any]], fieldnames: List[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for row in rows:
            w.writerow({k: row.get(k, "") for k in fieldnames})


def build_full3d_table(rows: List[Dict[str, Any]], targets: set[str]) -> List[Dict[str, Any]]:
    filtered = [r for r in rows if _target_key(r.get("p_target")) in targets]
    grouped: Dict[tuple[int, str], List[Dict[str, Any]]] = {}
    for row in filtered:
        grouped.setdefault((_int(row.get("steps")), _target_key(row.get("p_target"))), []).append(row)

    out: List[Dict[str, Any]] = []
    for (steps, key), group in sorted(grouped.items(), key=lambda item: (item[0][0], _float(item[0][1]))):
        best = max(group, key=lambda r: _int(r.get("bond")))
        out.append(
            {
                "steps": steps,
                "bond": best.get("bond", ""),
                "shots": best.get("shots", ""),
                "truncation": best.get("truncation", ""),
                "p_detect_reach_Q": best.get("p_detect_reach_Q", ""),
                "SE_detect_reach_Q": best.get("SE_detect_reach_Q", ""),
                "exact_p_detect_reach": best.get("exact_p_detect_reach", ""),
                "Z_detect_reach": best.get("Z_detect_reach", ""),
                "p_target": best.get("p_target", ""),
                "eta": best.get("eta", ""),
                "p_rare_Q": best.get("p_rare_Q", ""),
                "SE_rare_Q": best.get("SE_rare_Q", ""),
                "p_rare_exact": best.get("p_rare_exact", ""),
                "relative_deviation_rare": best.get("relative_deviation_rare", ""),
                "Z_rare": best.get("Z_rare", ""),
                "note": "Highest archived bond for this step and target; rare response is weighted postprocess.",
            }
        )
    return out


def build_weighted_mc_table(rows: List[Dict[str, Any]], targets: set[str]) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    for row in sorted(rows, key=lambda r: (_int(r.get("steps")), _float(r.get("p_target")), _int(r.get("histories")))):
        if targets and _target_key(row.get("p_target")) not in targets:
            continue
        out.append(
            {
                "steps": row.get("steps", ""),
                "histories": row.get("histories", ""),
                "p_target": row.get("p_target", ""),
                "eta": row.get("eta", ""),
                "analog_rare_count": row.get("analog_rare_count", ""),
                "p_rare_analog_hat": row.get("p_rare_analog_hat", ""),
                "p_rare_weighted_hat": row.get("p_rare_weighted_hat", ""),
                "se_rare_weighted": row.get("se_rare_weighted", ""),
                "relative_se_weighted": row.get("relative_se_weighted", ""),
                "naive_MC_required_histories_R=0.5": row.get("naive_MC_required_histories_R=0.5", ""),
                "naive_MC_required_histories_R=0.2": row.get("naive_MC_required_histories_R=0.2", ""),
                "naive_MC_required_histories_R=0.1": row.get("naive_MC_required_histories_R=0.1", ""),
                "note": "Weighted MC estimates rare response from detect-reach histories; analog count shows direct rare-event difficulty.",
            }
        )
    return out


def _best_rrk_runs(rows: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    grouped: Dict[str, List[Dict[str, Any]]] = {}
    for row in rows:
        grouped.setdefault(_target_key(row.get("p_target")), []).append(row)
    out: Dict[str, Dict[str, Any]] = {}
    for key, group in grouped.items():
        def score(row: Dict[str, Any]) -> tuple[int, int, int, int]:
            effective = 1 if str(row.get("fit_effective", "")).lower() == "true" else 0
            quantum = 1 if str(row.get("sampler_type", "")).lower() == "quantum_circuit" else 0
            analytic = 1 if str(row.get("sampler_type", "")).lower() == "analytic" else 0
            shots = _int(row.get("total_shots"))
            return (effective, quantum, analytic, shots)

        out[key] = max(group, key=score)
    return out


def _merge_advantage_with_planner(
    advantage_rows: List[Dict[str, Any]],
    planner_rows: List[Dict[str, Any]],
    targets: set[str],
) -> List[Dict[str, Any]]:
    merged: Dict[str, Dict[str, Any]] = {_target_key(row.get("p_target")): dict(row) for row in advantage_rows}
    planner_by_target: Dict[str, Dict[str, Any]] = {}
    for row in planner_rows:
        key = _target_key(row.get("p_target"))
        if targets and key not in targets:
            continue
        if key not in planner_by_target:
            planner_by_target[key] = dict(row)

    for key, plan in planner_by_target.items():
        if key in merged:
            continue
        q_calls = plan.get("oracle_calls_star", "")
        merged[key] = {
            "p_target": plan.get("p_target", ""),
            "naive_MC_required_histories_R=0.5": plan.get("naive_MC_required_histories_R=0.5", ""),
            "naive_MC_required_histories_R=0.2": plan.get("naive_MC_required_histories_R=0.2", ""),
            "naive_MC_required_histories_R=0.1": plan.get("naive_MC_required_histories_R=0.1", ""),
            "RRK_suggested_Grover_power": plan.get("m_star", ""),
            "RRK_oracle_calls": q_calls,
            "ideal_RRK_oracle_calls": q_calls,
            "query_advantage_ratio_R=0.1": _ratio(plan.get("naive_MC_required_histories_R=0.1"), q_calls),
            "query_advantage_ratio_ideal_R=0.1": _ratio(plan.get("naive_MC_required_histories_R=0.1"), q_calls),
        }
    return [merged[key] for key in sorted(merged, key=lambda k: _float(k))]


def build_rrk_advantage_table(advantage_rows: List[Dict[str, Any]], rrk_rows: List[Dict[str, Any]], targets: set[str]) -> List[Dict[str, Any]]:
    rrk_by_target = _best_rrk_runs(rrk_rows)
    out: List[Dict[str, Any]] = []
    for row in sorted(advantage_rows, key=lambda r: _float(r.get("p_target"))):
        key = _target_key(row.get("p_target"))
        if targets and key not in targets:
            continue
        run = rrk_by_target.get(key, {})
        run_note = (
            "Quantum-circuit sampler is the main RRK AE result; analytic sampler is cross-check only."
            if run
            else "Ideal RRK boundary row from planner; fixed-depth AE fit not available yet."
        )
        out.append(
            {
                "p_target": row.get("p_target", ""),
                "naive_MC_required_histories_R=0.5": row.get("naive_MC_required_histories_R=0.5", ""),
                "naive_MC_required_histories_R=0.2": row.get("naive_MC_required_histories_R=0.2", ""),
                "naive_MC_required_histories_R=0.1": row.get("naive_MC_required_histories_R=0.1", ""),
                "RRK_suggested_Grover_power": row.get("RRK_suggested_Grover_power", ""),
                "RRK_oracle_calls": row.get("RRK_oracle_calls", ""),
                "ideal_RRK_oracle_calls": row.get("ideal_RRK_oracle_calls", row.get("RRK_oracle_calls", "")),
                "actual_fixed_depth_AE_total_oracle_calls": run.get("actual_fixed_depth_AE_total_oracle_calls", row.get("actual_fixed_depth_AE_total_oracle_calls", "")),
                "query_advantage_ratio_R=0.1": row.get("query_advantage_ratio_R=0.1", ""),
                "query_advantage_ratio_ideal_R=0.1": row.get("query_advantage_ratio_ideal_R=0.1", row.get("query_advantage_ratio_R=0.1", "")),
                "query_advantage_ratio_actual_fixed_depth_R=0.1": row.get("query_advantage_ratio_actual_fixed_depth_R=0.1", ""),
                "weighted_MC_histories_used": row.get("weighted_MC_histories_used", ""),
                "weighted_MC_relative_SE": row.get("weighted_MC_relative_SE", ""),
                "actual_RRK_AE_fit_effective": run.get("fit_effective", row.get("actual_RRK_AE_fit_effective", "")),
                "sampler_type": run.get("sampler_type", row.get("rrk_sampler_type", "")),
                "backend_method": run.get("backend_method", row.get("rrk_backend_method", "")),
                "powers": run.get("powers", ""),
                "shots_per_power": run.get("shots_per_power", ""),
                "p_mle": run.get("p_mle", row.get("rrk_p_mle", "")),
                "ci_low": run.get("ci_low", row.get("rrk_ci_low", "")),
                "ci_high": run.get("ci_high", row.get("rrk_ci_high", "")),
                "exact_p": run.get("exact_p", row.get("rrk_exact_p", "")),
                "relative_deviation_vs_exact": run.get("relative_deviation_vs_exact", row.get("rrk_relative_deviation_vs_exact", "")),
                "fit_warnings": run.get("fit_warnings", row.get("rrk_fit_warning", "")),
                "max_circuit_depth": run.get("max_circuit_depth", ""),
                "max_gate_count_total": run.get("max_gate_count_total", ""),
                "qubit_count": run.get("qubit_count", ""),
                "note": run_note,
            }
        )
    return out


def build_argparser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="Build paper extension CSV tables.")
    ap.add_argument("--archived-summary", default=os.path.join("outputs", "extension", "rare_response", "archived_validation", "archived_highbond_rare_response.csv"))
    ap.add_argument("--weighted-mc-summary", default=os.path.join("outputs", "extension", "rare_response", "mc_summary", "weighted_rare_mc_summary.csv"))
    ap.add_argument("--advantage-summary", default=os.path.join("outputs", "extension", "rrk", "advantage_boundary", "advantage_boundary_summary.csv"))
    ap.add_argument("--rrk-plan", default=os.path.join("outputs", "extension", "rrk", "plan", "rrk_amplification_plan.csv"))
    ap.add_argument("--rrk-runs-summary", default=os.path.join("outputs", "extension", "rrk", "runs_summary", "rrk_ae_runs_summary.csv"))
    ap.add_argument("--targets", default="1e-6,1e-7,1e-8,1e-9,1e-10")
    ap.add_argument("--outdir", default=os.path.join("outputs", "extension", "final", "tables"))
    return ap


def main() -> int:
    args = build_argparser().parse_args()
    targets = _target_set(args.targets)
    archived = _read_csv(Path(args.archived_summary))
    weighted = _read_csv(Path(args.weighted_mc_summary))
    advantage = _read_csv(Path(args.advantage_summary))
    planner = _read_csv(Path(args.rrk_plan))
    rrk_runs = _read_csv(Path(args.rrk_runs_summary))
    advantage_for_tables = _merge_advantage_with_planner(advantage, planner, targets)

    outdir = Path(args.outdir)
    full3d = build_full3d_table(archived, targets)
    weighted_table = build_weighted_mc_table(weighted, targets)
    rrk_table = build_rrk_advantage_table(advantage_for_tables, rrk_runs, targets)

    _write_csv(
        outdir / "table_full3d_rare_response_validation.csv",
        full3d,
        [
            "steps",
            "bond",
            "shots",
            "truncation",
            "p_detect_reach_Q",
            "SE_detect_reach_Q",
            "exact_p_detect_reach",
            "Z_detect_reach",
            "p_target",
            "eta",
            "p_rare_Q",
            "SE_rare_Q",
            "p_rare_exact",
            "relative_deviation_rare",
            "Z_rare",
            "note",
        ],
    )
    _write_csv(
        outdir / "table_weighted_mc_rare_response.csv",
        weighted_table,
        [
            "steps",
            "histories",
            "p_target",
            "eta",
            "analog_rare_count",
            "p_rare_analog_hat",
            "p_rare_weighted_hat",
            "se_rare_weighted",
            "relative_se_weighted",
            "naive_MC_required_histories_R=0.5",
            "naive_MC_required_histories_R=0.2",
            "naive_MC_required_histories_R=0.1",
            "note",
        ],
    )
    _write_csv(
        outdir / "table_rrk_ae_advantage_boundary.csv",
        rrk_table,
        [
            "p_target",
            "naive_MC_required_histories_R=0.5",
            "naive_MC_required_histories_R=0.2",
            "naive_MC_required_histories_R=0.1",
            "RRK_suggested_Grover_power",
            "RRK_oracle_calls",
            "ideal_RRK_oracle_calls",
            "actual_fixed_depth_AE_total_oracle_calls",
            "query_advantage_ratio_R=0.1",
            "query_advantage_ratio_ideal_R=0.1",
            "query_advantage_ratio_actual_fixed_depth_R=0.1",
            "weighted_MC_histories_used",
            "weighted_MC_relative_SE",
            "actual_RRK_AE_fit_effective",
            "sampler_type",
            "backend_method",
            "powers",
            "shots_per_power",
            "p_mle",
            "ci_low",
            "ci_high",
            "exact_p",
            "relative_deviation_vs_exact",
            "fit_warnings",
            "max_circuit_depth",
            "max_gate_count_total",
            "qubit_count",
            "note",
        ],
    )
    with (outdir / "paper_extension_tables_manifest.json").open("w", encoding="utf-8") as f:
        json.dump(
            {
                "phase": "paper_extension_tables",
                "rows": {
                    "table_full3d_rare_response_validation": len(full3d),
                    "table_weighted_mc_rare_response": len(weighted_table),
                    "table_rrk_ae_advantage_boundary": len(rrk_table),
                },
                "notes": [
                    "Full-3D table uses highest archived bond per step/target.",
                    "RRK analytic sampler rows are cross-checks, not quantum-circuit main evidence.",
                    "RRK planner rows fill missing ideal-boundary targets without creating AE fit fields.",
                ],
            },
            f,
            indent=2,
            ensure_ascii=False,
            allow_nan=False,
        )
    print(f"Wrote {outdir / 'table_full3d_rare_response_validation.csv'}")
    print(f"Wrote {outdir / 'table_weighted_mc_rare_response.csv'}")
    print(f"Wrote {outdir / 'table_rrk_ae_advantage_boundary.csv'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
