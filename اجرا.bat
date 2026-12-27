@echo off
chcp 65001 >nul
cd /d "%~dp0"
title چت‌بات آفلاین چندزبانه
where python >nul 2>nul
if errorlevel 1 (
  echo Python نصب نیست یا به PATH اضافه نشده است.
  pause
  exit /b 1
)
python -c "import ollama" 2>nul
if errorlevel 1 (
  echo در حال نصب کتابخانه مورد نیاز...
  python -m pip install -r requirements.txt
  if errorlevel 1 goto failed
)
where ollama >nul 2>nul
if errorlevel 1 (
  echo Ollama نصب نیست. ابتدا فایل setup.bat را اجرا کن.
  pause
  exit /b 1
)
start "" /b ollama serve
timeout /t 2 /nobreak >nul
python app.py
if errorlevel 1 goto failed
exit /b 0
:failed
echo اجرای برنامه ناموفق بود. راهنمای README.md را بررسی کن.
pause
exit /b 1
