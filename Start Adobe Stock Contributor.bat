@echo off
setlocal
cd /d "%~dp0"

set "PY=%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
if not exist "%PY%" set "PY=python"

"%PY%" app.py
if errorlevel 1 (
  echo.
  echo The app exited with an error. Press any key to close.
  pause >nul
)
endlocal
