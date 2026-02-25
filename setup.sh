#!/usr/bin/env bash
set -euo pipefail

python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt

echo "Setup complete."
echo "Activate with: source .venv/bin/activate"
echo "Run app with: streamlit run run.py"
