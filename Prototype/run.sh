#!/usr/bin/env bash
set -euo pipefail

# Always run relative to the Prototype folder
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

VENV_DIR="$SCRIPT_DIR/.venv"

# Create .venv if it doesn't exist yet
if [ ! -d "$VENV_DIR" ]; then
    echo "[AutoDevOps] Creating Python virtual environment at .venv ..."
    if command -v python3 >/dev/null 2>&1; then
        python3 -m venv "$VENV_DIR"
    else
        python -m venv "$VENV_DIR"
    fi
fi

# Activate virtual environment (Windows Git Bash vs Linux/macOS/WSL)
if [ -f "$VENV_DIR/Scripts/activate" ]; then
    # shellcheck disable=SC1091
    source "$VENV_DIR/Scripts/activate"
elif [ -f "$VENV_DIR/bin/activate" ]; then
    # shellcheck disable=SC1091
    source "$VENV_DIR/bin/activate"
else
    echo "[Error] Could not find activation script inside $VENV_DIR"
    exit 1
fi

# Ensure dependencies are installed inside .venv
if ! python -c "import streamlit, plotly, pandas" >/dev/null 2>&1; then
    echo "[AutoDevOps] Installing dependencies from requirements.txt ..."
    pip install -r "$SCRIPT_DIR/requirements.txt"
fi

echo "[AutoDevOps] Launching AI-Assisted Autonomous DevOps Platform prototype ..."
exec streamlit run "$SCRIPT_DIR/app.py"
