@echo off
if not defined PYTHON set "PYTHON=python"
REM Rare-response weighted postprocess.
REM Reuses the A-only detect-reach MPS merged result and applies eta for all p_target rows.

REM postprocess: steps=12, shots=2000, bond=512; all p_target values come from the target CSV
%PYTHON% tools\postprocess_rare_response_mps.py --target-csv outputs\extension\rare_response\targets\rare_response_targets_s12.csv --mps-merged-json outputs\extension\rare_response\mps_runs\detect_reach_s12_shots2000_bond512_trunc1em12\merged\results_merged.json --exact-json outputs\extension\rare_response\exact_reference\exact_s12.json --outdir outputs\extension\rare_response\mps_postprocess\s12_shots2000_bond512_trunc1em12

REM postprocess: steps=12, shots=5000, bond=512; all p_target values come from the target CSV
%PYTHON% tools\postprocess_rare_response_mps.py --target-csv outputs\extension\rare_response\targets\rare_response_targets_s12.csv --mps-merged-json outputs\extension\rare_response\mps_runs\detect_reach_s12_shots5000_bond512_trunc1em12\merged\results_merged.json --exact-json outputs\extension\rare_response\exact_reference\exact_s12.json --outdir outputs\extension\rare_response\mps_postprocess\s12_shots5000_bond512_trunc1em12

REM postprocess: steps=12, shots=15000, bond=512; all p_target values come from the target CSV
%PYTHON% tools\postprocess_rare_response_mps.py --target-csv outputs\extension\rare_response\targets\rare_response_targets_s12.csv --mps-merged-json outputs\extension\rare_response\mps_runs\detect_reach_s12_shots15000_bond512_trunc1em12\merged\results_merged.json --exact-json outputs\extension\rare_response\exact_reference\exact_s12.json --outdir outputs\extension\rare_response\mps_postprocess\s12_shots15000_bond512_trunc1em12

REM postprocess: steps=12, shots=2000, bond=640; all p_target values come from the target CSV
%PYTHON% tools\postprocess_rare_response_mps.py --target-csv outputs\extension\rare_response\targets\rare_response_targets_s12.csv --mps-merged-json outputs\extension\rare_response\mps_runs\detect_reach_s12_shots2000_bond640_trunc1em12\merged\results_merged.json --exact-json outputs\extension\rare_response\exact_reference\exact_s12.json --outdir outputs\extension\rare_response\mps_postprocess\s12_shots2000_bond640_trunc1em12

REM postprocess: steps=12, shots=5000, bond=640; all p_target values come from the target CSV
%PYTHON% tools\postprocess_rare_response_mps.py --target-csv outputs\extension\rare_response\targets\rare_response_targets_s12.csv --mps-merged-json outputs\extension\rare_response\mps_runs\detect_reach_s12_shots5000_bond640_trunc1em12\merged\results_merged.json --exact-json outputs\extension\rare_response\exact_reference\exact_s12.json --outdir outputs\extension\rare_response\mps_postprocess\s12_shots5000_bond640_trunc1em12

REM postprocess: steps=12, shots=15000, bond=640; all p_target values come from the target CSV
%PYTHON% tools\postprocess_rare_response_mps.py --target-csv outputs\extension\rare_response\targets\rare_response_targets_s12.csv --mps-merged-json outputs\extension\rare_response\mps_runs\detect_reach_s12_shots15000_bond640_trunc1em12\merged\results_merged.json --exact-json outputs\extension\rare_response\exact_reference\exact_s12.json --outdir outputs\extension\rare_response\mps_postprocess\s12_shots15000_bond640_trunc1em12

REM postprocess: steps=12, shots=2000, bond=768; all p_target values come from the target CSV
%PYTHON% tools\postprocess_rare_response_mps.py --target-csv outputs\extension\rare_response\targets\rare_response_targets_s12.csv --mps-merged-json outputs\extension\rare_response\mps_runs\detect_reach_s12_shots2000_bond768_trunc1em12\merged\results_merged.json --exact-json outputs\extension\rare_response\exact_reference\exact_s12.json --outdir outputs\extension\rare_response\mps_postprocess\s12_shots2000_bond768_trunc1em12

REM postprocess: steps=12, shots=5000, bond=768; all p_target values come from the target CSV
%PYTHON% tools\postprocess_rare_response_mps.py --target-csv outputs\extension\rare_response\targets\rare_response_targets_s12.csv --mps-merged-json outputs\extension\rare_response\mps_runs\detect_reach_s12_shots5000_bond768_trunc1em12\merged\results_merged.json --exact-json outputs\extension\rare_response\exact_reference\exact_s12.json --outdir outputs\extension\rare_response\mps_postprocess\s12_shots5000_bond768_trunc1em12

REM postprocess: steps=12, shots=15000, bond=768; all p_target values come from the target CSV
%PYTHON% tools\postprocess_rare_response_mps.py --target-csv outputs\extension\rare_response\targets\rare_response_targets_s12.csv --mps-merged-json outputs\extension\rare_response\mps_runs\detect_reach_s12_shots15000_bond768_trunc1em12\merged\results_merged.json --exact-json outputs\extension\rare_response\exact_reference\exact_s12.json --outdir outputs\extension\rare_response\mps_postprocess\s12_shots15000_bond768_trunc1em12

REM postprocess: steps=15, shots=2000, bond=512; all p_target values come from the target CSV
%PYTHON% tools\postprocess_rare_response_mps.py --target-csv outputs\extension\rare_response\targets\rare_response_targets_s15.csv --mps-merged-json outputs\extension\rare_response\mps_runs\detect_reach_s15_shots2000_bond512_trunc1em12\merged\results_merged.json --exact-json outputs\extension\rare_response\exact_reference\exact_s15.json --outdir outputs\extension\rare_response\mps_postprocess\s15_shots2000_bond512_trunc1em12

REM postprocess: steps=15, shots=5000, bond=512; all p_target values come from the target CSV
%PYTHON% tools\postprocess_rare_response_mps.py --target-csv outputs\extension\rare_response\targets\rare_response_targets_s15.csv --mps-merged-json outputs\extension\rare_response\mps_runs\detect_reach_s15_shots5000_bond512_trunc1em12\merged\results_merged.json --exact-json outputs\extension\rare_response\exact_reference\exact_s15.json --outdir outputs\extension\rare_response\mps_postprocess\s15_shots5000_bond512_trunc1em12

REM postprocess: steps=15, shots=15000, bond=512; all p_target values come from the target CSV
%PYTHON% tools\postprocess_rare_response_mps.py --target-csv outputs\extension\rare_response\targets\rare_response_targets_s15.csv --mps-merged-json outputs\extension\rare_response\mps_runs\detect_reach_s15_shots15000_bond512_trunc1em12\merged\results_merged.json --exact-json outputs\extension\rare_response\exact_reference\exact_s15.json --outdir outputs\extension\rare_response\mps_postprocess\s15_shots15000_bond512_trunc1em12

REM postprocess: steps=15, shots=2000, bond=640; all p_target values come from the target CSV
%PYTHON% tools\postprocess_rare_response_mps.py --target-csv outputs\extension\rare_response\targets\rare_response_targets_s15.csv --mps-merged-json outputs\extension\rare_response\mps_runs\detect_reach_s15_shots2000_bond640_trunc1em12\merged\results_merged.json --exact-json outputs\extension\rare_response\exact_reference\exact_s15.json --outdir outputs\extension\rare_response\mps_postprocess\s15_shots2000_bond640_trunc1em12

REM postprocess: steps=15, shots=5000, bond=640; all p_target values come from the target CSV
%PYTHON% tools\postprocess_rare_response_mps.py --target-csv outputs\extension\rare_response\targets\rare_response_targets_s15.csv --mps-merged-json outputs\extension\rare_response\mps_runs\detect_reach_s15_shots5000_bond640_trunc1em12\merged\results_merged.json --exact-json outputs\extension\rare_response\exact_reference\exact_s15.json --outdir outputs\extension\rare_response\mps_postprocess\s15_shots5000_bond640_trunc1em12

REM postprocess: steps=15, shots=15000, bond=640; all p_target values come from the target CSV
%PYTHON% tools\postprocess_rare_response_mps.py --target-csv outputs\extension\rare_response\targets\rare_response_targets_s15.csv --mps-merged-json outputs\extension\rare_response\mps_runs\detect_reach_s15_shots15000_bond640_trunc1em12\merged\results_merged.json --exact-json outputs\extension\rare_response\exact_reference\exact_s15.json --outdir outputs\extension\rare_response\mps_postprocess\s15_shots15000_bond640_trunc1em12

REM postprocess: steps=15, shots=2000, bond=768; all p_target values come from the target CSV
%PYTHON% tools\postprocess_rare_response_mps.py --target-csv outputs\extension\rare_response\targets\rare_response_targets_s15.csv --mps-merged-json outputs\extension\rare_response\mps_runs\detect_reach_s15_shots2000_bond768_trunc1em12\merged\results_merged.json --exact-json outputs\extension\rare_response\exact_reference\exact_s15.json --outdir outputs\extension\rare_response\mps_postprocess\s15_shots2000_bond768_trunc1em12

REM postprocess: steps=15, shots=5000, bond=768; all p_target values come from the target CSV
%PYTHON% tools\postprocess_rare_response_mps.py --target-csv outputs\extension\rare_response\targets\rare_response_targets_s15.csv --mps-merged-json outputs\extension\rare_response\mps_runs\detect_reach_s15_shots5000_bond768_trunc1em12\merged\results_merged.json --exact-json outputs\extension\rare_response\exact_reference\exact_s15.json --outdir outputs\extension\rare_response\mps_postprocess\s15_shots5000_bond768_trunc1em12

REM postprocess: steps=15, shots=15000, bond=768; all p_target values come from the target CSV
%PYTHON% tools\postprocess_rare_response_mps.py --target-csv outputs\extension\rare_response\targets\rare_response_targets_s15.csv --mps-merged-json outputs\extension\rare_response\mps_runs\detect_reach_s15_shots15000_bond768_trunc1em12\merged\results_merged.json --exact-json outputs\extension\rare_response\exact_reference\exact_s15.json --outdir outputs\extension\rare_response\mps_postprocess\s15_shots15000_bond768_trunc1em12

