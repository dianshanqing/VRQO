"""Build a compact rare-response query advantage boundary summary."""

from __future__ import annotations

import argparse
import csv
import json
import math
import os
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional


def _read_csv(path: Path) -> List[Dict[str, Any]]:
    if not path.exists():
        return []
    with path.open("r", newline="", encoding="utf-8") as f:
        return [dict(row) for row in csv.DictReader(f)]


def _read_json(path: Path) -> Optional[Dict[str, Any]]:
    if not path.exists():
        return None
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def _read_fit_path_list(paths_text: str) -> List[Path]:
    text = str(paths_text or "").strip()
    if not text:
        return []
    if text.startswith("@"):
        list_path = Path(text[1:])
        if not list_path.exists():
            return []
        return [Path(line.strip()) for line in list_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    return [Path(x.strip()) for x in text.split(",") if x.strip()]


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
    if math.isnan(v):
        return str(value)
    return f"{v:.12e}"


def _join(values: Iterable[Any]) -> str:
    return ";".join(str(v) for v in values if v not in ("", None))


def _planner_by_target(rows: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    out: Dict[str, Dict[str, Any]] = {}
    for row in rows:
        key = _target_key(row.get("p_target"))
        if key in out:
            continue
        out[key] = row
    return out


def _weighted_by_target(rows: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    grouped: Dict[str, List[Dict[str, Any]]] = {}
    for row in rows:
        grouped.setdefault(_target_key(row.get("p_target")), []).append(row)

    out: Dict[str, Dict[str, Any]] = {}
    for key, group in grouped.items():
        histories = [_int(r.get("histories")) for r in group]
        rel_ses = [_float(r.get("relative_se_weighted")) for r in group if not math.isnan(_float(r.get("relative_se_weighted")))]
        by_step = []
        for r in sorted(group, key=lambda x: (_int(x.get("steps")), _int(x.get("histories")))):
            by_step.append(f"s{_int(r.get('steps'))}:N{_int(r.get('histories'))}:relSE{r.get('relative_se_weighted', '')}")
        out[key] = {
            "weighted_MC_histories_used": max(histories) if histories else "",
            "weighted_MC_relative_SE": min(rel_ses) if rel_ses else "",
            "weighted_MC_rows_found": len(group),
            "weighted_MC_steps": _join(sorted({_int(r.get("steps")) for r in group})),
            "weighted_MC_by_step": _join(by_step),
        }
    return out


def _archived_by_target(rows: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    grouped: Dict[str, List[Dict[str, Any]]] = {}
    for row in rows:
        grouped.setdefault(_target_key(row.get("p_target")), []).append(row)

    out: Dict[str, Dict[str, Any]] = {}
    for key, group in grouped.items():
        best_by_step: List[Dict[str, Any]] = []
        for step in sorted({_int(r.get("steps")) for r in group}):
            candidates = [r for r in group if _int(r.get("steps")) == step]
            if not candidates:
                continue
            best_by_step.append(max(candidates, key=lambda r: _int(r.get("bond"))))
        rels = [_float(r.get("relative_deviation_rare")) for r in best_by_step if not math.isnan(_float(r.get("relative_deviation_rare")))]
        zvals = [_float(r.get("Z_rare")) for r in best_by_step if not math.isnan(_float(r.get("Z_rare")))]
        out[key] = {
            "archived_MPS_rows_found": len(group),
            "archived_MPS_best_bonds": _join(f"s{_int(r.get('steps'))}:b{_int(r.get('bond'))}" for r in best_by_step),
            "archived_MPS_best_relative_deviation_max_abs": max((abs(x) for x in rels), default=""),
            "archived_MPS_best_Z_rare_max_abs": max((abs(x) for x in zvals), default=""),
        }
    return out


def _fit_payloads(paths_text: str) -> List[Dict[str, Any]]:
    payloads: List[Dict[str, Any]] = []
    for path in _read_fit_path_list(paths_text):
        if not path.exists():
            continue
        js = _read_json(path)
        if js is not None:
            js["fit_json_path"] = str(path)
            run_dir = path.parent.parent
            run_js = _read_json(run_dir / "rrk_smoke_results.json")
            if run_js is not None:
                quantum = run_js.get("quantum", {}) if isinstance(run_js.get("quantum", {}), dict) else {}
                js["p_target"] = run_js.get("selected_p_target", js.get("p_target", ""))
                js["layers"] = run_js.get("layers", js.get("layers", []))
                js["eta"] = run_js.get("selected_eta", js.get("eta", ""))
                js["sampler_type"] = quantum.get("sampler_type", run_js.get("sampler_type", ""))
                js["backend_method"] = quantum.get("backend_method", run_js.get("backend_method", ""))
                js["total_wall_time_sec"] = quantum.get("total_wall_time_sec", "")
            payloads.append(js)
    return payloads


def _fit_by_target(payloads: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    out: Dict[str, Dict[str, Any]] = {}
    for fit in payloads:
        exact = fit.get("exact_p")
        if exact in ("", None):
            exact = fit.get("p_target")
        if exact in ("", None):
            continue
        key = _target_key(exact)
        old = out.get(key)
        if old is None or _fit_score(fit) > _fit_score(old):
            out[key] = fit
    return out


def _fit_score(fit: Dict[str, Any]) -> tuple[int, int, int, int]:
    warnings = fit.get("fit_warning", [])
    if not isinstance(warnings, list):
        warnings = [str(warnings)] if warnings not in ("", None) else []
    effective = int("zero_success_all_powers" not in warnings and "boundary_solution_p0" not in warnings)
    quantum = int(str(fit.get("sampler_type", "")).lower() == "quantum_circuit")
    analytic = int(str(fit.get("sampler_type", "")).lower() == "analytic")
    shots = _int(fit.get("total_shots"))
    return (effective, quantum, analytic, shots)


def _ratio(n: Any, q: Any) -> Any:
    nf = _float(n)
    qf = _float(q)
    if math.isnan(nf) or math.isnan(qf) or qf <= 0.0:
        return ""
    return nf / qf


def build_summary(
    archived_rows: List[Dict[str, Any]],
    weighted_rows: List[Dict[str, Any]],
    planner_rows: List[Dict[str, Any]],
    rrk_fits: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    planner = _planner_by_target(planner_rows)
    weighted = _weighted_by_target(weighted_rows)
    archived = _archived_by_target(archived_rows)
    fits = _fit_by_target(rrk_fits)

    rows: List[Dict[str, Any]] = []
    for key in sorted(planner, key=lambda k: _float(k), reverse=True):
        plan = planner[key]
        q_calls = _float(plan.get("oracle_calls_star"))
        fit = fits.get(key, {})
        ci = fit.get("confidence_interval", ["", ""]) if isinstance(fit.get("confidence_interval", []), list) else ["", ""]
        fit_warnings = fit.get("fit_warning", [])
        if not isinstance(fit_warnings, list):
            fit_warnings = [str(fit_warnings)] if fit_warnings not in ("", None) else []
        effective_fit = bool(fit) and "zero_success_all_powers" not in fit_warnings and "boundary_solution_p0" not in fit_warnings
        actual_calls = _float(fit.get("total_oracle_calls"))
        base = {
            "p_target": plan.get("p_target", ""),
            "naive_MC_required_histories_R=0.5": plan.get("naive_MC_required_histories_R=0.5", ""),
            "naive_MC_required_histories_R=0.2": plan.get("naive_MC_required_histories_R=0.2", ""),
            "naive_MC_required_histories_R=0.1": plan.get("naive_MC_required_histories_R=0.1", ""),
            "weighted_MC_histories_used": "",
            "weighted_MC_relative_SE": "",
            "weighted_MC_rows_found": 0,
            "weighted_MC_steps": "",
            "weighted_MC_by_step": "",
            "RRK_suggested_Grover_power": plan.get("m_star", ""),
            "RRK_oracle_calls": q_calls,
            "ideal_RRK_oracle_calls": q_calls,
            "actual_fixed_depth_AE_total_oracle_calls": "" if math.isnan(actual_calls) else actual_calls,
            "query_advantage_ratio_R=0.5": _ratio(plan.get("naive_MC_required_histories_R=0.5"), q_calls),
            "query_advantage_ratio_R=0.2": _ratio(plan.get("naive_MC_required_histories_R=0.2"), q_calls),
            "query_advantage_ratio_R=0.1": _ratio(plan.get("naive_MC_required_histories_R=0.1"), q_calls),
            "query_advantage_ratio_ideal_R=0.5": _ratio(plan.get("naive_MC_required_histories_R=0.5"), q_calls),
            "query_advantage_ratio_ideal_R=0.2": _ratio(plan.get("naive_MC_required_histories_R=0.2"), q_calls),
            "query_advantage_ratio_ideal_R=0.1": _ratio(plan.get("naive_MC_required_histories_R=0.1"), q_calls),
            "query_advantage_ratio_actual_fixed_depth_R=0.5": _ratio(plan.get("naive_MC_required_histories_R=0.5"), actual_calls),
            "query_advantage_ratio_actual_fixed_depth_R=0.2": _ratio(plan.get("naive_MC_required_histories_R=0.2"), actual_calls),
            "query_advantage_ratio_actual_fixed_depth_R=0.1": _ratio(plan.get("naive_MC_required_histories_R=0.1"), actual_calls),
            "actual_RRK_AE_run_exists": bool(fit),
            "actual_RRK_AE_fit_effective": bool(effective_fit),
            "rrk_p_mle": fit.get("p_mle", ""),
            "rrk_ci_low": ci[0] if len(ci) > 0 else "",
            "rrk_ci_high": ci[1] if len(ci) > 1 else "",
            "rrk_exact_p": fit.get("exact_p", ""),
            "rrk_relative_deviation_vs_exact": fit.get("relative_deviation_vs_exact", ""),
            "rrk_fit_warning": _join(fit_warnings),
            "rrk_fit_json_path": fit.get("fit_json_path", ""),
            "rrk_sampler_type": fit.get("sampler_type", ""),
            "rrk_backend_method": fit.get("backend_method", ""),
            "rrk_layers": _join(fit.get("layers", [])) if isinstance(fit.get("layers", []), list) else fit.get("layers", ""),
            "rrk_eta": fit.get("eta", ""),
            "rrk_total_wall_time_sec": fit.get("total_wall_time_sec", ""),
            "archived_MPS_rows_found": 0,
            "archived_MPS_best_bonds": "",
            "archived_MPS_best_relative_deviation_max_abs": "",
            "archived_MPS_best_Z_rare_max_abs": "",
        }
        base.update(weighted.get(key, {}))
        base.update(archived.get(key, {}))
        rows.append(base)
    return rows


def _write_csv(path: Path, rows: List[Dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "p_target",
        "naive_MC_required_histories_R=0.5",
        "naive_MC_required_histories_R=0.2",
        "naive_MC_required_histories_R=0.1",
        "weighted_MC_histories_used",
        "weighted_MC_relative_SE",
        "weighted_MC_rows_found",
        "weighted_MC_steps",
        "weighted_MC_by_step",
        "RRK_suggested_Grover_power",
        "RRK_oracle_calls",
        "ideal_RRK_oracle_calls",
        "actual_fixed_depth_AE_total_oracle_calls",
        "query_advantage_ratio_R=0.5",
        "query_advantage_ratio_R=0.2",
        "query_advantage_ratio_R=0.1",
        "query_advantage_ratio_ideal_R=0.5",
        "query_advantage_ratio_ideal_R=0.2",
        "query_advantage_ratio_ideal_R=0.1",
        "query_advantage_ratio_actual_fixed_depth_R=0.5",
        "query_advantage_ratio_actual_fixed_depth_R=0.2",
        "query_advantage_ratio_actual_fixed_depth_R=0.1",
        "actual_RRK_AE_run_exists",
        "actual_RRK_AE_fit_effective",
        "rrk_p_mle",
        "rrk_ci_low",
        "rrk_ci_high",
        "rrk_exact_p",
        "rrk_relative_deviation_vs_exact",
        "rrk_fit_warning",
        "rrk_fit_json_path",
        "rrk_sampler_type",
        "rrk_backend_method",
        "rrk_layers",
        "rrk_eta",
        "rrk_total_wall_time_sec",
        "archived_MPS_rows_found",
        "archived_MPS_best_bonds",
        "archived_MPS_best_relative_deviation_max_abs",
        "archived_MPS_best_Z_rare_max_abs",
    ]
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for row in rows:
            w.writerow({k: row.get(k, "") for k in fieldnames})


def build_argparser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="Build rare-response advantage boundary summary.")
    ap.add_argument(
        "--archived-summary",
        default=os.path.join("outputs", "extension", "rare_response", "archived_validation", "archived_highbond_rare_response.csv"),
    )
    ap.add_argument(
        "--weighted-mc-summary",
        default=os.path.join("outputs", "extension", "rare_response", "mc_summary", "weighted_rare_mc_summary.csv"),
    )
    ap.add_argument(
        "--rrk-plan",
        default=os.path.join("outputs", "extension", "rrk", "plan", "rrk_amplification_plan.csv"),
    )
    ap.add_argument("--rrk-fit-json", default="", help="Optional comma-separated RRK fixed-depth AE fit JSON paths.")
    ap.add_argument("--outdir", default=os.path.join("outputs", "extension", "rrk", "advantage_boundary"))
    ap.add_argument("--out-csv", default="")
    ap.add_argument("--out-json", default="")
    return ap


def main() -> int:
    args = build_argparser().parse_args()
    archived_rows = _read_csv(Path(args.archived_summary))
    weighted_rows = _read_csv(Path(args.weighted_mc_summary))
    planner_rows = _read_csv(Path(args.rrk_plan))
    if not planner_rows:
        raise SystemExit(f"RRK plan CSV not found or empty: {args.rrk_plan}")
    fits = _fit_payloads(args.rrk_fit_json)
    rows = build_summary(archived_rows, weighted_rows, planner_rows, fits)

    outdir = Path(args.outdir)
    out_csv = Path(args.out_csv) if args.out_csv else outdir / "advantage_boundary_summary.csv"
    out_json = Path(args.out_json) if args.out_json else outdir / "advantage_boundary_summary.json"
    _write_csv(out_csv, rows)
    out_json.parent.mkdir(parents=True, exist_ok=True)
    with out_json.open("w", encoding="utf-8") as f:
        json.dump(
            {
                "phase": "advantage_boundary_summary",
                "inputs": {
                    "archived_summary": str(args.archived_summary),
                    "weighted_mc_summary": str(args.weighted_mc_summary),
                    "rrk_plan": str(args.rrk_plan),
                    "rrk_fit_json": str(args.rrk_fit_json),
                },
                "rows": rows,
                "notes": [
                    "RRK oracle calls use the theoretical first maximum m_star from the planner.",
                    "Weighted MC fields are populated only for MC outputs already present on disk.",
                    "Archived MPS fields summarize existing full-3D detect-reach weighted postprocess outputs.",
                ],
            },
            f,
            indent=2,
            ensure_ascii=False,
            allow_nan=False,
        )
    print(f"Wrote {out_csv}")
    print(f"Wrote {out_json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
