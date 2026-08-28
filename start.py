from pathlib import Path
import os
import subprocess
import sys
import venv

PROJECT_ROOT = Path(__file__).resolve().parent
REQUIREMENTS = PROJECT_ROOT / "requirements.txt"
RUN_FILE = PROJECT_ROOT / "run.py"
VENV_DIR = PROJECT_ROOT / ".venv"

if os.name == "nt":
    VENV_PYTHON = VENV_DIR / "Scripts" / "python.exe"
else:
    VENV_PYTHON = VENV_DIR / "bin" / "python"

if not VENV_PYTHON.exists():
    print("Creating virtual environment...")
    venv.EnvBuilder(with_pip=True).create(VENV_DIR)

print("Installing project dependencies...")
subprocess.check_call([str(VENV_PYTHON), "-m", "pip", "install", "-r", str(REQUIREMENTS)])

print("Starting CareCompanion Pro at http://localhost:5000")
subprocess.call([str(VENV_PYTHON), str(RUN_FILE)], cwd=PROJECT_ROOT)
