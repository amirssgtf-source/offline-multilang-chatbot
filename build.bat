@echo off
chcp 65001 >nul
cd /d "%~dp0"
python -m pip install -r requirements.txt
if errorlevel 1 goto failed
python -m pip install pyinstaller
if errorlevel 1 goto failed
python -m PyInstaller --noconfirm --clean --windowed --name OfflineMultilangChatbot --add-data "system_prompt.txt;." app.py
if errorlevel 1 goto failed
echo.
echo فایل اجرایی در پوشه dist\OfflineMultilangChatbot ساخته شد.
echo توجه: برای پاسخ‌گویی همچنان باید Ollama و مدل qwen2.5:3b نصب باشند.
pause
exit /b 0
:failed
echo ساخت فایل اجرایی ناموفق بود.
pause
exit /b 1
