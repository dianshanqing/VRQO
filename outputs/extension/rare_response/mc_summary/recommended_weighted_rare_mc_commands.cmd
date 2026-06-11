@echo off
if not defined PYTHON set "PYTHON=python"
REM Recommended weighted rare-response MC commands.
REM These are not launched automatically.

%PYTHON% tools\rare_response_mc.py --steps 12 --histories 50000 --seed 1234 --p-target 1e-06 --outdir outputs\extension\rare_response\mc_runs\recommended_s12_h50000_target1em06_seed1234
%PYTHON% tools\rare_response_mc.py --steps 12 --histories 50000 --seed 1234 --p-target 1e-07 --outdir outputs\extension\rare_response\mc_runs\recommended_s12_h50000_target1em07_seed1234
%PYTHON% tools\rare_response_mc.py --steps 12 --histories 50000 --seed 1234 --p-target 1e-08 --outdir outputs\extension\rare_response\mc_runs\recommended_s12_h50000_target1em08_seed1234
%PYTHON% tools\rare_response_mc.py --steps 12 --histories 50000 --seed 1234 --p-target 1e-09 --outdir outputs\extension\rare_response\mc_runs\recommended_s12_h50000_target1em09_seed1234
%PYTHON% tools\rare_response_mc.py --steps 12 --histories 50000 --seed 1234 --p-target 1e-10 --outdir outputs\extension\rare_response\mc_runs\recommended_s12_h50000_target1em10_seed1234
%PYTHON% tools\rare_response_mc.py --steps 15 --histories 50000 --seed 1234 --p-target 1e-06 --outdir outputs\extension\rare_response\mc_runs\recommended_s15_h50000_target1em06_seed1234
%PYTHON% tools\rare_response_mc.py --steps 15 --histories 50000 --seed 1234 --p-target 1e-07 --outdir outputs\extension\rare_response\mc_runs\recommended_s15_h50000_target1em07_seed1234
%PYTHON% tools\rare_response_mc.py --steps 15 --histories 50000 --seed 1234 --p-target 1e-08 --outdir outputs\extension\rare_response\mc_runs\recommended_s15_h50000_target1em08_seed1234
%PYTHON% tools\rare_response_mc.py --steps 15 --histories 50000 --seed 1234 --p-target 1e-09 --outdir outputs\extension\rare_response\mc_runs\recommended_s15_h50000_target1em09_seed1234
%PYTHON% tools\rare_response_mc.py --steps 15 --histories 50000 --seed 1234 --p-target 1e-10 --outdir outputs\extension\rare_response\mc_runs\recommended_s15_h50000_target1em10_seed1234
