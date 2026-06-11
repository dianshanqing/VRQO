@echo off
if not defined PYTHON set "PYTHON=python"
REM Stage 5 RRK effective fixed-depth AE command template.
REM Edit the parameter block below before launching on the cloud host.
REM The quantum-circuit run is the paper-facing result.
REM The analytic sampler is a cross-check for powers/MLE/CI only.
REM Clean-release default: do not write likelihood_profile.csv files.

set "LAYERS=0.1,0.1,0.1"
set "TARGETS=1e-6,1e-8,1e-10"
set "P_TARGET=1e-6"
set "HISTORIES=100000"
set "SHOTS=2000"
set "POWERS=0,100,250,500,750"
set "SEED=1234"
set "GRID_SIZE=100000"
set "P_FIT_MAX=1e-5"
set "RRK_BACKEND=statevector"
set "RRK_MAX_PARALLEL_THREADS=64"

REM Set RUN_QUANTUM=1 for the main quantum-circuit run.
REM Set RUN_ANALYTIC=1 for the analytic binomial cross-check.
set "RUN_QUANTUM=0"
set "RUN_ANALYTIC=0"
set "RUN_P1E8_OPTIONAL=0"

set "QUANTUM_OUTDIR=outputs\extension\rrk\runs\rrk_layers0p1x3_target1e-6_backend%RRK_BACKEND%_powers0_100_250_500_750_shots%SHOTS%"
set "ANALYTIC_OUTDIR=outputs\extension\rrk\runs\rrk_layers0p1x3_target1e-6_analytic_powers0_100_250_500_750_shots%SHOTS%"
set "P8_TARGET=1e-8"
set "P8_POWERS=0,1000,2500,5000,7500"
set "P8_FIT_MAX=1e-7"
set "P8_QUANTUM_OUTDIR=outputs\extension\rrk\runs\rrk_layers0p1x3_target1e-8_backend%RRK_BACKEND%_powers0_1000_2500_5000_7500_shots%SHOTS%"

if "%RUN_QUANTUM%"=="1" (
  call %PYTHON% tools\rrk_smoke.py --layers %LAYERS% --targets %TARGETS% --p-target %P_TARGET% --histories %HISTORIES% --shots %SHOTS% --powers %POWERS% --seed %SEED% --rrk-backend %RRK_BACKEND% --rrk-max-parallel-threads %RRK_MAX_PARALLEL_THREADS% --outdir %QUANTUM_OUTDIR%
  call %PYTHON% tools\fit_fixed_depth_ae.py --input %QUANTUM_OUTDIR%\rrk_quantum_rows.csv --outdir %QUANTUM_OUTDIR%\fit --grid-size %GRID_SIZE% --exact-p %P_TARGET% --p-min 0 --p-max %P_FIT_MAX% --log-grid --detect-aliases --expected-low-p
)

if "%RUN_ANALYTIC%"=="1" (
  call %PYTHON% tools\rrk_smoke.py --layers %LAYERS% --targets %TARGETS% --p-target %P_TARGET% --histories %HISTORIES% --shots %SHOTS% --powers %POWERS% --seed %SEED% --analytic-sampler --outdir %ANALYTIC_OUTDIR%
  call %PYTHON% tools\fit_fixed_depth_ae.py --input %ANALYTIC_OUTDIR%\rrk_quantum_rows.csv --outdir %ANALYTIC_OUTDIR%\fit --grid-size %GRID_SIZE% --exact-p %P_TARGET% --p-min 0 --p-max %P_FIT_MAX% --log-grid --detect-aliases --expected-low-p
)

REM Optional enhancement: p=1e-8 RRK fixed-depth AE.
REM This is not launched unless RUN_P1E8_OPTIONAL=1.
REM For a complete five-target rebuild, prefer rrk_ae_all_targets.cmd.
if "%RUN_P1E8_OPTIONAL%"=="1" (
  call %PYTHON% tools\rrk_smoke.py --layers %LAYERS% --targets %TARGETS% --p-target %P8_TARGET% --histories %HISTORIES% --shots %SHOTS% --powers %P8_POWERS% --seed %SEED% --rrk-backend %RRK_BACKEND% --rrk-max-parallel-threads %RRK_MAX_PARALLEL_THREADS% --outdir %P8_QUANTUM_OUTDIR%
  call %PYTHON% tools\fit_fixed_depth_ae.py --input %P8_QUANTUM_OUTDIR%\rrk_quantum_rows.csv --outdir %P8_QUANTUM_OUTDIR%\fit --grid-size %GRID_SIZE% --exact-p %P8_TARGET% --p-min 0 --p-max %P8_FIT_MAX% --log-grid --detect-aliases --expected-low-p
)
