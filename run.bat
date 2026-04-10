@echo off
chcp 65001 >nul
title YouTube Downloader

echo ========================================
echo    YOUTUBE DOWNLOADER
echo ========================================
echo.
echo Dang khoi dong Web Server...
echo Mo trinh duyet: http://localhost:8899
echo.
start http://localhost:8899
python app.py

pause
