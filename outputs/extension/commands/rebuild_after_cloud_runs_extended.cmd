@echo off
if not defined PYTHON set "PYTHON=python"
REM Rebuild summaries, paper tables, and figures after cloud MC/RRK AE results return.
REM This file does not launch new MC, MPS, IQAE, or AE simulations.

set "TARGETS=1e-6,1e-7,1e-8,1e-9,1e-10"
set "RRK_FIT_LIST=@outputs\extension\rrk\runs_summary\rrk_ae_fit_json_paths.txt"

call %PYTHON% tools\collect_weighted_rare_mc.py --root outputs\extension\rare_response\mc_runs --outdir outputs\extension\rare_response\mc_summary
call %PYTHON% tools\collect_rrk_ae_runs.py --root outputs\extension\rrk\runs --outdir outputs\extension\rrk\runs_summary
call %PYTHON% tools\build_advantage_boundary_summary.py --archived-summary outputs\extension\rare_response\archived_validation\archived_highbond_rare_response.csv --weighted-mc-summary outputs\extension\rare_response\mc_summary\weighted_rare_mc_summary.csv --rrk-plan outputs\extension\rrk\plan\rrk_amplification_plan.csv --rrk-fit-json "%RRK_FIT_LIST%" --outdir outputs\extension\rrk\advantage_boundary
call %PYTHON% tools\build_paper_extension_tables.py --archived-summary outputs\extension\rare_response\archived_validation\archived_highbond_rare_response.csv --weighted-mc-summary outputs\extension\rare_response\mc_summary\weighted_rare_mc_summary.csv --advantage-summary outputs\extension\rrk\advantage_boundary\advantage_boundary_summary.csv --rrk-plan outputs\extension\rrk\plan\rrk_amplification_plan.csv --rrk-runs-summary outputs\extension\rrk\runs_summary\rrk_ae_runs_summary.csv --targets %TARGETS% --outdir outputs\extension\final\tables
call %PYTHON% tools\plot_extension_main_figure.py --full3d outputs\extension\final\tables\table_full3d_rare_response_validation.csv --weighted-mc outputs\extension\final\tables\table_weighted_mc_rare_response.csv --rrk-table outputs\extension\final\tables\table_rrk_ae_advantage_boundary.csv --boundary-summary outputs\extension\rrk\advantage_boundary\advantage_boundary_summary.csv --targets %TARGETS% --outdir outputs\extension\final\figures
