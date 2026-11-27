@echo off
title 3 - TLS Publisher
cd /d "%~dp0"
call "%USERPROFILE%\anaconda3\Scripts\activate.bat"
python publisher_tls.py
pause
