@echo off
if not defined PYTHON set "PYTHON=python"
REM Rare-detect IQAE and fixed-depth AE command templates.
REM Smoke tests are short. High-step commands are long-run templates only.

REM Smoke: rare-detect IQAE interface check. Step 4 has no reachable detector hit, but tests marker integration.
%PYTHON% main.py --phase iqae --steps 4 --shots 40 --seed 1234 --kernel-profile compressed --aer-safe-basis --aer-threads 1 --mps-max-bond 0 --mps-trunc 0 --iqae-good rare_detect --rare-eta 1e-3 --rare-p-target 1e-4 --iqae-eps 0.2 --iqae-alpha 0.1 --iqae-shot-chunk 20 --iqae-max-call-sec 300 --outdir outputs\extension\scratch\rare_response_iqae_smoke\iqae_s4_eta1e-3

REM Smoke: fixed-depth AE powers {0,1}. Step 4 has no reachable detector hit, but tests Q^m A sampling.
%PYTHON% main.py --phase mlae --steps 4 --shots 40 --seed 1234 --kernel-profile compressed --aer-safe-basis --aer-threads 1 --mps-max-bond 0 --mps-trunc 0 --iqae-good rare_detect --rare-eta 1e-3 --rare-p-target 1e-4 --mlae-powers 0,1 --iqae-shot-chunk 20 --iqae-max-call-sec 300 --outdir outputs\extension\scratch\rare_response_mlae_smoke\mlae_s4_eta1e-3_powers0_1

REM long-run command: rare-detect fixed-depth AE, steps=12, powers=0,1, bond=512, shots=2000
%PYTHON% main.py --phase mlae --steps 12 --shots 2000 --seed 1234 --kernel-profile compressed --aer-safe-basis --aer-threads 1 --mps-max-bond 512 --mps-trunc 1e-12 --iqae-good rare_detect --rare-eta 1e-6 --mlae-powers 0,1 --iqae-shot-chunk 200 --iqae-heartbeat-sec 300 --outdir outputs\extension\scratch\rare_response_mlae_long\mlae_s12_eta1e-6_bond512_shots2000_powers0_1

REM long-run command: rare-detect fixed-depth AE, steps=15, powers=0,1, bond=512, shots=2000
%PYTHON% main.py --phase mlae --steps 15 --shots 2000 --seed 1234 --kernel-profile compressed --aer-safe-basis --aer-threads 1 --mps-max-bond 512 --mps-trunc 1e-12 --iqae-good rare_detect --rare-eta 1e-6 --mlae-powers 0,1 --iqae-shot-chunk 200 --iqae-heartbeat-sec 300 --outdir outputs\extension\scratch\rare_response_mlae_long\mlae_s15_eta1e-6_bond512_shots2000_powers0_1

