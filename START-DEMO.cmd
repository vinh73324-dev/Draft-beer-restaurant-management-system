@echo off
where py >nul 2>nul
if %errorlevel%==0 (
  py -3 "%~dp0run_demo.py"
) else (
  python "%~dp0run_demo.py"
)
pause
