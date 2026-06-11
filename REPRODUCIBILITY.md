# Reproducibility Manifest

This manifest maps the retained VRQO files to the main reproduction tasks for the associated manuscript. Paths are relative to the repository root.

## Core Workflows

| Workflow | Main files | Retained outputs |
|---|---|---|
| Full-3D reversible transport oracle | `unitary_circuit.py`, `main.py`, `config.py`, `geometry.py` | generated circuits and TEST outputs under `outputs/` |
| Monte Carlo reference | `mc.py`, `main.py --phase mc`, `shard_runner.py` | `outputs/MC/*/results.json`, `results.txt` |
| Aer-MPS sampling / verification | `main.py --phase test`, `shard_runner.py`, `merge_shards.py` | `outputs/test_s1-15_total18000_256_1e-12/`, `outputs/compressed/`, `outputs/test_s12_s15_bond_trunc/` |
| MPS-MC alignment | `postprocess_alignment.py`, `compare_mc_test.py` | merged MPS JSON summaries and MC references |
| IQAE interface tests | `iqae.py`, `main.py --phase iqae`, `run_iqae.cmd` | `outputs/iqae/iqae_interface_*` |
| Detector-conditioned rare-response tally | `tools/rare_response_mc.py`, `tools/collect_weighted_rare_mc.py`, `tools/postprocess_rare_response_mps.py` | `outputs/extension/rare_response/` |
| Reduced response kernel | `rrk/model.py`, `tools/rrk_smoke.py`, `tools/rrk_amplification_planner.py` | `outputs/extension/rrk/plan/`, `outputs/extension/rrk/runs/` |
| Fixed-depth AE-MLE | `tools/fit_fixed_depth_ae.py`, `tools/collect_rrk_ae_runs.py` | `outputs/extension/rrk/runs_summary/` |
| Extension figure and tables | `tools/plot_extension_main_figure.py`, `tools/build_paper_extension_tables.py` | `outputs/extension/final/figures/`, `outputs/extension/final/tables/` |

## Figure And Table Map

| Item | Reproduction path |
|---|---|
| Fig. 1 | `python tools/plot_fig1_geometry.py` -> `figures/fig1_geometry.png` and `.pdf` |
| Fig. 3 | MC references in `outputs/MC/` plus MPS summaries in `outputs/test_s1-15_total18000_256_1e-12/` and `outputs/compressed/` |
| Fig. 4 | MPS bond/truncation scans in `outputs/test_s12_s15_bond_trunc/` and `outputs/test6testbond_trunc/` |
| Fig. 5 | `python tools/plot_extension_main_figure.py` -> `outputs/extension/final/figures/extension_main_figure.png` and `.pdf` |
| Table 1 | Step-6 diagnostic scan outputs under `outputs/test6testbond_trunc/` |
| Table 2 | IQAE summaries under `outputs/iqae/iqae_interface_*` |
| RRK / rare-response tables | `outputs/extension/final/tables/*.csv` |

## Numerical Logic Guardrails

The public cleanup did not intentionally change scientific semantics. In particular, the following meanings should remain stable:

```text
|00> = alive / survive at final readout
|01> = detect
|10> = absorb
|11> = boundary
```

and

```text
N_MC(p,R) = (1-p)/(p R^2)
Q_FD(p) = sum_j n_j (2k_j + 1)
G_FD = N_MC / Q_FD
```

The extension reports oracle-query-level resource accounting only.
