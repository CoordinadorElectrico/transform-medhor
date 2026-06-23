# TransformMedhor

> Herramienta interna portable para transformar archivos `MEDHOR_ZONA_YYMM.csv` al formato `Medidas_Distribuidoras_ZONA_YYMM{clasificacion}.csv`, con soporte para clasificación preliminar, definitiva, reliquidación preliminar, reliquidación definitiva, versión de cálculo configurable, calendario horario externo y filtro opcional de claves.

---

## Estado del proyecto

| Ítem                   | Estado                            |
| ---------------------- | --------------------------------- |
| Versión estable actual | `v1.4.0`                          |
| Plataforma objetivo    | Windows                           |
| Tipo de distribución   | Portable `onedir` con PyInstaller |
| Lenguaje principal     | Python                            |
| Motor de procesamiento | Polars                            |
| Configuración externa  | TOML                              |
| Repositorio            | Privado / interno                 |
| Artefacto distribuible | `TransformMedhor_1.4.0_win64.zip` |

---

## Tabla de contenidos

1. [Resumen](#1-resumen)
2. [Alcance funcional](#2-alcance-funcional)
3. [Clasificaciones soportadas](#3-clasificaciones-soportadas)
4. [Versión de cálculo](#4-versión-de-cálculo)
5. [Modo avanzado](#5-modo-avanzado)
6. [Formato de entrada](#6-formato-de-entrada)
7. [Formato de salida](#7-formato-de-salida)
8. [Configuración horaria](#8-configuración-horaria)
9. [Filtro opcional de claves](#9-filtro-opcional-de-claves)
10. [Estructura del repositorio](#10-estructura-del-repositorio)
11. [Estructura del paquete portable](#11-estructura-del-paquete-portable)
12. [Preparación del entorno de desarrollo](#12-preparación-del-entorno-de-desarrollo)
13. [Construcción del ejecutable](#13-construcción-del-ejecutable)
14. [Empaquetado del release](#14-empaquetado-del-release)
15. [Validación operativa](#15-validación-operativa)
16. [Flujo Git recomendado](#16-flujo-git-recomendado)
17. [Buenas prácticas de versionamiento](#17-buenas-prácticas-de-versionamiento)
18. [Archivos que no deben subirse](#18-archivos-que-no-deben-subirse)
19. [Mantenimiento](#19-mantenimiento)
20. [Notas de seguridad](#20-notas-de-seguridad)
21. [Release actual](#21-release-actual)

---

## 1. Resumen

**TransformMedhor** es una herramienta interna diseñada para transformar archivos mensuales `MEDHOR` al formato requerido por el proceso de medidas de distribuidoras.

La herramienta permite generar archivos de salida para cuatro escenarios operativos:

* preliminar;
* definitivo;
* reliquidación preliminar;
* reliquidación definitiva.

Desde `v1.4.0`, la herramienta incorpora además el concepto explícito de **versión de cálculo**, que corresponde al valor escrito en la columna final `version` del CSV generado. Por defecto este valor es `1`, pero puede indicarse `2`, `3` u otro valor permitido cuando el proceso lo requiera.

La operación normal sigue siendo rápida: el usuario final arrastra el archivo `MEDHOR_*.csv` sobre un `.cmd` portable. Para casos especiales, existe un launcher interactivo:

```text
TransformMedhor_AVANZADO.cmd
```

La herramienta incorpora dos configuraciones externas:

1. `config\calendario_horario.toml`, para definir días operativos especiales asociados a cambios de hora.
2. `config\filtro_claves.toml`, para transformar opcionalmente solo un subconjunto de claves.

El objetivo principal es mantener un proceso **portable, reproducible, auditable y seguro**, sin requerir instalación de Python ni librerías adicionales en el equipo del usuario final.

---

## 2. Alcance funcional

TransformMedhor realiza las siguientes acciones:

* lee archivos `MEDHOR_ZONA_YYMM.csv`;
* valida el nombre del archivo de entrada;
* calcula campos horarios mensuales y diarios;
* aplica reglas especiales de cambio horario cuando corresponda;
* genera la estructura de salida `Medidas_Distribuidoras`;
* asigna la clasificación correspondiente según el launcher utilizado;
* permite definir la columna final `version` mediante una versión de cálculo configurable;
* permite filtrar por claves específicas mediante configuración TOML;
* permite ignorar el filtro de claves en una ejecución avanzada cuando se requiere procesar todo el MEDHOR;
* escribe la salida con separador `;`;
* fuerza saltos de línea `CRLF`, requeridos por plataformas Windows o cargadores legados;
* escribe medidas numéricas con 6 decimales;
* genera logs de auditoría y diagnóstico;
* evita sobrescribir salidas existentes mediante timestamp automático;
* puede empaquetarse como aplicación portable Windows.

---

## 3. Clasificaciones soportadas

La clasificación se controla mediante el launcher ejecutado o mediante el modo avanzado.

| Caso operativo           | Launcher oficial                | Parámetro interno | Valor en columna `clasificacion` |
| ------------------------ | ------------------------------- | ----------------: | -------------------------------: |
| Preliminar               | `TransformMedhor_PRE_v1.cmd`    |             `pre` |                              `1` |
| Definitivo               | `TransformMedhor_DEF_v1.cmd`    |             `def` |                              `2` |
| Reliquidación preliminar | `TransformMedhor_RELPRE_v1.cmd` |          `relpre` |                              `3` |
| Reliquidación definitiva | `TransformMedhor_RELDEF_v1.cmd` |          `reldef` |                              `4` |

Los launchers oficiales terminan en `_v1` porque, por defecto, generan:

```text
version = 1
```

La versión de cálculo puede cambiarse sin crear nuevos archivos oficiales del repositorio, usando segundo argumento, renombrando una copia del launcher o mediante `TransformMedhor_AVANZADO.cmd`.

---

## 4. Versión de cálculo

La **versión de cálculo** corresponde al valor escrito en la columna final `version` del CSV generado.

No debe confundirse con la versión del software.

Ejemplo:

| Concepto             | Ejemplo                                           |
| -------------------- | ------------------------------------------------- |
| Versión del software | `TransformMedhor v1.4.0`                          |
| Versión de cálculo   | `version = 1`, `version = 2`, `version = 3`, etc. |

TransformMedhor `v1.4.0` puede generar un archivo con:

```text
version = 1
```

y también puede generar un archivo con:

```text
version = 2
```

si el usuario lo indica explícitamente.

### 4.1 Regla por defecto

Si no se indica nada especial, la versión de cálculo es:

```text
1
```

Esto corresponde al uso normal.

### 4.2 Valores permitidos

La versión de cálculo debe ser:

* número entero;
* mayor o igual a `1`;
* menor o igual a `999`.

Valores válidos:

```text
1
2
3
10
999
```

Valores inválidos:

```text
0
-1
abc
1.5
1000
```

### 4.3 Formas de indicar versión de cálculo

Existen tres formas operativas.

#### Opción A: usar el modo avanzado

Ejecutar:

```text
TransformMedhor_AVANZADO.cmd
```

El modo avanzado permite elegir la versión de cálculo durante la ejecución.

#### Opción B: entregar la versión como segundo argumento del launcher

Ejemplo:

```bat
TransformMedhor_RELPRE_v1.cmd "C:\Datos\MEDHOR_SUR_2506.csv" 2
```

Resultado esperado:

| Campo           | Valor |
| --------------- | ----: |
| `clasificacion` |   `3` |
| `version`       |   `2` |

Otro ejemplo:

```bat
TransformMedhor_DEF_v1.cmd "C:\Datos\MEDHOR_NORTE_2601.csv" 3
```

Resultado esperado:

| Campo           | Valor |
| --------------- | ----: |
| `clasificacion` |   `2` |
| `version`       |   `3` |

#### Opción C: copiar y renombrar un launcher

Ejemplo para generar RELPRE con `version = 2` mediante arrastrar y soltar:

1. Copiar:

```text
TransformMedhor_RELPRE_v1.cmd
```

2. Pegar la copia en la misma carpeta.

3. Renombrar la copia como:

```text
TransformMedhor_RELPRE_v2.cmd
```

4. Arrastrar el archivo `MEDHOR_*.csv` sobre:

```text
TransformMedhor_RELPRE_v2.cmd
```

Resultado esperado:

| Campo           | Valor |
| --------------- | ----: |
| `clasificacion` |   `3` |
| `version`       |   `2` |

La regla general es:

| Nombre del launcher | Versión de cálculo |
| ------------------- | -----------------: |
| `*_v1.cmd`          |                `1` |
| `*_v2.cmd`          |                `2` |
| `*_v3.cmd`          |                `3` |

### 4.4 Precedencia de versión de cálculo

Si existen varias formas de indicar versión, se aplica esta precedencia:

1. Segundo argumento explícito del `.cmd`.
2. Sufijo del nombre del launcher, por ejemplo `_v2`.
3. Valor por defecto `1`.

Ejemplo:

```bat
TransformMedhor_RELPRE_v2.cmd "C:\Datos\MEDHOR_SUR_2506.csv"
```

Genera:

```text
version = 2
```

Pero:

```bat
TransformMedhor_RELPRE_v2.cmd "C:\Datos\MEDHOR_SUR_2506.csv" 3
```

Genera:

```text
version = 3
```

porque el segundo argumento tiene prioridad sobre el nombre del launcher.

### 4.5 Argumento interno del ejecutable

El argumento canónico del ejecutable es:

```text
--calc-version
```

Ejemplo técnico:

```bat
TransformMedhor.exe "MEDHOR_SUR_2506.csv" --clasificacion relpre --calc-version 2
```

El argumento antiguo `--version` se mantiene como alias compatible, pero la documentación y los launchers nuevos usan `--calc-version`.

---

## 5. Modo avanzado

El paquete portable incluye:

```text
TransformMedhor_AVANZADO.cmd
```

Este launcher permite una ejecución guiada para casos especiales, sin modificar código ni crear launchers permanentes adicionales.

El modo avanzado pregunta:

1. Ruta del archivo `MEDHOR`.
2. Tipo de salida:

   * `1 = PRE`
   * `2 = DEF`
   * `3 = RELPRE`
   * `4 = RELDEF`
3. Versión de cálculo.
4. Modo de filtro de claves.
5. Revisión opcional de calendario horario.
6. Confirmación final antes de ejecutar.

El modo avanzado permite elegir entre tres modos de filtro:

| Opción | Efecto                                                                      |
| -----: | --------------------------------------------------------------------------- |
|    `1` | Procesar todo el MEDHOR e ignorar el filtro de claves solo en esa ejecución |
|    `2` | Usar el filtro actual de `config\filtro_claves.toml`                        |
|    `3` | Abrir `config\filtro_claves.toml`, editarlo y luego usarlo                  |

El modo avanzado también permite abrir:

```text
config\calendario_horario.toml
```

antes de ejecutar.

Importante:

* El modo avanzado no reemplaza los launchers rápidos.
* El modo avanzado no crea reglas de calendario automáticamente.
* El modo avanzado no pregunta manualmente si hay adelanto o atraso horario.
* Las reglas de cambio horario deben quedar registradas en `config\calendario_horario.toml`.
* El modo avanzado es para ejecuciones especiales o asistidas.

---

## 6. Formato de entrada

El archivo de entrada debe cumplir la convención:

```text
MEDHOR_{ZONA}_{YYMM}.csv
```

Donde:

| Componente | Descripción                                       | Ejemplo |
| ---------- | ------------------------------------------------- | ------- |
| `ZONA`     | Zona del archivo. Valores válidos: `SUR`, `NORTE` | `SUR`   |
| `YYMM`     | Año y mes en formato de cuatro dígitos            | `2601`  |

Ejemplos válidos:

```text
MEDHOR_SUR_2601.csv
MEDHOR_NORTE_2601.csv
MEDHOR_SUR_2604.csv
MEDHOR_SUR_2609.csv
```

El archivo de entrada debe venir sin encabezado y separado por coma.

Estructura esperada:

| Columna | Nombre lógico | Descripción                              |
| ------: | ------------- | ---------------------------------------- |
|       1 | `q`           | Cuarto de hora correlativo del mes       |
|       2 | `clave`       | Clave del registro                       |
|       3 | `m1`          | Medida 1 original                        |
|       4 | `m3`          | Medida 3 original                        |
|       5 | `unused`      | Campo no utilizado por la transformación |

Ejemplo conceptual:

```csv
1,NETEO_EJEMPLO_001,123.456,123.456,0
2,NETEO_EJEMPLO_001,124.456,124.456,0
3,NETEO_EJEMPLO_001,125.456,125.456,0
4,NETEO_EJEMPLO_001,126.456,126.456,0
```

---

## 7. Formato de salida

El archivo de salida se genera en la misma carpeta del archivo `MEDHOR`.

Convención de nombres:

```text
Medidas_Distribuidoras_{ZONA}_{YYMM}{clasificacion}.csv
```

Ejemplos:

```text
Medidas_Distribuidoras_SUR_2601pre.csv
Medidas_Distribuidoras_SUR_2601def.csv
Medidas_Distribuidoras_SUR_2601relpre.csv
Medidas_Distribuidoras_SUR_2601reldef.csv
```

La versión de cálculo no cambia el nombre del archivo de salida.

Ejemplo:

```text
TransformMedhor_RELPRE_v1.cmd "MEDHOR_SUR_2506.csv" 2
```

genera un CSV con:

```text
version = 2
```

pero el nombre de salida sigue siendo:

```text
Medidas_Distribuidoras_SUR_2506relpre.csv
```

Si el archivo de salida ya existe, TransformMedhor no lo sobrescribe. En su lugar genera un nuevo archivo con timestamp.

Ejemplo:

```text
Medidas_Distribuidoras_SUR_2601pre_20260212_153022.csv
```

Columnas generadas:

| Orden | Columna          |
| ----: | ---------------- |
|     1 | `hora mensual`   |
|     2 | `hora dia`       |
|     3 | `cuarto de hora` |
|     4 | `clave`          |
|     5 | `medida 1`       |
|     6 | `medida 2`       |
|     7 | `medida 3`       |
|     8 | `Tipo Cálculo`   |
|     9 | `Periodicidad`   |
|    10 | `año`            |
|    11 | `fecha inicio`   |
|    12 | `fecha fin`      |
|    13 | `clasificacion`  |
|    14 | `version`        |

Reglas principales:

| Campo            | Regla                                           |
| ---------------- | ----------------------------------------------- |
| `hora mensual`   | Correlativo horario mensual calculado desde `q` |
| `hora dia`       | Calculado según calendario operativo            |
| `cuarto de hora` | Valor entre `1` y `4`                           |
| `medida 1`       | Proviene de la tercera columna del MEDHOR       |
| `medida 2`       | Copia de `medida 1`                             |
| `medida 3`       | Proviene de la cuarta columna del MEDHOR        |
| `Tipo Cálculo`   | `1`                                             |
| `Periodicidad`   | `mensual`                                       |
| `clasificacion`  | Depende del launcher o modo avanzado            |
| `version`        | Depende de la versión de cálculo                |

Características físicas del CSV generado:

| Propiedad            | Valor |
| -------------------- | ----- |
| Separador            | `;`   |
| Encoding             | UTF-8 |
| Saltos de línea      | CRLF  |
| Encabezado           | Sí    |
| Decimales en medidas | 6     |

---

## 8. Configuración horaria

La configuración horaria se administra mediante:

```text
config\calendario_horario.toml
```

Este archivo permite definir días operativos especiales sin modificar el código fuente ni recompilar el ejecutable.

Reglas operativas soportadas:

| Tipo de día              | Rango de `hora dia` |
| ------------------------ | ------------------- |
| Día normal               | `1` a `24`          |
| Día con atraso horario   | `1` a `25`          |
| Día con adelanto horario | `2` a `24`          |

Reglas incluidas en la versión actual:

| Fecha        | Regla                                      |
| ------------ | ------------------------------------------ |
| `04-04-2026` | Día operativo con `hora dia` de `1` a `25` |
| `06-09-2026` | Día operativo con `hora dia` de `2` a `24` |

Para editar la configuración horaria desde el paquete portable:

```text
Abrir_configuracion_horaria.cmd
```

También puede abrirse desde:

```text
TransformMedhor_AVANZADO.cmd
```

Ejemplo de regla TOML:

```toml
[[reglas]]
habilitado = true
zona = "ALL"
anio = 2026
mes = 4
dia = 4
hora_dia_inicio = 1
hora_dia_fin = 25
descripcion = "Cambio horario invierno Chile 2026: atraso de 60 minutos; día operativo con 25 horas."
fuente = "Cambio de hora informado para Chile continental."
```

El cambio horario no debe ingresarse manualmente en cada ejecución. Si existe una regla especial, debe quedar registrada en `config\calendario_horario.toml`.

---

## 9. Filtro opcional de claves

El filtro de claves se administra mediante:

```text
config\filtro_claves.toml
```

Por defecto, el filtro debe quedar desactivado:

```toml
habilitado = false
```

Con ese valor, TransformMedhor transforma todo el archivo `MEDHOR`.

Para transformar solo algunas claves, se debe activar el filtro:

```toml
habilitado = true
modo = "include"
estricto = true

claves = [
  "NETEO_CHCABUCO_023_ET6Dx",
  "NETEO_ELECDA_CAL_023Dx",
  "NETEO_LANEGRA_023_E7Dx",
]
```

Significado de los parámetros:

| Parámetro    | Valor       | Efecto                                                             |
| ------------ | ----------- | ------------------------------------------------------------------ |
| `habilitado` | `false`     | Transforma todo el MEDHOR                                          |
| `habilitado` | `true`      | Transforma solo las claves listadas                                |
| `modo`       | `"include"` | Conserva únicamente las claves indicadas                           |
| `estricto`   | `true`      | Falla si alguna clave solicitada no existe                         |
| `estricto`   | `false`     | Genera salida con las claves encontradas y deja advertencia en log |

Para editar el filtro desde el paquete portable:

```text
Abrir_filtro_claves.cmd
```

También puede abrirse desde:

```text
TransformMedhor_AVANZADO.cmd
```

En modo avanzado se puede elegir:

* procesar todo el MEDHOR, ignorando el filtro solo en esa ejecución;
* usar el filtro actual;
* abrir el filtro, editarlo y usarlo.

Recomendación obligatoria para releases oficiales:

```toml
habilitado = false
```

No dejar claves operativas activas en el paquete oficial, salvo que el release esté destinado explícitamente a una prueba controlada.

---

## 10. Estructura del repositorio

Estructura esperada del repositorio de desarrollo:

```text
TransformMedhor/
│
├── src/
│   └── transform_medhor.py
│
├── assets/
│   └── TransformMedhor.ico
│
├── build/
│   ├── app.manifest
│   └── version_info.txt
│
├── config/
│   ├── calendario_horario.toml
│   └── filtro_claves.toml
│
├── tools/
│   └── check_git_clean.py
│
├── TransformMedhor_PRE_v1.cmd
├── TransformMedhor_DEF_v1.cmd
├── TransformMedhor_RELPRE_v1.cmd
├── TransformMedhor_RELDEF_v1.cmd
├── TransformMedhor_AVANZADO.cmd
├── Abrir_configuracion_horaria.cmd
├── Abrir_filtro_claves.cmd
│
├── README.md
├── README_USUARIO.txt
├── CHANGELOG.md
├── requirements-build.txt
├── .gitignore
└── .gitattributes
```

Carpetas como `.venv`, `dist` y `release` pueden existir localmente, pero no deben versionarse.

---

## 11. Estructura del paquete portable

El paquete final distribuible debe tener esta estructura:

```text
TransformMedhor_1.4.0_win64/
│
├── TransformMedhor_PRE_v1.cmd
├── TransformMedhor_DEF_v1.cmd
├── TransformMedhor_RELPRE_v1.cmd
├── TransformMedhor_RELDEF_v1.cmd
├── TransformMedhor_AVANZADO.cmd
├── Abrir_configuracion_horaria.cmd
├── Abrir_filtro_claves.cmd
├── README_USUARIO.txt
│
├── config/
│   ├── calendario_horario.toml
│   └── filtro_claves.toml
│
└── TransformMedhor/
    ├── TransformMedhor.exe
    └── dependencias internas generadas por PyInstaller
```

El usuario final debe ejecutar los `.cmd` desde la raíz del paquete portable.

---

## 12. Preparación del entorno de desarrollo

Desde CMD:

```bat
cd /d C:\Trabajo\TransformMedhor
```

Crear entorno virtual, si no existe:

```bat
python -m venv .venv
```

Activar entorno virtual:

```bat
.\.venv\Scripts\activate
```

Instalar dependencias:

```bat
pip install -r requirements-build.txt
```

Actualizar `requirements-build.txt` solo cuando corresponda por cambios reales de dependencias:

```bat
pip freeze > requirements-build.txt
```

Validar sintaxis del motor Python:

```bat
python -m py_compile src\transform_medhor.py
```

Ejecutar verificador interno antes de preparar commits:

```bat
python tools\check_git_clean.py
```

---

## 13. Construcción del ejecutable

Desde CMD, en la raíz del proyecto:

```bat
cd /d C:\Trabajo\TransformMedhor
.\.venv\Scripts\activate
```

Limpiar builds anteriores, si corresponde:

```bat
rmdir /s /q dist 2>nul
rmdir /s /q build\TransformMedhor 2>nul
rmdir /s /q build\_pyinstaller 2>nul
```

Ejecutar PyInstaller:

```bat
pyinstaller --noconfirm --clean --onedir --name TransformMedhor ^
  --version-file ".\build\version_info.txt" ^
  --manifest ".\build\app.manifest" ^
  --icon ".\assets\TransformMedhor.ico" ^
  --collect-all polars ^
  --noupx ^
  ".\src\transform_medhor.py"
```

El ejecutable queda en:

```text
dist\TransformMedhor\TransformMedhor.exe
```

---

## 14. Empaquetado del release

Desde CMD, en la raíz del proyecto:

```bat
cd /d C:\Trabajo\TransformMedhor
```

Eliminar release anterior y recrear carpeta:

```bat
rmdir /s /q release 2>nul
mkdir release
```

Copiar ejecutable y dependencias:

```bat
xcopy /e /i /y dist\TransformMedhor release\TransformMedhor
```

Copiar configuración:

```bat
xcopy /e /i /y config release\config
```

Copiar launchers rápidos:

```bat
copy /y TransformMedhor_PRE_v1.cmd release\
copy /y TransformMedhor_DEF_v1.cmd release\
copy /y TransformMedhor_RELPRE_v1.cmd release\
copy /y TransformMedhor_RELDEF_v1.cmd release\
```

Copiar modo avanzado:

```bat
copy /y TransformMedhor_AVANZADO.cmd release\
```

Copiar scripts auxiliares y documentación de usuario:

```bat
copy /y Abrir_configuracion_horaria.cmd release\
copy /y Abrir_filtro_claves.cmd release\
copy /y README_USUARIO.txt release\
```

Antes de crear el ZIP, verificar que en:

```text
release\config\filtro_claves.toml
```

quede:

```toml
habilitado = false
```

Crear ZIP final:

```bat
powershell -NoProfile -Command "Compress-Archive -Path '.\release\*' -DestinationPath '.\release\TransformMedhor_1.4.0_win64.zip' -Force"
```

Artefacto final:

```text
release\TransformMedhor_1.4.0_win64.zip
```

El ZIP se publica como artefacto en GitHub Releases. No debe versionarse dentro del repositorio.

---

## 15. Validación operativa

### 15.1 Validación base sin filtro

Antes de distribuir un release oficial, verificar que:

```toml
habilitado = false
```

en:

```text
config\filtro_claves.toml
```

Ejecutar:

```bat
TransformMedhor_PRE_v1.cmd "MEDHOR_SUR_2601.csv"
TransformMedhor_DEF_v1.cmd "MEDHOR_SUR_2601.csv"
TransformMedhor_RELPRE_v1.cmd "MEDHOR_SUR_2601.csv"
TransformMedhor_RELDEF_v1.cmd "MEDHOR_SUR_2601.csv"
```

Validar:

| Launcher                        | Valor esperado en `clasificacion` | Valor esperado en `version` |
| ------------------------------- | --------------------------------: | --------------------------: |
| `TransformMedhor_PRE_v1.cmd`    |                               `1` |                         `1` |
| `TransformMedhor_DEF_v1.cmd`    |                               `2` |                         `1` |
| `TransformMedhor_RELPRE_v1.cmd` |                               `3` |                         `1` |
| `TransformMedhor_RELDEF_v1.cmd` |                               `4` |                         `1` |

### 15.2 Validación de versión de cálculo por segundo argumento

Ejecutar:

```bat
TransformMedhor_RELPRE_v1.cmd "MEDHOR_SUR_2601.csv" 2
```

Validar:

| Campo           | Valor esperado |
| --------------- | -------------: |
| `clasificacion` |            `3` |
| `version`       |            `2` |

### 15.3 Validación de versión de cálculo por nombre del launcher

Crear una copia temporal:

```text
TransformMedhor_RELPRE_v2.cmd
```

Ejecutar con arrastrar y soltar o por CMD:

```bat
TransformMedhor_RELPRE_v2.cmd "MEDHOR_SUR_2601.csv"
```

Validar:

| Campo           | Valor esperado |
| --------------- | -------------: |
| `clasificacion` |            `3` |
| `version`       |            `2` |

Luego eliminar el launcher temporal `_v2` si no forma parte del paquete oficial.

### 15.4 Validación de modo avanzado

Ejecutar:

```bat
TransformMedhor_AVANZADO.cmd
```

Validar al menos:

| Caso                 | Resultado esperado                            |
| -------------------- | --------------------------------------------- |
| PRE v1               | `clasificacion = 1`, `version = 1`            |
| RELPRE v2            | `clasificacion = 3`, `version = 2`            |
| Procesar todo        | ignora filtro de claves solo en esa ejecución |
| Usar filtro actual   | aplica `config\filtro_claves.toml`            |
| Editar filtro y usar | abre TOML, luego ejecuta con filtro           |

### 15.5 Validación con filtro

Editar:

```text
config\filtro_claves.toml
```

Ejemplo:

```toml
habilitado = true
modo = "include"
estricto = true

claves = [
  "NETEO_CHCABUCO_023_ET6Dx",
  "NETEO_ELECDA_CAL_023Dx",
  "NETEO_LANEGRA_023_E7Dx",
]
```

Ejecutar:

```bat
TransformMedhor_RELPRE_v1.cmd "MEDHOR_SUR_2601.csv"
```

Validar que la salida contenga únicamente las claves configuradas.

Después de la prueba, volver a dejar:

```toml
habilitado = false
```

### 15.6 Validaciones negativas

Verificar que fallen correctamente:

```bat
TransformMedhor_RELPRE_v1.cmd "MEDHOR_SUR_2601.csv" 0
TransformMedhor_RELPRE_v1.cmd "MEDHOR_SUR_2601.csv" -1
TransformMedhor_RELPRE_v1.cmd "MEDHOR_SUR_2601.csv" abc
TransformMedhor_RELPRE_v1.cmd "MEDHOR_SUR_2601.csv" 1000
```

### 15.7 Validaciones físicas del archivo

Verificar en la salida:

| Propiedad        | Valor esperado                     |
| ---------------- | ---------------------------------- |
| Separador        | `;`                                |
| Saltos de línea  | CRLF                               |
| Encoding         | UTF-8                              |
| Medidas          | 6 decimales                        |
| Encabezado       | Sí                                 |
| No sobrescritura | Si existe salida, genera timestamp |

---

## 16. Flujo Git recomendado

Modelo recomendado:

```text
main       -> rama estable, solo versiones publicadas
dev        -> integración de mejoras
feat/*     -> nuevas funcionalidades
fix/*      -> correcciones específicas
release/*  -> preparación de versiones, si el proyecto crece
```

Crear rama de mejora desde `dev`:

```bat
git switch dev
git pull
git switch -c feat/nombre-de-la-mejora
```

Para esta versión:

```bat
git switch dev
git pull
git switch -c feat/calc-version-v14
```

Subir rama:

```bat
git push -u origin feat/calc-version-v14
```

Registrar cambios:

```bat
git status
python tools\check_git_clean.py
git add .
git commit -m "feat: agregar versión de cálculo configurable"
```

Subir cambios:

```bat
git push
```

Integrar mediante Pull Request hacia `dev`.

Para publicar versión estable, abrir Pull Request desde `dev` hacia `main`, validar y mergear.

Luego crear tag anotado desde `main`:

```bat
git switch main
git pull
git tag -a v1.4.0 -m "Release v1.4.0 - versión de cálculo configurable"
git push origin main
git push origin v1.4.0
```

---

## 17. Buenas prácticas de versionamiento

TransformMedhor usa versionamiento semántico:

```text
MAJOR.MINOR.PATCH
```

Criterio recomendado:

| Tipo    | Cuándo usar                                               |
| ------- | --------------------------------------------------------- |
| `PATCH` | Correcciones internas sin cambiar comportamiento esperado |
| `MINOR` | Nuevas funcionalidades compatibles hacia atrás            |
| `MAJOR` | Cambios incompatibles o cambio estructural relevante      |

Ejemplos:

| Versión | Motivo                                                       |
| ------- | ------------------------------------------------------------ |
| `1.3.1` | Corrección menor de logging o validación                     |
| `1.4.0` | Nueva versión de cálculo configurable y modo avanzado        |
| `2.0.0` | Cambio relevante en formato de entrada/salida o arquitectura |

Cada versión publicada debe tener:

* commit estable;
* tag anotado;
* entrada en `CHANGELOG.md`;
* ZIP portable adjunto en GitHub Releases;
* `README_USUARIO.txt` actualizado si cambia la operación del usuario final.

---

## 18. Archivos que no deben subirse

No versionar archivos generados, temporales, productivos o sensibles.

No subir:

```text
.venv/
dist/
release/
__pycache__/
*.log
*.tmp
*.zip
*.exe
*.dll
*.pyd
MEDHOR_*.csv
Medidas_Distribuidoras_*.csv
```

Especialmente, no subir:

* archivos MEDHOR reales;
* salidas generadas;
* logs con rutas internas;
* configuraciones temporales con claves operativas activadas;
* ZIPs de release dentro del repositorio;
* ejecutables generados por PyInstaller;
* launchers temporales `_v2`, `_v3`, etc., creados solo para pruebas.

Los ZIPs deben publicarse como artefactos en **GitHub Releases**, no como archivos dentro del código fuente.

---

## 19. Mantenimiento

Antes de cerrar una nueva versión:

1. Revisar que `src\transform_medhor.py` no tenga código temporal.
2. Revisar que `config\filtro_claves.toml` esté en modo seguro.
3. Revisar que `README_USUARIO.txt` esté alineado con la funcionalidad real.
4. Revisar que `README.md` y `CHANGELOG.md` estén actualizados.
5. Revisar que `build\version_info.txt` refleje la versión publicada.
6. Ejecutar prueba sin filtro.
7. Ejecutar prueba con filtro.
8. Ejecutar prueba de versión de cálculo distinta de `1`.
9. Ejecutar prueba de `TransformMedhor_AVANZADO.cmd`.
10. Verificar CRLF en la salida.
11. Recompilar ejecutable.
12. Crear ZIP.
13. Crear commit.
14. Crear Pull Request.
15. Mergear hacia `dev`.
16. Promover `dev` hacia `main`.
17. Crear tag anotado.
18. Publicar release con artefacto ZIP.

Checklist mínimo de release:

```text
[ ] Código fuente actualizado
[ ] README.md actualizado
[ ] README_USUARIO.txt actualizado
[ ] CHANGELOG.md actualizado
[ ] build\version_info.txt actualizado
[ ] requirements-build.txt revisado
[ ] filtro_claves.toml con habilitado = false
[ ] TransformMedhor_PRE_v1.cmd validado
[ ] TransformMedhor_DEF_v1.cmd validado
[ ] TransformMedhor_RELPRE_v1.cmd validado
[ ] TransformMedhor_RELDEF_v1.cmd validado
[ ] TransformMedhor_AVANZADO.cmd validado
[ ] Prueba version = 1 exitosa
[ ] Prueba version = 2 exitosa
[ ] Prueba de filtro exitosa
[ ] Prueba de ignorar filtro exitosa
[ ] Build PyInstaller exitoso
[ ] ZIP TransformMedhor_1.4.0_win64.zip generado
[ ] ZIP probado fuera de la carpeta del proyecto
[ ] git status limpio
[ ] tag anotado creado
[ ] GitHub Release publicado
```

---

## 20. Notas de seguridad

Este repositorio es interno y privado.

No contiene licencia open source declarada. Salvo instrucción formal distinta, el código y la documentación deben tratarse como material interno de la organización.

Buenas prácticas:

* no subir datos productivos;
* no subir archivos MEDHOR reales;
* no subir salidas generadas;
* no subir logs operativos;
* no subir credenciales;
* no dejar filtros temporales activos en releases oficiales;
* no distribuir el ZIP fuera de los canales autorizados;
* mantener `main` protegido;
* usar Pull Requests para cambios relevantes;
* etiquetar versiones estables con tags anotados;
* publicar ZIPs solo en GitHub Releases;
* mantener `config\filtro_claves.toml` con `habilitado = false` en releases oficiales.

---

## 21. Release actual

```text
v1.4.0
```

Incluye:

* clasificación preliminar;
* clasificación definitiva;
* reliquidación preliminar;
* reliquidación definitiva;
* launchers rápidos oficiales con sufijo `_v1`;
* versión de cálculo configurable;
* soporte de versión por segundo argumento;
* soporte de versión por nombre de launcher `_vN`;
* `TransformMedhor_AVANZADO.cmd`;
* calendario horario externo;
* filtro opcional de claves;
* opción de ignorar filtro de claves en una ejecución avanzada;
* validaciones de registros esperados por calendario operativo;
* salida CSV con separador `;`, encoding UTF-8, CRLF y 6 decimales;
* logs de auditoría y diagnóstico;
* empaquetado portable Windows.

Artefacto distribuible:

```text
TransformMedhor_1.4.0_win64.zip
```
