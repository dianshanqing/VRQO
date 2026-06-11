@echo off
if not defined PYTHON set "PYTHON=python"
REM RRK reduced-response-kernel quantum-circuit fixed-depth AE-MLE templates.
REM This file intentionally does not run the analytic sampler.

set "LAYERS=0.1,0.1,0.1"
set "TARGETS=1e-6,1e-7,1e-8,1e-9,1e-10"
set "HISTORIES=100000"
set "SHOTS=2000"
set "SEED=1234"
set "GRID_SIZE=100000"
set "RRK_BACKEND=statevector"
set "RRK_MAX_PARALLEL_THREADS=64"

set "P1E7_TARGET=1e-7"
set "P1E7_POWERS=0,316,790,1581,2372"
set "P1E7_OUTDIR=outputs\extension\rrk\runs\rrk_layers0p1x3_target1e-7_backendstatevector_powers0_316_790_1581_2372_shots2000"

call %PYTHON% tools\rrk_smoke.py --layers %LAYERS% --targets %TARGETS% --p-target %P1E7_TARGET% --histories %HISTORIES% --shots %SHOTS% --powers %P1E7_POWERS% --seed %SEED% --rrk-backend %RRK_BACKEND% --rrk-max-parallel-threads %RRK_MAX_PARALLEL_THREADS% --outdir %P1E7_OUTDIR%
call %PYTHON% tools\fit_fixed_depth_ae.py --input %P1E7_OUTDIR%\rrk_quantum_rows.csv --outdir %P1E7_OUTDIR%\fit --grid-size %GRID_SIZE% --exact-p 1e-7 --p-min 0 --p-max 1e-6 --log-grid --detect-aliases --expected-low-p

set "P1E9_TARGET=1e-9"
set "P1E9_POWERS=0,3162,7906,15811,23717"
set "P1E9_OUTDIR=outputs\extension\rrk\runs\rrk_layers0p1x3_target1e-9_backendstatevector_powers0_3162_7906_15811_23717_shots2000"

call %PYTHON% tools\rrk_smoke.py --layers %LAYERS% --targets %TARGETS% --p-target %P1E9_TARGET% --histories %HISTORIES% --shots %SHOTS% --powers %P1E9_POWERS% --seed %SEED% --rrk-backend %RRK_BACKEND% --rrk-max-parallel-threads %RRK_MAX_PARALLEL_THREADS% --outdir %P1E9_OUTDIR%
call %PYTHON% tools\fit_fixed_depth_ae.py --input %P1E9_OUTDIR%\rrk_quantum_rows.csv --outdir %P1E9_OUTDIR%\fit --grid-size %GRID_SIZE% --exact-p 1e-9 --p-min 0 --p-max 1e-8 --log-grid --detect-aliases --expected-low-p
