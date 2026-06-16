@echo off
chcp 65001 >nul

set "CFG=%~dp0config\filtro_claves.toml"

if not exist "%CFG%" (
  echo ERROR: No se encuentra el archivo de filtro de claves:
  echo   "%CFG%"
  pause
  exit /b 1
)

notepad "%CFG%"
exit /b 0