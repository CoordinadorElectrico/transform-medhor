@echo off
chcp 65001 >nul

set "CFG=%~dp0config\calendario_horario.toml"

if not exist "%CFG%" (
  echo ERROR: No se encuentra el archivo de configuracion:
  echo   "%CFG%"
  pause
  exit /b 1
)

notepad "%CFG%"
exit /b 0