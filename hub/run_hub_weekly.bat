@echo off
REM Total Merchandising Agent - weekly hub run (Mon 07:30, after the 06:50~07:03 agents)
REM status collect -> capture -> portal build -> Snowflake TMD_HUB_SIGNAL -> S3 mlb_ax/total_merchandising_agent/
chcp 65001 > nul
set PYTHONPATH=
set "VENV_PY=C:\Users\AC1122\Desktop\FNF_DATA\venv_py311\Scripts\python.exe"
set "HUB=%~dp0"
if not exist "%HUB%log" mkdir "%HUB%log"
echo ==== %date% %time% ==== >> "%HUB%log\hub_run.log"
"%VENV_PY%" -X utf8 "%HUB%hub_run.py" --capture --snowflake --publish >> "%HUB%log\hub_run.log" 2>&1
set RC=%ERRORLEVEL%
echo [%date% %time%] exit=%RC% >> "%HUB%log\hub_run.log"
if defined SESSIONNAME if "%~1"=="" pause
exit /b %RC%
