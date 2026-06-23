@echo off
setlocal EnableExtensions DisableDelayedExpansion
chcp 65001 >nul

set "CLASS_MODE=relpre"
set "CLASS_NAME=RELPRE"
set "CLASS_CODE=3"
set "CLASS_LABEL=Reliquidacion preliminar"

set "EXE=%~dp0TransformMedhor\TransformMedhor.exe"
set "CALCFG=%~dp0config\calendario_horario.toml"
set "KEYCFG=%~dp0config\filtro_claves.toml"

if not exist "%EXE%" goto NOEXE
if not exist "%CALCFG%" goto NOCALCFG
if not exist "%KEYCFG%" goto NOKEYCFG
if "%~1"=="" goto USAGE
if not "%~3"=="" goto TOO_MANY_ARGS

set "INPUT=%~f1"
set "INPUT_NAME=%~nx1"

if not exist "%INPUT%" goto NOINPUT
if exist "%INPUT%\*" goto INPUT_IS_DIR
if /I not "%~x1"==".csv" goto BADINPUT
if /I not "%INPUT_NAME:~0,7%"=="MEDHOR_" goto BADINPUT

call :RESOLVE_CALC_VERSION "%~2"
if errorlevel 1 goto BADVERSION

echo.
echo TransformMedhor - Ejecucion rapida %CLASS_NAME%
echo ==================================================
echo Archivo MEDHOR       : "%INPUT%"
echo Clasificacion        : %CLASS_MODE% ^(%CLASS_CODE% - %CLASS_LABEL%^)
echo Version de calculo   : %CALC_VERSION%
echo Origen version       : %CALC_VERSION_SOURCE%
echo Configuracion horario: "%CALCFG%"
echo Filtro de claves     : "%KEYCFG%"
echo.
echo Comando:
echo   "%EXE%" "%INPUT%" --clasificacion %CLASS_MODE% --calc-version %CALC_VERSION% --calendar-config "%CALCFG%" --keys-config "%KEYCFG%"
echo.

"%EXE%" "%INPUT%" --clasificacion %CLASS_MODE% --calc-version %CALC_VERSION% --calendar-config "%CALCFG%" --keys-config "%KEYCFG%"
set "RC=%ERRORLEVEL%"

echo.
if not "%RC%"=="0" goto ERR

echo OK.
echo Clasificacion generada : %CLASS_MODE% ^(%CLASS_CODE% - %CLASS_LABEL%^)
echo Version de calculo    : %CALC_VERSION%
echo Log exe               : "%~dp0TransformMedhor\TransformMedhor.log"
echo Output/log            : en la misma carpeta del MEDHOR.
echo Configuracion horario : "%CALCFG%"
echo Filtro de claves      : "%KEYCFG%"
echo.
pause
exit /b 0


:RESOLVE_CALC_VERSION
set "ARG_VERSION=%~1"

if "%ARG_VERSION%"=="" goto RESOLVE_FROM_LAUNCHER_NAME

set "CALC_VERSION=%ARG_VERSION%"
set "CALC_VERSION_SOURCE=segundo argumento"
goto RESOLVE_VALIDATE


:RESOLVE_FROM_LAUNCHER_NAME
set "LAUNCHER_STEM=%~n0"
set "SUFFIX=%LAUNCHER_STEM:*_v=%"

if /I "%SUFFIX%"=="%LAUNCHER_STEM%" goto RESOLVE_DEFAULT_VERSION

set "CALC_VERSION=%SUFFIX%"
set "CALC_VERSION_SOURCE=nombre del launcher"
goto RESOLVE_VALIDATE


:RESOLVE_DEFAULT_VERSION
set "CALC_VERSION=1"
set "CALC_VERSION_SOURCE=valor por defecto"
goto RESOLVE_VALIDATE


:RESOLVE_VALIDATE
call :VALIDATE_CALC_VERSION "%CALC_VERSION%"
exit /b %ERRORLEVEL%


:VALIDATE_CALC_VERSION
set "V=%~1"

if "%V%"=="" exit /b 1

for /f "delims=0123456789" %%A in ("%V%") do exit /b 1

if "%V%"=="0" exit /b 1
if not "%V%"=="1" if "%V:~0,1%"=="0" exit /b 1
if not "%V:~3%"=="" exit /b 1

set /a "VNUM=%V%" >nul 2>nul
if errorlevel 1 exit /b 1

if %VNUM% LSS 1 exit /b 1
if %VNUM% GTR 999 exit /b 1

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


:NOINPUT
echo ERROR: No existe el archivo de entrada:
echo   "%INPUT%"
pause
exit /b 13


:INPUT_IS_DIR
echo ERROR: La entrada recibida es una carpeta, no un archivo MEDHOR:
echo   "%INPUT%"
pause
exit /b 13


:BADINPUT
echo ERROR: El archivo de entrada no parece ser un MEDHOR valido:
echo   "%INPUT_NAME%"
echo.
echo Esperado:
echo   MEDHOR_SUR_YYMM.csv
echo   MEDHOR_NORTE_YYMM.csv
pause
exit /b 13


:BADVERSION
echo ERROR: Version de calculo invalida.
echo.
echo Valor detectado:
echo   "%CALC_VERSION%"
echo Origen:
echo   %CALC_VERSION_SOURCE%
echo.
echo La version de calculo debe ser un entero entre 1 y 999.
echo Ejemplos validos:
echo   1
echo   2
echo   3
echo.
pause
exit /b 14


:TOO_MANY_ARGS
echo ERROR: Demasiados argumentos.
echo.
goto USAGE


:USAGE
echo USAGE:
echo   TransformMedhor_RELPRE_v1.cmd "MEDHOR_SUR_2601.csv"
echo   TransformMedhor_RELPRE_v1.cmd "MEDHOR_SUR_2601.csv" 2
echo.
echo Tambien puedes arrastrar el MEDHOR_*.csv sobre este .cmd.
echo.
echo Version de calculo:
echo   - Sin segundo argumento: se usa la version indicada en el nombre del launcher, por ejemplo _v1.
echo   - Con segundo argumento: ese valor tiene prioridad.
echo   - Para drag-and-drop con version 2, copia este .cmd y renombralo como:
echo       TransformMedhor_RELPRE_v2.cmd
echo.
pause
exit /b 1


:ERR
echo ERROR: exited with code %RC%
echo Clasificacion intentada: %CLASS_MODE% ^(%CLASS_CODE% - %CLASS_LABEL%^)
echo Version de calculo    : %CALC_VERSION%
echo Log exe               : "%~dp0TransformMedhor\TransformMedhor.log"
echo Output/log            : en la misma carpeta del MEDHOR.
echo Configuracion horario : "%CALCFG%"
echo Filtro de claves      : "%KEYCFG%"
pause
exit /b %RC%