@echo off
echo ========================================================
echo   Launching Library Management Analytics System
echo ========================================================
echo Checking Python dependencies...
python -m pip install -r requirements.txt
echo.
echo Launching Streamlit web application at http://localhost:8501 ...
streamlit run app.py
pause
