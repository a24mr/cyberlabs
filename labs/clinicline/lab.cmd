@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\.ready" (
  if not exist ".venv\Scripts\python.exe" (
    echo Preparing the lab for first use...
    python -m venv .venv || (
      echo Python 3.11 or newer is required. Get it from https://www.python.org/downloads/
      exit /b 1
    )
  )
  ".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -q -r requirements.txt || exit /b 1
  echo ready> ".venv\.ready"
)
if "%~1"=="" (
  ".venv\Scripts\python.exe" manage.py start
) else (
  ".venv\Scripts\python.exe" manage.py %*
)
