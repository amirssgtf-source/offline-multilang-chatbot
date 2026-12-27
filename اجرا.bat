@echo off
chcp 65001 >nul
echo ========================================
echo در حال اجرای چت‌بات آفلاین...
echo ========================================
echo.

python -c "import ollama" 2>nul
if errorlevel 1 (
    echo در حال نصب کتابخانه مورد نیاز...
    pip install ollama
)

python chat.py
pause
