@echo off
if not defined PYTHON set "PYTHON=python"
REM Complete RRK quantum-circuit fixed-depth AE-MLE rebuild for the five paper targets.
REM This is a long-running command set. It does not run the analytic cross-check.
REM Clean-release default: do not write likelihood_profile.csv files.

set "LAYERS=0.1,0.1,0.1"
set "TARGETS=1e-6,1e-7,1e-8,1e-9,1e-10"
set "HISTORIES=100000"
set "SHOTS=2000"
set "SEED=1234"
set "GRID_SIZE=100000"
set "RRK_BACKEND=statevector"
set "RRK_MAX_PARALLEL_THREADS=64"

set "P1E6_OUTDIR=outputs\extension\rrk\runs\rrk_layers0p1x3_target1e-6_backendstatevector_powers0_100_250_500_750_shots2000"
call %PYTHON% tools\rrk_smoke.py --layers %LAYERS% --targets %TARGETS% --p-target 1e-6 --histories %HISTORIES% --shots %SHOTS% --powers 0,100,250,500,750 --seed %SEED% --rrk-backend %RRK_BACKEND% --rrk-max-parallel-threads %RRK_MAX_PARALLEL_THREADS% --outdir %P1E6_OUTDIR%
call %PYTHON% tools\fit_fixed_depth_ae.py --input %P1E6_OUTDIR%\rrk_quantum_rows.csv --outdir %P1E6_OUTDIR%\fit --grid-size %GRID_SIZE% --exact-p 1e-6 --p-min 0 --p-max 1e-5 --log-grid --detect-aliases --expected-low-p

set "P1E7_OUTDIR=outputs\extension\rrk\runs\rrk_layers0p1x3_target1e-7_backendstatevector_powers0_316_790_1581_2372_shots2000"
call %PYTHON% tools\rrk_smoke.py --layers %LAYERS% --targets %TARGETS% --p-target 1e-7 --histories %HISTORIES% --shots %SHOTS% --powers 0,316,790,1581,2372 --seed %SEED% --rrk-backend %RRK_BACKEND% --rrk-max-parallel-threads %RRK_MAX_PARALLEL_THREADS% --outdir %P1E7_OUTDIR%
call %PYTHON% tools\fit_fixed_depth_ae.py --input %P1E7_OUTDIR%\rrk_quantum_rows.csv --outdir %P1E7_OUTDIR%\fit --grid-size %GRID_SIZE% --exact-p 1e-7 --p-min 0 --p-max 1e-6 --log-grid --detect-aliases --expected-low-p

set "P1E8_OUTDIR=outputs\extension\rrk\runs\rrk_layers0p1x3_target1e-8_backendstatevector_powers0_1000_2500_5000_7500_shots2000"
call %PYTHON% tools\rrk_smoke.py --layers %LAYERS% --targets %TARGETS% --p-target 1e-8 --histories %HISTORIES% --shots %SHOTS% --powers 0,1000,2500,5000,7500 --seed %SEED% --rrk-backend %RRK_BACKEND% --rrk-max-parallel-threads %RRK_MAX_PARALLEL_THREADS% --outdir %P1E8_OUTDIR%
call %PYTHON% tools\fit_fixed_depth_ae.py --input %P1E8_OUTDIR%\rrk_quantum_rows.csv --outdir %P1E8_OUTDIR%\fit --grid-size %GRID_SIZE% --exact-p 1e-8 --p-min 0 --p-max 1e-7 --log-grid --detect-aliases --expected-low-p

set "P1E9_OUTDIR=outputs\extension\rrk\runs\rrk_layers0p1x3_target1e-9_backendstatevector_powers0_3162_7906_15811_23717_shots2000"
call %PYTHON% tools\rrk_smoke.py --layers %LAYERS% --targets %TARGETS% --p-target 1e-9 --histories %HISTORIES% --shots %SHOTS% --powers 0,3162,7906,15811,23717 --seed %SEED% --rrk-backend %RRK_BACKEND% --rrk-max-parallel-threads %RRK_MAX_PARALLEL_THREADS% --outdir %P1E9_OUTDIR%
call %PYTHON% tools\fit_fixed_depth_ae.py --input %P1E9_OUTDIR%\rrk_quantum_rows.csv --outdir %P1E9_OUTDIR%\fit --grid-size %GRID_SIZE% --exact-p 1e-9 --p-min 0 --p-max 1e-8 --log-grid --detect-aliases --expected-low-p

set "P1E10_OUTDIR=outputs\extension\rrk\runs\rrk_layers0p1x3_target1e-10_backendstatevector_powers0_10000_25000_50000_75000_shots2000"
call %PYTHON% tools\rrk_smoke.py --layers %LAYERS% --targets %TARGETS% --p-target 1e-10 --histories %HISTORIES% --shots %SHOTS% --powers 0,10000,25000,50000,75000 --seed %SEED% --rrk-backend %RRK_BACKEND% --rrk-max-parallel-threads %RRK_MAX_PARALLEL_THREADS% --outdir %P1E10_OUTDIR%
call %PYTHON% tools\fit_fixed_depth_ae.py --input %P1E10_OUTDIR%\rrk_quantum_rows.csv --outdir %P1E10_OUTDIR%\fit --grid-size %GRID_SIZE% --exact-p 1e-10 --p-min 0 --p-max 1e-9 --log-grid --detect-aliases --expected-low-p
