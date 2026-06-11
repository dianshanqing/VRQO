@echo off
if not defined PYTHON set "PYTHON=python"
REM Rebuild the extension outputs from a clean extension-output state.
REM Assumption: original full-3D archived MPS merged outputs still exist under
REM outputs\test_s12_s15_bond_trunc. If that directory is gone, read
REM docs\????????????_?????md before using this file.

call "%~dp0prepare_extended_targets.cmd"
call "%~dp0weighted_rare_mc_1e6_commands.cmd"
call "%~dp0weighted_rare_mc_extra_targets.cmd"
call "%~dp0rrk_ae_all_targets.cmd"
call "%~dp0rebuild_after_cloud_runs_extended.cmd"
