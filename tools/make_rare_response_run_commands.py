"""Generate Windows command templates for rare-response workflows.

The generated commands are split by semantic layer:

1. A-only detect-reach MPS scan.  This runs ordinary detect terminal sampling
   once per steps/bond/shots setting.
2. Rare-response postprocess.  This reuses the detect-reach MPS output and
   applies eta from the exact target table for all requested rare probabilities.
3. IQAE/MLAE smoke and long-run templates.
"""

from __future__ import annotations

import argparse
import math
import os
import subprocess
from pathlib import Path
from typing import Iterable, List


def _int_list(text: str) -> List[int]:
    return [int(x.strip()) for x in str(text).split(",") if x.strip()]


def _float_list(text: str) -> List[float]:
    return [float(x.strip()) for x in str(text).split(",") if x.strip()]


def _label_float(value: float) -> str:
    return f"{float(value):.0e}".replace("+", "").replace("-", "m")


def _trunc_label(value: float) -> str:
    return f"{float(value):.0e}".replace("+", "").replace("-", "m")


def _cmd(args: Iterable[object]) -> str:
    return subprocess.list2cmdline([str(x) for x in args])


def _detect_outroot(scan_root: str, step: int, shots: int, bond: int, trunc: float) -> Path:
    return Path(scan_root) / f"detect_reach_s{step}_shots{shots}_bond{bond}_trunc{_trunc_label(trunc)}"


def build_argparser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="Write rare-response workflow command templates.")
    ap.add_argument("--steps-list", default="12,15")
    ap.add_argument("--bonds", default="512,640,768")
    ap.add_argument("--mps-trunc", type=float, default=1e-12)
    ap.add_argument("--shots-list", default="2000,5000,15000")
    ap.add_argument("--targets", default="1e-6,1e-7,1e-8,1e-9,1e-10")
    ap.add_argument("--shot-chunk", type=int, default=300)
    ap.add_argument("--max-parallel", type=int, default=50)
    ap.add_argument("--seed0", type=int, default=1234)
    ap.add_argument("--python", default="python")
    ap.add_argument("--outdir", default=os.path.join("outputs", "extension", "commands"))
    ap.add_argument("--scan-root", default=os.path.join("outputs", "extension", "rare_response", "mps_runs"))
    ap.add_argument("--postprocess-root", default=os.path.join("outputs", "extension", "rare_response", "mps_postprocess"))
    return ap


def _write_detect_scan(args, steps: List[int], bonds: List[int], shots_values: List[int], targets: List[float], outdir: Path) -> Path:
    path = outdir / "detect_reach_mps_scan.cmd"
    lines: List[str] = [
        "@echo off",
        "REM A-only detect-reach MPS scan.",
        "REM Run each steps/bond/shots setting once. Do not repeat by p_target.",
        "REM Rare-response probabilities are computed later by weighted postprocess.",
        "",
    ]
    for step in steps:
        lines.append(f"REM Exact target table for step {step}.")
        lines.append(
            _cmd(
                [
                    args.python,
                    "tools\\exact_reference_solver.py",
                    "--steps",
                    step,
                    "--targets",
                    ",".join(f"{x:g}" for x in targets),
                    "--outdir",
                    "outputs\\exact_reference",
                    "--rare-outdir",
                    "outputs\\rare_response",
                ]
            )
        )
        lines.append("")

    for step in steps:
        for bond in bonds:
            for shots in shots_values:
                num_shards = max(1, int(math.ceil(float(shots) / float(max(1, args.shot_chunk)))))
                max_parallel = min(int(args.max_parallel), num_shards)
                outroot = _detect_outroot(args.scan_root, step, shots, bond, args.mps_trunc)
                extra = (
                    f"--kernel-profile compressed "
                    f"--test-measure-x --test-measure-coins --test-measure-dir "
                    f"--aer-safe-basis --aer-threads 1 "
                    f"--mps-max-bond {bond} --mps-trunc {args.mps_trunc:g} "
                    f"--aer-shot-chunk {args.shot_chunk} --aer-heartbeat-sec 300"
                )
                lines.append(
                    f"REM long-run command: A-only detect-reach, steps={step}, shots={shots}, "
                    f"implementation=compressed, mps_max_bond={bond}, mps_trunc={args.mps_trunc:g}"
                )
                lines.append(
                    _cmd(
                        [
                            args.python,
                            "shard_runner.py",
                            "--phase",
                            "test",
                            "--steps",
                            step,
                            "--num-shards",
                            num_shards,
                            "--max-parallel",
                            max_parallel,
                            "--total-shots",
                            shots,
                            "--shot-chunk",
                            args.shot_chunk,
                            "--seed0",
                            args.seed0,
                            "--outroot",
                            str(outroot),
                            "--extra",
                            extra,
                            "--compile-cache",
                        ]
                    )
                )
                lines.append("")

    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def _write_postprocess(args, steps: List[int], bonds: List[int], shots_values: List[int], outdir: Path) -> Path:
    path = outdir / "rare_response_postprocess.cmd"
    lines: List[str] = [
        "@echo off",
        "REM Rare-response weighted postprocess.",
        "REM Reuses the A-only detect-reach MPS merged result and applies eta for all p_target rows.",
        "",
    ]
    for step in steps:
        for bond in bonds:
            for shots in shots_values:
                outroot = _detect_outroot(args.scan_root, step, shots, bond, args.mps_trunc)
                merged = outroot / "merged" / "results_merged.json"
                outdir_step = Path(args.postprocess_root) / f"s{step}_shots{shots}_bond{bond}_trunc{_trunc_label(args.mps_trunc)}"
                lines.append(
                    f"REM postprocess: steps={step}, shots={shots}, bond={bond}; "
                    "all p_target values come from the target CSV"
                )
                lines.append(
                    _cmd(
                        [
                            args.python,
                            "tools\\postprocess_rare_response_mps.py",
                            "--target-csv",
                            f"outputs\\rare_response\\rare_response_targets_s{step}.csv",
                            "--mps-merged-json",
                            str(merged),
                            "--exact-json",
                            f"outputs\\exact_reference\\exact_s{step}.json",
                            "--outdir",
                            str(outdir_step),
                        ]
                    )
                )
                lines.append("")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def _write_ae_commands(args, steps: List[int], outdir: Path) -> Path:
    path = outdir / "rare_response_ae_commands.cmd"
    lines: List[str] = [
        "@echo off",
        "REM Rare-detect IQAE and fixed-depth AE command templates.",
        "REM Smoke tests are short. High-step commands are long-run templates only.",
        "",
        "REM Smoke: rare-detect IQAE interface check. Step 4 has no reachable detector hit, but tests marker integration.",
        _cmd(
            [
                args.python,
                "main.py",
                "--phase",
                "iqae",
                "--steps",
                4,
                "--shots",
                40,
                "--seed",
                args.seed0,
                "--kernel-profile",
                "compressed",
                "--aer-safe-basis",
                "--aer-threads",
                1,
                "--mps-max-bond",
                0,
                "--mps-trunc",
                0,
                "--iqae-good",
                "rare_detect",
                "--rare-eta",
                "1e-3",
                "--rare-p-target",
                "1e-4",
                "--iqae-eps",
                "0.2",
                "--iqae-alpha",
                "0.1",
                "--iqae-shot-chunk",
                20,
                "--iqae-max-call-sec",
                300,
                "--outdir",
                "outputs\\rare_response_iqae_smoke\\iqae_s4_eta1e-3",
            ]
        ),
        "",
        "REM Smoke: fixed-depth AE powers {0,1}. Step 4 has no reachable detector hit, but tests Q^m A sampling.",
        _cmd(
            [
                args.python,
                "main.py",
                "--phase",
                "mlae",
                "--steps",
                4,
                "--shots",
                40,
                "--seed",
                args.seed0,
                "--kernel-profile",
                "compressed",
                "--aer-safe-basis",
                "--aer-threads",
                1,
                "--mps-max-bond",
                0,
                "--mps-trunc",
                0,
                "--iqae-good",
                "rare_detect",
                "--rare-eta",
                "1e-3",
                "--rare-p-target",
                "1e-4",
                "--mlae-powers",
                "0,1",
                "--iqae-shot-chunk",
                20,
                "--iqae-max-call-sec",
                300,
                "--outdir",
                "outputs\\rare_response_mlae_smoke\\mlae_s4_eta1e-3_powers0_1",
            ]
        ),
        "",
    ]

    for step in steps:
        outdir_long = Path("outputs") / "rare_response_mlae_long" / f"mlae_s{step}_eta1e-6_bond512_shots2000_powers0_1"
        lines.append(
            f"REM long-run command: rare-detect fixed-depth AE, steps={step}, powers=0,1, bond=512, shots=2000"
        )
        lines.append(
            _cmd(
                [
                    args.python,
                    "main.py",
                    "--phase",
                    "mlae",
                    "--steps",
                    step,
                    "--shots",
                    2000,
                    "--seed",
                    args.seed0,
                    "--kernel-profile",
                    "compressed",
                    "--aer-safe-basis",
                    "--aer-threads",
                    1,
                    "--mps-max-bond",
                    512,
                    "--mps-trunc",
                    "1e-12",
                    "--iqae-good",
                    "rare_detect",
                    "--rare-eta",
                    "1e-6",
                    "--mlae-powers",
                    "0,1",
                    "--iqae-shot-chunk",
                    200,
                    "--iqae-heartbeat-sec",
                    300,
                    "--outdir",
                    str(outdir_long),
                ]
            )
        )
        lines.append("")

    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def main() -> int:
    args = build_argparser().parse_args()
    steps = _int_list(args.steps_list)
    bonds = _int_list(args.bonds)
    shots_values = _int_list(args.shots_list)
    targets = _float_list(args.targets)
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    written = [
        _write_detect_scan(args, steps, bonds, shots_values, targets, outdir),
        _write_postprocess(args, steps, bonds, shots_values, outdir),
        _write_ae_commands(args, steps, outdir),
    ]

    legacy = outdir / "rare_response_mps_commands.cmd"
    legacy.write_text(
        "@echo off\n"
        "REM Legacy pointer. Use detect_reach_mps_scan.cmd first, then rare_response_postprocess.cmd.\n"
        "call detect_reach_mps_scan.cmd\n"
        "REM After all detect-reach MPS runs finish, run:\n"
        "REM call rare_response_postprocess.cmd\n",
        encoding="utf-8",
    )
    written.append(legacy)

    for path in written:
        print(f"Wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
