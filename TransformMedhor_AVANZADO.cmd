@echo off
setlocal EnableExtensions DisableDelayedExpansion
chcp 65001 >nul

set "EXE=%~dp0TransformMedhor\TransformMedhor.exe"
set "CALCFG=%~dp0config\calendario_horario.toml"
set "KEYCFG=%~dp0config\filtro_claves.toml"

set "INPUT="
set "INPUT_RAW="
set "INPUT_NAME="

set "CLASS_MODE="
set "CLASS_NAME="
set "CLASS_CODE="
set "CLASS_LABEL="

set "CALC_VERSION=1"
set "FILTER_MODE="
set "FILTER_LABEL="
set "FILTER_CLI_MODE="
set "RC="

if not exist "%EXE%" goto NOEXE
if not exist "%CALCFG%" goto NOCALCFG
if not exist "%KEYCFG%" goto NOKEYCFG
if not "%~2"=="" goto TOO_MANY_ARGS

cls
echo.
echo ============================================================
echo TransformMedhor - Modo avanzado
echo ============================================================
echo.
echo Este modo permite ejecutar una transformacion especial sin
echo modificar codigo ni crear nuevos launchers permanentes.
echo.
echo Importante:
echo   - La version de calculo por defecto es 1.
echo   - El calendario horario se lee desde config\calendario_horario.toml.
echo   - El filtro de claves se lee desde config\filtro_claves.toml.
echo   - Este modo NO genera ni modifica reglas de calendario automaticamente.
echo.

if not "%~1"=="" (
    set "INPUT_RAW=%~1"
    goto INPUT_FROM_ARG
)

goto ASK_INPUT


:ASK_INPUT
echo Archivo MEDHOR
echo ------------------------------------------------------------
echo Pega la ruta del archivo MEDHOR_*.csv o arrastralo sobre esta ventana.
echo Ejemplos:
echo   C:\Datos\MEDHOR_SUR_2601.csv
echo   C:\Datos\MEDHOR_NORTE_2601.csv
echo.
set /p "INPUT_RAW=Ruta MEDHOR: "

if "%INPUT_RAW%"=="" (
    echo.
    echo ERROR: Debes indicar un archivo MEDHOR.
    echo.
    goto ASK_INPUT
)

:INPUT_FROM_ARG
set "INPUT_RAW=%INPUT_RAW:"=%"

for %%I in ("%INPUT_RAW%") do (
    set "INPUT=%%~fI"
    set "INPUT_NAME=%%~nxI"
)

call :VALIDATE_INPUT
if errorlevel 1 goto ASK_INPUT


:ASK_CLASSIFICATION
echo.
echo Tipo de salida
echo ------------------------------------------------------------
echo   1 = PRE      ^(clasificacion = 1, Preliminar^)
echo   2 = DEF      ^(clasificacion = 2, Definitivo^)
echo   3 = RELPRE   ^(clasificacion = 3, Reliquidacion preliminar^)
echo   4 = RELDEF   ^(clasificacion = 4, Reliquidacion definitiva^)
echo.
set /p "CLASS_CHOICE=Seleccione opcion [1-4]: "

if "%CLASS_CHOICE%"=="1" (
    set "CLASS_MODE=pre"
    set "CLASS_NAME=PRE"
    set "CLASS_CODE=1"
    set "CLASS_LABEL=Preliminar"
    goto ASK_CALC_VERSION
)

if "%CLASS_CHOICE%"=="2" (
    set "CLASS_MODE=def"
    set "CLASS_NAME=DEF"
    set "CLASS_CODE=2"
    set "CLASS_LABEL=Definitivo"
    goto ASK_CALC_VERSION
)

if "%CLASS_CHOICE%"=="3" (
    set "CLASS_MODE=relpre"
    set "CLASS_NAME=RELPRE"
    set "CLASS_CODE=3"
    set "CLASS_LABEL=Reliquidacion preliminar"
    goto ASK_CALC_VERSION
)

if "%CLASS_CHOICE%"=="4" (
    set "CLASS_MODE=reldef"
    set "CLASS_NAME=RELDEF"
    set "CLASS_CODE=4"
    set "CLASS_LABEL=Reliquidacion definitiva"
    goto ASK_CALC_VERSION
)

echo.
echo ERROR: Opcion invalida. Debe ser 1, 2, 3 o 4.
goto ASK_CLASSIFICATION


:ASK_CALC_VERSION
echo.
echo Version de calculo
echo ------------------------------------------------------------
echo La version de calculo es el valor que se escribira en la
echo columna final "version" del CSV generado.
echo.
echo Presiona Enter para usar 1.
echo Valores validos: 1 a 999.
echo.
set /p "CALC_VERSION_INPUT=Version de calculo [1]: "

if "%CALC_VERSION_INPUT%"=="" (
    set "CALC_VERSION=1"
) else (
    set "CALC_VERSION=%CALC_VERSION_INPUT%"
)

call :VALIDATE_CALC_VERSION "%CALC_VERSION%"
if errorlevel 1 (
    echo.
    echo ERROR: Version de calculo invalida: "%CALC_VERSION%"
    echo Debe ser un entero entre 1 y 999, sin ceros a la izquierda.
    goto ASK_CALC_VERSION
)


:ASK_FILTER
echo.
echo Filtro de claves
echo ------------------------------------------------------------
echo Archivo de filtro:
echo   "%KEYCFG%"
echo.
echo   1 = Procesar todo el MEDHOR ^(ignorar filtro de claves en esta ejecucion^)
echo   2 = Usar filtro actual de config\filtro_claves.toml
echo   3 = Abrir config\filtro_claves.toml para editar y luego usarlo
echo.
set /p "FILTER_CHOICE=Seleccione opcion [1-3]: "

if "%FILTER_CHOICE%"=="1" (
    set "FILTER_MODE=all"
    set "FILTER_LABEL=Procesar todo el MEDHOR"
    set "FILTER_CLI_MODE=ignore"
    goto ASK_CALENDAR_REVIEW
)

if "%FILTER_CHOICE%"=="2" (
    set "FILTER_MODE=use_current"
    set "FILTER_LABEL=Usar filtro actual"
    set "FILTER_CLI_MODE=use"
    goto ASK_CALENDAR_REVIEW
)

if "%FILTER_CHOICE%"=="3" (
    set "FILTER_MODE=edit_and_use"
    set "FILTER_LABEL=Editar filtro y usarlo"
    set "FILTER_CLI_MODE=use"
    goto EDIT_KEY_FILTER
)

echo.
echo ERROR: Opcion invalida. Debe ser 1, 2 o 3.
goto ASK_FILTER


:EDIT_KEY_FILTER
echo.
echo Se abrira el archivo de filtro de claves.
echo.
echo Instrucciones:
echo   1. Edita config\filtro_claves.toml.
echo   2. Guarda el archivo.
echo   3. Cierra Notepad para continuar.
echo.
pause
start "" /wait notepad "%KEYCFG%"
if not exist "%KEYCFG%" goto NOKEYCFG
goto ASK_CALENDAR_REVIEW


:ASK_CALENDAR_REVIEW
echo.
echo Configuracion horaria
echo ------------------------------------------------------------
echo Archivo de calendario horario:
echo   "%CALCFG%"
echo.
echo Este modo avanzado NO pregunta manualmente cambio de hora,
echo adelanto, retraso ni dia del cambio.
echo.
echo La regla horaria debe estar registrada en:
echo   config\calendario_horario.toml
echo.
choice /C SN /N /M "Deseas revisar o editar el calendario antes de ejecutar? [S/N]: "
if errorlevel 2 goto SUMMARY
if errorlevel 1 goto EDIT_CALENDAR


:EDIT_CALENDAR
echo.
echo Se abrira el archivo de calendario horario.
echo.
echo Instrucciones:
echo   1. Revisa o edita config\calendario_horario.toml.
echo   2. Guarda el archivo.
echo   3. Cierra Notepad para continuar.
echo.
pause
start "" /wait notepad "%CALCFG%"
if not exist "%CALCFG%" goto NOCALCFG
goto SUMMARY


:SUMMARY
cls
echo.
echo ============================================================
echo TransformMedhor - Resumen de ejecucion avanzada
echo ============================================================
echo.
echo Archivo MEDHOR:
echo   "%INPUT%"
echo.
echo Clasificacion:
echo   %CLASS_NAME% ^(%CLASS_CODE% - %CLASS_LABEL%^)
echo.
echo Version de calculo:
echo   %CALC_VERSION%
echo.
echo Filtro de claves:
echo   %FILTER_LABEL%
echo.
echo Configuracion horaria:
echo   "%CALCFG%"
echo.
echo Ejecutable:
echo   "%EXE%"
echo.
echo ------------------------------------------------------------
echo Comando que se ejecutara:
echo.

if "%FILTER_CLI_MODE%"=="ignore" (
    echo   "%EXE%" "%INPUT%" --clasificacion %CLASS_MODE% --calc-version %CALC_VERSION% --calendar-config "%CALCFG%" --keys-config "%KEYCFG%" --ignore-key-filter
) else (
    echo   "%EXE%" "%INPUT%" --clasificacion %CLASS_MODE% --calc-version %CALC_VERSION% --calendar-config "%CALCFG%" --keys-config "%KEYCFG%"
)

echo.
echo ------------------------------------------------------------
choice /C SN /N /M "Confirmas la ejecucion? [S/N]: "
if errorlevel 2 goto CANCELLED
if errorlevel 1 goto RUN_TRANSFORM


:RUN_TRANSFORM
echo.
echo Ejecutando TransformMedhor...
echo.

if "%FILTER_CLI_MODE%"=="ignore" (
    "%EXE%" "%INPUT%" --clasificacion %CLASS_MODE% --calc-version %CALC_VERSION% --calendar-config "%CALCFG%" --keys-config "%KEYCFG%" --ignore-key-filter
) else (
    "%EXE%" "%INPUT%" --clasificacion %CLASS_MODE% --calc-version %CALC_VERSION% --calendar-config "%CALCFG%" --keys-config "%KEYCFG%"
)

set "RC=%ERRORLEVEL%"

echo.
if not "%RC%"=="0" goto ERR

echo ============================================================
echo OK: ejecucion completada correctamente.
echo ============================================================
echo.
echo Clasificacion generada : %CLASS_NAME% ^(%CLASS_CODE% - %CLASS_LABEL%^)
echo Version de calculo    : %CALC_VERSION%
echo Filtro de claves      : %FILTER_LABEL%
echo Log exe               : "%~dp0TransformMedhor\TransformMedhor.log"
echo Output/log            : en la misma carpeta del MEDHOR.
echo Configuracion horario : "%CALCFG%"
echo Configuracion filtro  : "%KEYCFG%"
echo.
pause
exit /b 0


:VALIDATE_INPUT
if "%INPUT%"=="" exit /b 1

if not exist "%INPUT%" (
    echo.
    echo ERROR: No existe el archivo de entrada:
    echo   "%INPUT%"
    echo.
    exit /b 1
)

if exist "%INPUT%\*" (
    echo.
    echo ERROR: La entrada recibida es una carpeta, no un archivo MEDHOR:
    echo   "%INPUT%"
    echo.
    exit /b 1
)

if /I not "%INPUT_NAME:~0,7%"=="MEDHOR_" (
    echo.
    echo ERROR: El archivo de entrada no parece ser un MEDHOR valido:
    echo   "%INPUT_NAME%"
    echo.
    echo Esperado:
    echo   MEDHOR_SUR_YYMM.csv
    echo   MEDHOR_NORTE_YYMM.csv
    echo.
    exit /b 1
)

if /I not "%INPUT_NAME:~-4%"==".csv" (
    echo.
    echo ERROR: El archivo de entrada debe ser .csv:
    echo   "%INPUT_NAME%"
    echo.
    exit /b 1
)

exit /b 0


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
echo.
echo Debe existir:
echo   TransformMedhor\TransformMedhor.exe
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


:TOO_MANY_ARGS
echo ERROR: Demasiados argumentos.
echo.
echo Uso permitido:
echo   TransformMedhor_AVANZADO.cmd
echo   TransformMedhor_AVANZADO.cmd "MEDHOR_SUR_2601.csv"
echo.
pause
exit /b 1


:CANCELLED
echo.
echo Ejecucion cancelada por el usuario.
echo.
pause
exit /b 0


:ERR
echo ============================================================
echo ERROR: TransformMedhor termino con codigo %RC%.
echo ============================================================
echo.
echo Clasificacion intentada: %CLASS_NAME% ^(%CLASS_CODE% - %CLASS_LABEL%^)
echo Version de calculo    : %CALC_VERSION%
echo Filtro de claves      : %FILTER_LABEL%
echo Log exe               : "%~dp0TransformMedhor\TransformMedhor.log"
echo Output/log            : en la misma carpeta del MEDHOR.
echo Configuracion horario : "%CALCFG%"
echo Configuracion filtro  : "%KEYCFG%"
echo.
pause
exit /b %RC%