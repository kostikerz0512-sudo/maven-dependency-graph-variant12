@echo off
setlocal
set "config=%~1"
if not defined config set "config=%~dp0examples\diamond.toml"
where py.exe >nul 2>&1
if errorlevel 1 (
    python "%~dp0main.py" "%config%"
) else (
    py -3 "%~dp0main.py" "%config%"
)
exit /b %errorlevel%
