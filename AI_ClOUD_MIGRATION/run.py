#!/usr/bin/env python3
"""Launch the dashboard using the local virtual environment when available."""
import os
import subprocess
import sys


def resolve_python(project_root: str) -> str:
    """Prefer the project's venv interpreter so dependencies are consistent."""
    venv_python = os.path.join(project_root, ".venv", "Scripts", "python.exe")
    return venv_python if os.path.exists(venv_python) else sys.executable


def main() -> int:
    project_root = os.path.dirname(os.path.abspath(__file__))
    os.chdir(project_root)

    python_exe = resolve_python(project_root)
    cmd = [
        python_exe,
        "-m",
        "streamlit",
        "run",
        "dashboard/app_v2.py",
        "--server.headless",
        "true",
        "--server.address",
        "127.0.0.1",
        "--server.port",
        "8501",
        "--browser.gatherUsageStats",
        "false",
    ]
    return subprocess.run(cmd, check=False).returncode


if __name__ == "__main__":
    raise SystemExit(main())
