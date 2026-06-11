@echo off
if not defined PYTHON set "PYTHON=python"
REM Legacy pointer. Use detect_reach_mps_scan.cmd first, then rare_response_postprocess.cmd.
call detect_reach_mps_scan.cmd
REM After all detect-reach MPS runs finish, run:
REM call rare_response_postprocess.cmd
