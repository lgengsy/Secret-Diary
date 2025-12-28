@echo off
title 秘密日记启动器
echo ---------------------------------------
echo   正在准备启动秘密日记...
echo ---------------------------------------
cd /d %~dp0
powershell -NoProfile -ExecutionPolicy Bypass -File server_windows.ps1
pause
