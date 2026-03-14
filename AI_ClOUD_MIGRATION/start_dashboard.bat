@echo off
setlocal
cd /d "%~dp0"

if exist ".venv\Scripts\python.exe" (
    set "PYTHON_EXE=.venv\Scripts\python.exe"
) else (
    set "PYTHON_EXE=python"
)

echo Launching AI Cloud Migration Copilot...
echo URL: http://127.0.0.1:8501
"%PYTHON_EXE%" -m streamlit run dashboard\app_v2.py --server.headless true --server.address 127.0.0.1 --server.port 8501 --browser.gatherUsageStats false
