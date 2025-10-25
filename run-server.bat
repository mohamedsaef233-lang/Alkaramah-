@echo off
chcp 65001
title خادم EduWave - لا تغلق هذه النافذة

echo.
echo 🚀 بدء خادم EduWave...
echo 📍 الخادم سيعمل على: http://localhost:5000
echo 🌐 افتح ملف index.html في المتصفح
echo.

:: تثبيت المتطلبات
pip install flask flask-cors pandas openpyxl selenium webdriver-manager >nul 2>&1

:: تشغيل الخادم
python server.py

pause