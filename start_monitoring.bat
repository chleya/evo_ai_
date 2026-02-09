@echo off
REM Start 24-Hour Monitoring System
REM Run this batch file to begin the monitoring session

cd /d %~dp0
python monitoring.py
pause
