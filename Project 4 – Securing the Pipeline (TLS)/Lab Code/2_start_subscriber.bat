@echo off
title 2 - TLS Subscriber
cd /d "%~dp0"
call "%USERPROFILE%\anaconda3\Scripts\activate.bat"
pip show paho-mqtt >nul 2>&1 || pip install paho-mqtt
echo.
echo === Test: connecting WITHOUT TLS (this SHOULD fail) ===
mosquitto_sub -h localhost -p 8883 -t "test/#" -W 3
echo.
echo === Starting TLS subscriber ===
python subscriber_tls.py
pause
