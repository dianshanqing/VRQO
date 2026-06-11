@echo off
if not defined PYTHON set "PYTHON=python"
REM Legacy Stage 5 rebuild entry.
REM The clean-release postprocessing path is centralized in rebuild_after_cloud_runs_extended.cmd.

call "%~dp0rebuild_after_cloud_runs_extended.cmd"
