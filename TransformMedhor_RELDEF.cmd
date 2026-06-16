@echo off
chcp 65001 >nul

set "EXE=%~dp0TransformMedhor\TransformMedhor.exe"
set "CALCFG=%~dp0config\calendario_horario.toml"
set "KEYCFG=%~dp0config\filtro_claves.toml"

if not exist "%EXE%" goto NOEXE
if not exist "%CALCFG%" goto NOCALCFG
if not exist "%KEYCFG%" goto NOKEYCFG
if "%~1"=="" goto USAGE

echo.
echo Running RELDEF:
echo   "%EXE%" "%~f1" --clasificacion reldef --calendar-config "%CALCFG%" --keys-config "%KEYCFG%"
echo.

"%EXE%" "%~f1" --clasificacion reldef --calendar-config "%CALCFG%" --keys-config "%KEYCFG%"
set "RC=%ERRORLEVEL%"

echo.
if not "%RC%"=="0" goto ERR

echo OK.
echo Log exe: "%~dp0TransformMedhor\TransformMedhor.log"
echo Output/log: en la misma carpeta del MEDHOR.
echo Configuracion horaria usada: "%CALCFG%"
echo Filtro de claves usado: "%KEYCFG%"
echo.
pause
exit /b 0

:NOEXE
echo ERROR: Executable not found:
echo   "%EXE%"
pause
exit /b 10

:NOCALCFG
echo ERROR: No se encuentra el archivo de configuracion horaria:
echo   "%CALCFG%"
echo.
echo Debe existir:
echo   config\calendario_horario.toml
pause
exit /b 11

:NOKEYCFG
echo ERROR: No se encuentra el archivo de filtro de claves:
echo   "%KEYCFG%"
echo.
echo Debe existir:
echo   config\filtro_claves.toml
pause
exit /b 12

:USAGE
echo USAGE:
echo   TransformMedhor_RELDEF.cmd "MEDHOR_SUR_2601.csv"
echo   Tambien puedes arrastrar el MEDHOR_*.csv sobre este .cmd
pause
exit /b 1

:ERR
echo ERROR: exited with code %RC%
echo Log exe: "%~dp0TransformMedhor\TransformMedhor.log"
echo Output/log: en la misma carpeta del MEDHOR.
echo Configuracion horaria usada: "%CALCFG%"
echo Filtro de claves usado: "%KEYCFG%"
pause
exit /b %RC%