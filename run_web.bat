@echo off
cd /d "%~dp0"
echo Installing dependencies...
python -m pip install flask
echo.
echo Starting LLM Security Workshop Web App...
echo Open http://localhost:5000 in your browser
echo.
python app.py
