@echo off
chcp 65001 >nul
cd /d "%~dp0"
title نصب چت‌بات آفلاین چندزبانه
echo ==========================================
echo نصب پیش‌نیازهای چت‌بات
echo ==========================================
where python >nul 2>nul
if errorlevel 1 (
  echo Python پیدا نشد. Python 3.10 یا جدیدتر را نصب کن و گزینه Add Python to PATH را فعال کن.
  pause
  exit /b 1
)
python -m pip install --upgrade pip
if errorlevel 1 goto failed
python -m pip install -r requirements.txt
if errorlevel 1 goto failed
where ollama >nul 2>nul
if errorlevel 1 (
  echo.
  echo Ollama نصب نیست. از https://ollama.com/download نصبش کن.
  echo بعد از نصب، این فایل را دوباره اجرا کن.
  pause
  exit /b 1
)
echo.
echo در حال دانلود مدل qwen2.5:3b - این مرحله به اینترنت نیاز دارد.
ollama pull qwen2.5:3b
if errorlevel 1 goto failed
echo.
echo نصب کامل شد. برای اجرا، فایل اجرا.bat را باز کن.
pause
exit /b 0
:failed
echo.
echo نصب با خطا روبه‌رو شد. اتصال اینترنت و نصب Python را بررسی کن.
pause
exit /b 1
