# Launch BRAND WARS: INDIA EDITION (Streamlit App)
Set-Location -Path $PSScriptRoot

$pythonExe = "C:\Users\bhaga\AppData\Local\Python\pythoncore-3.15-64\python.exe"
if (-not (Test-Path $pythonExe)) {
    $pythonExe = "python"
}

Write-Host "Starting BRAND WARS: INDIA EDITION..." -ForegroundColor Yellow
& $pythonExe -m streamlit run app.py
