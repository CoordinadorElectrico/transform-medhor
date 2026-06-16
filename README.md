# TransformMedhor

> Herramienta interna portable para transformar archivos `MEDHOR_ZONA_YYMM.csv` al formato `Medidas_Distribuidoras_ZONA_YYMM{clasificacion}.csv`, con soporte para clasificaciones preliminar, definitiva, reliquidación, calendario horario configurable y filtro opcional de claves.

---

## Estado del proyecto

| Ítem                   | Estado                            |
| ---------------------- | --------------------------------- |
| Versión estable actual | `v1.3.0`                          |
| Plataforma objetivo    | Windows                           |
| Tipo de distribución   | Portable `onedir` con PyInstaller |
| Lenguaje principal     | Python                            |
| Motor de procesamiento | Polars                            |
| Configuración externa  | TOML                              |
| Repositorio            | Privado / interno                 |
| Artefacto distribuible | `TransformMedhor_1.3.0_win64.zip` |

---

## Tabla de contenidos

1. [Resumen](#1-resumen)
2. [Alcance funcional](#2-alcance-funcional)
3. [Clasificaciones soportadas](#3-clasificaciones-soportadas)
4. [Formato de entrada](#4-formato-de-entrada)
5. [Formato de salida](#5-formato-de-salida)
6. [Configuración horaria](#6-configuración-horaria)
7. [Filtro opcional de claves](#7-filtro-opcional-de-claves)
8. [Estructura del repositorio](#8-estructura-del-repositorio)
9. [Estructura del paquete portable](#9-estructura-del-paquete-portable)
10. [Preparación del entorno de desarrollo](#10-preparación-del-entorno-de-desarrollo)
11. [Construcción del ejecutable](#11-construcción-del-ejecutable)
12. [Empaquetado del release](#12-empaquetado-del-release)
13. [Validación operativa](#13-validación-operativa)
14. [Flujo Git recomendado](#14-flujo-git-recomendado)
15. [Buenas prácticas de versionamiento](#15-buenas-prácticas-de-versionamiento)
16. [Archivos que no deben subirse](#16-archivos-que-no-deben-subirse)
17. [Mantenimiento](#17-mantenimiento)
18. [Notas de seguridad](#18-notas-de-seguridad)

---

## 1. Resumen

**TransformMedhor** es una herramienta interna diseñada para transformar archivos mensuales `MEDHOR` al formato requerido por el proceso de medidas de distribuidoras.

La herramienta permite generar archivos de salida para cuatro escenarios operativos:

* preliminar;
* definitivo;
* reliquidación preliminar;
* reliquidación definitiva.

Además, incorpora dos configuraciones externas:

1. `config\calendario_horario.toml`, para definir días operativos especiales asociados a cambios de hora;
2. `config\filtro_claves.toml`, para transformar opcionalmente solo un subconjunto de claves.

El objetivo principal es mantener un proceso **portable, reproducible, auditable y seguro**, sin requerir instalación de Python ni librerías adicionales en el equipo del usuario final.

---

## 2. Alcance funcional

TransformMedhor realiza las siguientes acciones:

* Lee archivos `MEDHOR_ZONA_YYMM.csv`.
* Valida el nombre del archivo de entrada.
* Calcula campos horarios mensuales y diarios.
* Aplica reglas especiales de cambio horario cuando corresponda.
* Genera la estructura de salida `Medidas_Distribuidoras`.
* Asigna la clasificación correspondiente según el `.cmd` utilizado.
* Permite filtrar por claves específicas mediante configuración TOML.
* Escribe la salida con separador `;`.
* Fuerza saltos de línea `CRLF`, requeridos por plataformas Windows o cargadores legados.
* Escribe medidas numéricas con 6 decimales.
* Genera logs de auditoría y diagnóstico.
* Evita sobrescribir salidas existentes mediante timestamp automático.
* Puede empaquetarse como aplicación portable Windows.

---

## 3. Clasificaciones soportadas

La clasificación se controla mediante el archivo `.cmd` ejecutado.

| Caso operativo           | Script                       | Parámetro interno | Valor en columna `clasificacion` |
| ------------------------ | ---------------------------- | ----------------: | -------------------------------: |
| Preliminar               | `TransformMedhor_PRE.cmd`    |             `pre` |                              `1` |
| Definitivo               | `TransformMedhor_DEF.cmd`    |             `def` |                              `2` |
| Reliquidación preliminar | `TransformMedhor_RELPRE.cmd` |          `relpre` |                              `3` |
| Reliquidación definitiva | `TransformMedhor_RELDEF.cmd` |          `reldef` |                              `4` |

La columna `version` se genera actualmente con valor:

```text
1
```

---

## 4. Formato de entrada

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

## 5. Formato de salida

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
| `clasificacion`  | Depende del `.cmd` ejecutado                    |
| `version`        | `1`                                             |

Características físicas del CSV generado:

| Propiedad            | Valor |
| -------------------- | ----- |
| Separador            | `;`   |
| Encoding             | UTF-8 |
| Saltos de línea      | CRLF  |
| Encabezado           | Sí    |
| Decimales en medidas | 6     |

---

## 6. Configuración horaria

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

---

## 7. Filtro opcional de claves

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

Recomendación para releases:

```toml
habilitado = false
```

No dejar claves operativas activas en el paquete oficial, salvo que el release esté destinado explícitamente a una prueba controlada.

---

## 8. Estructura del repositorio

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
├── TransformMedhor_PRE.cmd
├── TransformMedhor_DEF.cmd
├── TransformMedhor_RELPRE.cmd
├── TransformMedhor_RELDEF.cmd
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

---

## 9. Estructura del paquete portable

El paquete final distribuible debe tener esta estructura:

```text
TransformMedhor_1.3.0_win64/
│
├── TransformMedhor_PRE.cmd
├── TransformMedhor_DEF.cmd
├── TransformMedhor_RELPRE.cmd
├── TransformMedhor_RELDEF.cmd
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

## 10. Preparación del entorno de desarrollo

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

Instalar dependencias, si corresponde:

```bat
pip install -r requirements-build.txt
```

Actualizar `requirements-build.txt` después de cambios relevantes de dependencias:

```bat
pip freeze > requirements-build.txt
```

---

## 11. Construcción del ejecutable

Desde CMD, en la raíz del proyecto:

```bat
cd /d C:\Trabajo\TransformMedhor
.\.venv\Scripts\activate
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

## 12. Empaquetado del release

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

Copiar scripts de ejecución:

```bat
copy /y TransformMedhor_PRE.cmd release\
copy /y TransformMedhor_DEF.cmd release\
copy /y TransformMedhor_RELPRE.cmd release\
copy /y TransformMedhor_RELDEF.cmd release\
```

Copiar scripts auxiliares y documentación de usuario:

```bat
copy /y Abrir_configuracion_horaria.cmd release\
copy /y Abrir_filtro_claves.cmd release\
copy /y README_USUARIO.txt release\
```

Crear ZIP final:

```bat
powershell -NoProfile -Command "Compress-Archive -Path '.\release\*' -DestinationPath '.\release\TransformMedhor_1.3.0_win64.zip' -Force"
```

Artefacto final:

```text
release\TransformMedhor_1.3.0_win64.zip
```

---

## 13. Validación operativa

### 13.1 Validación sin filtro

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
TransformMedhor_PRE.cmd "MEDHOR_SUR_2601.csv"
TransformMedhor_DEF.cmd "MEDHOR_SUR_2601.csv"
TransformMedhor_RELPRE.cmd "MEDHOR_SUR_2601.csv"
TransformMedhor_RELDEF.cmd "MEDHOR_SUR_2601.csv"
```

Validar:

| Script                       | Valor esperado en columna `clasificacion` |
| ---------------------------- | ----------------------------------------: |
| `TransformMedhor_PRE.cmd`    |                                       `1` |
| `TransformMedhor_DEF.cmd`    |                                       `2` |
| `TransformMedhor_RELPRE.cmd` |                                       `3` |
| `TransformMedhor_RELDEF.cmd` |                                       `4` |

### 13.2 Validación con filtro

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
TransformMedhor_RELPRE.cmd "MEDHOR_SUR_2601.csv"
```

Validar que la salida contenga únicamente las claves configuradas.

Después de la prueba, volver a dejar:

```toml
habilitado = false
```

### 13.3 Validaciones físicas del archivo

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

## 14. Flujo Git recomendado

Modelo recomendado:

```text
main       -> rama estable, solo versiones publicadas
develop    -> integración de mejoras
feature/*  -> nuevas funcionalidades
fix/*      -> correcciones específicas
release/*  -> preparación de versiones, si el proyecto crece
```

Crear rama de mejora desde `develop`:

```bat
git switch develop
git pull
git switch -c feature/nombre-de-la-mejora
```

Registrar cambios:

```bat
git status
git add .
git commit -m "feat: describe mejora"
```

Subir rama:

```bat
git push -u origin feature/nombre-de-la-mejora
```

Cuando corresponda, integrar mediante Pull Request hacia `develop`.

Para publicar una versión estable:

```bat
git switch main
git merge develop
git tag -a v1.3.0 -m "Release v1.3.0 - TransformMedhor portable Windows"
git push origin main
git push origin v1.3.0
```

---

## 15. Buenas prácticas de versionamiento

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
| `1.4.0` | Nueva opción compatible, nuevo reporte, nueva configuración  |
| `2.0.0` | Cambio relevante en formato de entrada/salida o arquitectura |

Cada versión publicada debe tener:

* commit estable;
* tag anotado;
* entrada en `CHANGELOG.md`;
* ZIP portable adjunto en GitHub Releases;
* `README_USUARIO.txt` actualizado si cambia la operación del usuario final.

---

## 16. Archivos que no deben subirse

No versionar archivos generados, temporales, productivos o sensibles.

No subir:

```text
.venv/
dist/
release/
__pycache__/
*.log
*.zip
*.exe
*.dll
MEDHOR_*.csv
Medidas_Distribuidoras_*.csv
```

Especialmente, no subir:

* archivos MEDHOR reales;
* salidas generadas;
* logs con rutas internas;
* configuraciones temporales con claves operativas activadas;
* ZIPs de release dentro del repositorio;
* ejecutables generados por PyInstaller.

Los ZIPs deben publicarse como artefactos en **GitHub Releases**, no como archivos dentro del código fuente.

---

## 17. Mantenimiento

Antes de cerrar una nueva versión:

1. Revisar que `src\transform_medhor.py` no tenga código temporal.
2. Revisar que `config\filtro_claves.toml` esté en modo seguro.
3. Revisar que `README_USUARIO.txt` esté alineado con la funcionalidad real.
4. Revisar que `README.md` y `CHANGELOG.md` estén actualizados.
5. Ejecutar prueba sin filtro.
6. Ejecutar prueba con filtro.
7. Verificar CRLF en la salida.
8. Recompilar ejecutable.
9. Crear ZIP.
10. Crear commit.
11. Crear tag.
12. Publicar release con artefacto ZIP.

Checklist mínimo de release:

```text
[ ] Código fuente actualizado
[ ] README.md actualizado
[ ] README_USUARIO.txt actualizado
[ ] CHANGELOG.md actualizado
[ ] requirements-build.txt actualizado
[ ] filtro_claves.toml con habilitado = false
[ ] Build PyInstaller exitoso
[ ] ZIP generado
[ ] Prueba PRE exitosa
[ ] Prueba DEF exitosa
[ ] Prueba RELPRE exitosa
[ ] Prueba RELDEF exitosa
[ ] Prueba de filtro exitosa
[ ] git status limpio
[ ] tag anotado creado
[ ] GitHub Release publicado
```

---

## 18. Notas de seguridad

Este repositorio es interno y privado.

No contiene licencia open source declarada. Salvo instrucción formal distinta, el código y la documentación deben tratarse como material interno de la organización.

Buenas prácticas:

* No subir datos productivos.
* No subir archivos MEDHOR reales.
* No subir salidas generadas.
* No subir logs operativos.
* No subir credenciales.
* No dejar filtros temporales activos en releases oficiales.
* No distribuir el ZIP fuera de los canales autorizados.
* Mantener `main` protegido.
* Usar Pull Requests para cambios relevantes.
* Etiquetar versiones estables con tags anotados.

---

## Release actual

```text
v1.3.0
```

Incluye:

* clasificación preliminar;
* clasificación definitiva;
* reliquidación preliminar;
* reliquidación definitiva;
* calendario horario externo;
* filtro opcional de claves;
* validaciones de registros esperados por calendario operativo;
* salida CSV con CRLF;
* empaquetado portable Windows.
