@echo off
setlocal
cd /d "%~dp0"
echo Iniciando oConcurso...
docker compose up -d --wait --wait-timeout 120
if errorlevel 1 (
 echo Verifique se o Docker Desktop esta em execucao e tente novamente.
 pause
 exit /b 1
)
start "" "http://127.0.0.1:8765/"
