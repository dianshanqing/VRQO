@echo off
if not defined PYTHON set "PYTHON=python"
REM Light preparation and archived-MPS postprocessing for the extended target set.
REM This file does not launch MC, MPS, IQAE, or AE simulations.

set "TARGETS=1e-6,1e-7,1e-8,1e-9,1e-10"
set "EXACT_OUT=outputs\extension\rare_response\exact_reference"
set "TARGET_OUT=outputs\extension\rare_response\targets"
set "ARCHIVED_ROOT=outputs\test_s12_s15_bond_trunc"
set "ARCHIVED_OUT=outputs\extension\rare_response\archived_validation"
set "RRK_PLAN_OUT=outputs\extension\rrk\plan"

call %PYTHON% tools\exact_reference_solver.py --steps-list 12,15 --targets %TARGETS% --outdir %EXACT_OUT% --rare-outdir %TARGET_OUT%
call %PYTHON% tools\postprocess_archived_highbond_rare_response.py --root %ARCHIVED_ROOT% --steps 12,15 --exact-root %EXACT_OUT% --rare-root %TARGET_OUT% --outdir %ARCHIVED_OUT%
call %PYTHON% tools\rrk_amplification_planner.py --targets %TARGETS% --outdir %RRK_PLAN_OUT%
