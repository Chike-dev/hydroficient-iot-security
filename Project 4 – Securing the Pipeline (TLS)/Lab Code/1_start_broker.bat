@echo off
title 1 - Mosquitto TLS Broker
cd /d "%~dp0"
taskkill /IM mosquitto.exe /F >nul 2>&1
echo Starting Mosquitto with TLS on port 8883...
where mosquitto >nul 2>&1
if %errorlevel%==0 (mosquitto -c mosquitto_tls.conf -v) else ("C:\Program Files\mosquitto\mosquitto.exe" -c mosquitto_tls.conf -v)
pause
