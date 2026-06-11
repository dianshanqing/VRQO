@echo off
if not defined PYTHON set "PYTHON=python"
REM A-only detect-reach MPS scan.
REM Run each steps/bond/shots setting once. Do not repeat by p_target.
REM Rare-response probabilities are computed later by weighted postprocess.

REM Exact target table for step 12.
%PYTHON% tools\exact_reference_solver.py --steps 12 --targets 1e-06,1e-08,1e-10 --outdir outputs\extension\rare_response\exact_reference --rare-outdir outputs\extension\rare_response\targets

REM Exact target table for step 15.
%PYTHON% tools\exact_reference_solver.py --steps 15 --targets 1e-06,1e-08,1e-10 --outdir outputs\extension\rare_response\exact_reference --rare-outdir outputs\extension\rare_response\targets

REM long-run command: A-only detect-reach, steps=12, shots=2000, implementation=compressed, mps_max_bond=512, mps_trunc=1e-12
%PYTHON% shard_runner.py --phase test --steps 12 --num-shards 7 --max-parallel 7 --total-shots 2000 --shot-chunk 300 --seed0 1234 --outroot outputs\extension\rare_response\mps_runs\detect_reach_s12_shots2000_bond512_trunc1em12 --extra "--kernel-profile compressed --test-measure-x --test-measure-coins --test-measure-dir --aer-safe-basis --aer-threads 1 --mps-max-bond 512 --mps-trunc 1e-12 --aer-shot-chunk 300 --aer-heartbeat-sec 300" --compile-cache

REM long-run command: A-only detect-reach, steps=12, shots=5000, implementation=compressed, mps_max_bond=512, mps_trunc=1e-12
%PYTHON% shard_runner.py --phase test --steps 12 --num-shards 17 --max-parallel 17 --total-shots 5000 --shot-chunk 300 --seed0 1234 --outroot outputs\extension\rare_response\mps_runs\detect_reach_s12_shots5000_bond512_trunc1em12 --extra "--kernel-profile compressed --test-measure-x --test-measure-coins --test-measure-dir --aer-safe-basis --aer-threads 1 --mps-max-bond 512 --mps-trunc 1e-12 --aer-shot-chunk 300 --aer-heartbeat-sec 300" --compile-cache

REM long-run command: A-only detect-reach, steps=12, shots=15000, implementation=compressed, mps_max_bond=512, mps_trunc=1e-12
%PYTHON% shard_runner.py --phase test --steps 12 --num-shards 50 --max-parallel 50 --total-shots 15000 --shot-chunk 300 --seed0 1234 --outroot outputs\extension\rare_response\mps_runs\detect_reach_s12_shots15000_bond512_trunc1em12 --extra "--kernel-profile compressed --test-measure-x --test-measure-coins --test-measure-dir --aer-safe-basis --aer-threads 1 --mps-max-bond 512 --mps-trunc 1e-12 --aer-shot-chunk 300 --aer-heartbeat-sec 300" --compile-cache

REM long-run command: A-only detect-reach, steps=12, shots=2000, implementation=compressed, mps_max_bond=640, mps_trunc=1e-12
%PYTHON% shard_runner.py --phase test --steps 12 --num-shards 7 --max-parallel 7 --total-shots 2000 --shot-chunk 300 --seed0 1234 --outroot outputs\extension\rare_response\mps_runs\detect_reach_s12_shots2000_bond640_trunc1em12 --extra "--kernel-profile compressed --test-measure-x --test-measure-coins --test-measure-dir --aer-safe-basis --aer-threads 1 --mps-max-bond 640 --mps-trunc 1e-12 --aer-shot-chunk 300 --aer-heartbeat-sec 300" --compile-cache

REM long-run command: A-only detect-reach, steps=12, shots=5000, implementation=compressed, mps_max_bond=640, mps_trunc=1e-12
%PYTHON% shard_runner.py --phase test --steps 12 --num-shards 17 --max-parallel 17 --total-shots 5000 --shot-chunk 300 --seed0 1234 --outroot outputs\extension\rare_response\mps_runs\detect_reach_s12_shots5000_bond640_trunc1em12 --extra "--kernel-profile compressed --test-measure-x --test-measure-coins --test-measure-dir --aer-safe-basis --aer-threads 1 --mps-max-bond 640 --mps-trunc 1e-12 --aer-shot-chunk 300 --aer-heartbeat-sec 300" --compile-cache

REM long-run command: A-only detect-reach, steps=12, shots=15000, implementation=compressed, mps_max_bond=640, mps_trunc=1e-12
%PYTHON% shard_runner.py --phase test --steps 12 --num-shards 50 --max-parallel 50 --total-shots 15000 --shot-chunk 300 --seed0 1234 --outroot outputs\extension\rare_response\mps_runs\detect_reach_s12_shots15000_bond640_trunc1em12 --extra "--kernel-profile compressed --test-measure-x --test-measure-coins --test-measure-dir --aer-safe-basis --aer-threads 1 --mps-max-bond 640 --mps-trunc 1e-12 --aer-shot-chunk 300 --aer-heartbeat-sec 300" --compile-cache

REM long-run command: A-only detect-reach, steps=12, shots=2000, implementation=compressed, mps_max_bond=768, mps_trunc=1e-12
%PYTHON% shard_runner.py --phase test --steps 12 --num-shards 7 --max-parallel 7 --total-shots 2000 --shot-chunk 300 --seed0 1234 --outroot outputs\extension\rare_response\mps_runs\detect_reach_s12_shots2000_bond768_trunc1em12 --extra "--kernel-profile compressed --test-measure-x --test-measure-coins --test-measure-dir --aer-safe-basis --aer-threads 1 --mps-max-bond 768 --mps-trunc 1e-12 --aer-shot-chunk 300 --aer-heartbeat-sec 300" --compile-cache

REM long-run command: A-only detect-reach, steps=12, shots=5000, implementation=compressed, mps_max_bond=768, mps_trunc=1e-12
%PYTHON% shard_runner.py --phase test --steps 12 --num-shards 17 --max-parallel 17 --total-shots 5000 --shot-chunk 300 --seed0 1234 --outroot outputs\extension\rare_response\mps_runs\detect_reach_s12_shots5000_bond768_trunc1em12 --extra "--kernel-profile compressed --test-measure-x --test-measure-coins --test-measure-dir --aer-safe-basis --aer-threads 1 --mps-max-bond 768 --mps-trunc 1e-12 --aer-shot-chunk 300 --aer-heartbeat-sec 300" --compile-cache

REM long-run command: A-only detect-reach, steps=12, shots=15000, implementation=compressed, mps_max_bond=768, mps_trunc=1e-12
%PYTHON% shard_runner.py --phase test --steps 12 --num-shards 50 --max-parallel 50 --total-shots 15000 --shot-chunk 300 --seed0 1234 --outroot outputs\extension\rare_response\mps_runs\detect_reach_s12_shots15000_bond768_trunc1em12 --extra "--kernel-profile compressed --test-measure-x --test-measure-coins --test-measure-dir --aer-safe-basis --aer-threads 1 --mps-max-bond 768 --mps-trunc 1e-12 --aer-shot-chunk 300 --aer-heartbeat-sec 300" --compile-cache

REM long-run command: A-only detect-reach, steps=15, shots=2000, implementation=compressed, mps_max_bond=512, mps_trunc=1e-12
%PYTHON% shard_runner.py --phase test --steps 15 --num-shards 7 --max-parallel 7 --total-shots 2000 --shot-chunk 300 --seed0 1234 --outroot outputs\extension\rare_response\mps_runs\detect_reach_s15_shots2000_bond512_trunc1em12 --extra "--kernel-profile compressed --test-measure-x --test-measure-coins --test-measure-dir --aer-safe-basis --aer-threads 1 --mps-max-bond 512 --mps-trunc 1e-12 --aer-shot-chunk 300 --aer-heartbeat-sec 300" --compile-cache

REM long-run command: A-only detect-reach, steps=15, shots=5000, implementation=compressed, mps_max_bond=512, mps_trunc=1e-12
%PYTHON% shard_runner.py --phase test --steps 15 --num-shards 17 --max-parallel 17 --total-shots 5000 --shot-chunk 300 --seed0 1234 --outroot outputs\extension\rare_response\mps_runs\detect_reach_s15_shots5000_bond512_trunc1em12 --extra "--kernel-profile compressed --test-measure-x --test-measure-coins --test-measure-dir --aer-safe-basis --aer-threads 1 --mps-max-bond 512 --mps-trunc 1e-12 --aer-shot-chunk 300 --aer-heartbeat-sec 300" --compile-cache

REM long-run command: A-only detect-reach, steps=15, shots=15000, implementation=compressed, mps_max_bond=512, mps_trunc=1e-12
%PYTHON% shard_runner.py --phase test --steps 15 --num-shards 50 --max-parallel 50 --total-shots 15000 --shot-chunk 300 --seed0 1234 --outroot outputs\extension\rare_response\mps_runs\detect_reach_s15_shots15000_bond512_trunc1em12 --extra "--kernel-profile compressed --test-measure-x --test-measure-coins --test-measure-dir --aer-safe-basis --aer-threads 1 --mps-max-bond 512 --mps-trunc 1e-12 --aer-shot-chunk 300 --aer-heartbeat-sec 300" --compile-cache

REM long-run command: A-only detect-reach, steps=15, shots=2000, implementation=compressed, mps_max_bond=640, mps_trunc=1e-12
%PYTHON% shard_runner.py --phase test --steps 15 --num-shards 7 --max-parallel 7 --total-shots 2000 --shot-chunk 300 --seed0 1234 --outroot outputs\extension\rare_response\mps_runs\detect_reach_s15_shots2000_bond640_trunc1em12 --extra "--kernel-profile compressed --test-measure-x --test-measure-coins --test-measure-dir --aer-safe-basis --aer-threads 1 --mps-max-bond 640 --mps-trunc 1e-12 --aer-shot-chunk 300 --aer-heartbeat-sec 300" --compile-cache

REM long-run command: A-only detect-reach, steps=15, shots=5000, implementation=compressed, mps_max_bond=640, mps_trunc=1e-12
%PYTHON% shard_runner.py --phase test --steps 15 --num-shards 17 --max-parallel 17 --total-shots 5000 --shot-chunk 300 --seed0 1234 --outroot outputs\extension\rare_response\mps_runs\detect_reach_s15_shots5000_bond640_trunc1em12 --extra "--kernel-profile compressed --test-measure-x --test-measure-coins --test-measure-dir --aer-safe-basis --aer-threads 1 --mps-max-bond 640 --mps-trunc 1e-12 --aer-shot-chunk 300 --aer-heartbeat-sec 300" --compile-cache

REM long-run command: A-only detect-reach, steps=15, shots=15000, implementation=compressed, mps_max_bond=640, mps_trunc=1e-12
%PYTHON% shard_runner.py --phase test --steps 15 --num-shards 50 --max-parallel 50 --total-shots 15000 --shot-chunk 300 --seed0 1234 --outroot outputs\extension\rare_response\mps_runs\detect_reach_s15_shots15000_bond640_trunc1em12 --extra "--kernel-profile compressed --test-measure-x --test-measure-coins --test-measure-dir --aer-safe-basis --aer-threads 1 --mps-max-bond 640 --mps-trunc 1e-12 --aer-shot-chunk 300 --aer-heartbeat-sec 300" --compile-cache

REM long-run command: A-only detect-reach, steps=15, shots=2000, implementation=compressed, mps_max_bond=768, mps_trunc=1e-12
%PYTHON% shard_runner.py --phase test --steps 15 --num-shards 7 --max-parallel 7 --total-shots 2000 --shot-chunk 300 --seed0 1234 --outroot outputs\extension\rare_response\mps_runs\detect_reach_s15_shots2000_bond768_trunc1em12 --extra "--kernel-profile compressed --test-measure-x --test-measure-coins --test-measure-dir --aer-safe-basis --aer-threads 1 --mps-max-bond 768 --mps-trunc 1e-12 --aer-shot-chunk 300 --aer-heartbeat-sec 300" --compile-cache

REM long-run command: A-only detect-reach, steps=15, shots=5000, implementation=compressed, mps_max_bond=768, mps_trunc=1e-12
%PYTHON% shard_runner.py --phase test --steps 15 --num-shards 17 --max-parallel 17 --total-shots 5000 --shot-chunk 300 --seed0 1234 --outroot outputs\extension\rare_response\mps_runs\detect_reach_s15_shots5000_bond768_trunc1em12 --extra "--kernel-profile compressed --test-measure-x --test-measure-coins --test-measure-dir --aer-safe-basis --aer-threads 1 --mps-max-bond 768 --mps-trunc 1e-12 --aer-shot-chunk 300 --aer-heartbeat-sec 300" --compile-cache

REM long-run command: A-only detect-reach, steps=15, shots=15000, implementation=compressed, mps_max_bond=768, mps_trunc=1e-12
%PYTHON% shard_runner.py --phase test --steps 15 --num-shards 50 --max-parallel 50 --total-shots 15000 --shot-chunk 300 --seed0 1234 --outroot outputs\extension\rare_response\mps_runs\detect_reach_s15_shots15000_bond768_trunc1em12 --extra "--kernel-profile compressed --test-measure-x --test-measure-coins --test-measure-dir --aer-safe-basis --aer-threads 1 --mps-max-bond 768 --mps-trunc 1e-12 --aer-shot-chunk 300 --aer-heartbeat-sec 300" --compile-cache

