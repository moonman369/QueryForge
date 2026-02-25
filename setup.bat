@echo off
python -m venv .venv
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt

echo Setup complete.
echo Activate with: .venv\Scripts\activate.bat
echo Run app with: streamlit run run.py
