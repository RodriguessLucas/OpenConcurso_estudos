@echo off
cd /d "%~dp0desktop"
if not exist node_modules\electron\dist\electron.exe (
 call npm ci
 if errorlevel 1 exit /b 1
)
call npm start
