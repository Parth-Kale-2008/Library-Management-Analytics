Write-Host "========================================================" -ForegroundColor Cyan
Write-Host "  Launching Library Management Analytics System" -ForegroundColor Cyan
Write-Host "========================================================" -ForegroundColor Cyan
Write-Host "Checking Python dependencies..." -ForegroundColor Yellow
python -m pip install -r requirements.txt
Write-Host "`nLaunching Streamlit web application at http://localhost:8501 ..." -ForegroundColor Green
streamlit run app.py
