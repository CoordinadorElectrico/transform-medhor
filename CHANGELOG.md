# Changelog

Registro de cambios de TransformMedhor.

Este proyecto usa versionamiento semántico:

```text
MAJOR.MINOR.PATCH
```

Criterio general:

* `PATCH`: correcciones internas sin cambiar el comportamiento esperado.
* `MINOR`: nuevas funcionalidades compatibles hacia atrás.
* `MAJOR`: cambios incompatibles o cambios estructurales relevantes.

---

## [1.4.0] - 2026-06-23

### Added

* Se incorpora el concepto formal de **versión de cálculo**, correspondiente al valor escrito en la columna final `version` del CSV generado.
* Se agrega el argumento canónico `--calc-version N` en el ejecutable.
* Se mantiene rango validado para versión de cálculo entre `1` y `999`.
* Se permite generar archivos con `version = 1`, `version = 2`, `version = 3`, etc., sin cambiar el layout del CSV.
* Se incorporan launchers rápidos oficiales con sufijo `_v1`:

  * `TransformMedhor_PRE_v1.cmd`
  * `TransformMedhor_DEF_v1.cmd`
  * `TransformMedhor_RELPRE_v1.cmd`
  * `TransformMedhor_RELDEF_v1.cmd`
* Se agrega detección automática de versión de cálculo desde el nombre del launcher mediante sufijo `_vN`.

  * Ejemplo: `TransformMedhor_RELPRE_v2.cmd` genera `version = 2`.
* Se agrega soporte para entregar versión de cálculo como segundo argumento del launcher.

  * Ejemplo: `TransformMedhor_RELPRE_v1.cmd "MEDHOR_SUR_2506.csv" 2`.
* Se define regla de precedencia para versión de cálculo:

  1. segundo argumento explícito del `.cmd`;
  2. sufijo `_vN` del nombre del launcher;
  3. valor por defecto `1`.
* Se agrega `TransformMedhor_AVANZADO.cmd` como launcher interactivo seguro para ejecuciones especiales.
* El modo avanzado permite seleccionar:

  * archivo MEDHOR;
  * clasificación `PRE`, `DEF`, `RELPRE` o `RELDEF`;
  * versión de cálculo;
  * modo de filtro de claves;
  * revisión opcional de calendario horario;
  * confirmación final antes de ejecutar.
* Se agrega opción de ejecución para ignorar el filtro de claves en una corrida puntual:

  * `--ignore-key-filter`
  * alias: `--no-key-filter`
* El modo avanzado puede procesar todo el MEDHOR aunque `config\filtro_claves.toml` exista o haya quedado activado, usando la opción de ignorar filtro en esa ejecución.
* Se agregan validaciones preventivas en los launchers `.cmd`:

  * existencia del ejecutable;
  * existencia de configuración horaria;
  * existencia de configuración de filtro;
  * existencia del archivo MEDHOR;
  * validación básica de extensión `.csv`;
  * validación de formato esperado `MEDHOR_*.csv`;
  * validación de versión de cálculo entre `1` y `999`.

### Changed

* La documentación principal del repositorio (`README.md`) se actualiza a `v1.4.0`.
* La documentación de usuario (`README_USUARIO.txt`) se actualiza para explicar:

  * launchers oficiales `_v1`;
  * diferencia entre versión del software y versión de cálculo;
  * uso de `TransformMedhor_AVANZADO.cmd`;
  * uso de versión por segundo argumento;
  * uso de versión por sufijo `_vN`;
  * regla de precedencia para versión de cálculo;
  * operación segura del filtro de claves;
  * configuración horaria mediante TOML.
* Los logs del ejecutable ahora informan explícitamente:

  * versión del software;
  * clasificación utilizada;
  * valor numérico de clasificación;
  * versión de cálculo;
  * valor escrito en la columna CSV `version`;
  * `chunk_size`;
  * si el filtro de claves fue aplicado o ignorado por parámetro.
* Se mejora la trazabilidad operativa de ejecuciones especiales con versión de cálculo distinta de `1`.
* Se actualiza la estructura documentada del paquete portable para incluir:

  * launchers `_v1`;
  * `TransformMedhor_AVANZADO.cmd`;
  * ZIP final `TransformMedhor_1.4.0_win64.zip`.
* Los launchers rápidos pasan ahora `--calc-version` explícitamente al ejecutable.
* Se mantiene el formato de salida existente:

  * mismas columnas;
  * mismo orden;
  * mismo separador `;`;
  * mismo encoding UTF-8;
  * mismos saltos de línea CRLF;
  * mismas convenciones de nombre de archivo de salida.

### Deprecated

* El argumento `--version` deja de ser el nombre recomendado para documentar o invocar la versión de cálculo.
* `--version` se mantiene como alias compatible para no romper ejecuciones existentes, pero la documentación nueva y los launchers oficiales usan `--calc-version`.

### Compatibility

* No cambia el layout del CSV de salida.
* No cambia el nombre de la columna `version`.
* No cambia el nombre de la columna `clasificacion`.
* No cambia la lógica de clasificación:

  * `pre = 1`
  * `def = 2`
  * `relpre = 3`
  * `reldef = 4`
* No cambia la convención de nombre de salida:

  * `Medidas_Distribuidoras_{ZONA}_{YYMM}pre.csv`
  * `Medidas_Distribuidoras_{ZONA}_{YYMM}def.csv`
  * `Medidas_Distribuidoras_{ZONA}_{YYMM}relpre.csv`
  * `Medidas_Distribuidoras_{ZONA}_{YYMM}reldef.csv`
* No cambia la configuración horaria externa:

  * `config\calendario_horario.toml`
* No cambia la configuración de filtro de claves:

  * `config\filtro_claves.toml`
* El valor por defecto de la columna `version` sigue siendo `1`.

### Operational Notes

* Los launchers oficiales del paquete portable para uso normal son:

  * `TransformMedhor_PRE_v1.cmd`
  * `TransformMedhor_DEF_v1.cmd`
  * `TransformMedhor_RELPRE_v1.cmd`
  * `TransformMedhor_RELDEF_v1.cmd`
* Para uso normal, se recomienda mantener `version = 1`.
* Para versiones especiales de cálculo, se recomienda usar:

  * `TransformMedhor_AVANZADO.cmd`; o
  * segundo argumento del launcher; o
  * copia renombrada del launcher con sufijo `_v2`, `_v3`, etc.
* `config\filtro_claves.toml` debe quedar con `habilitado = false` en releases oficiales.
* No se deben versionar launchers temporales `_v2`, `_v3`, etc., creados solo para pruebas o ejecuciones puntuales.
* No se deben versionar archivos MEDHOR reales, salidas generadas, logs ni ZIPs de release dentro del repositorio.

---

## [1.3.0] - 2026-02-12

### Added

* Soporte para clasificación de reliquidación preliminar (`relpre = 3`).
* Soporte para clasificación de reliquidación definitiva (`reldef = 4`).
* Filtro opcional de claves mediante `config\filtro_claves.toml`.
* Script `Abrir_filtro_claves.cmd`.
* Validación estricta opcional de claves solicitadas.
* Validación de registros esperados por clave según calendario operativo.

### Changed

* Los `.cmd` pasan configuración horaria y filtro de claves al ejecutable.
* Se mantiene salida CSV con CRLF para compatibilidad con la plataforma objetivo.
* Se documenta el uso de `config\filtro_claves.toml`.
* Se documenta la validación de registros esperados según calendario operativo.

### Existing

* Clasificación preliminar (`pre = 1`).
* Clasificación definitiva (`def = 2`).
* Calendario horario configurable mediante `config\calendario_horario.toml`.
* Empaquetado portable Windows con PyInstaller.
* Salida CSV con separador `;`, encoding UTF-8, encabezado y 6 decimales.
* Logs de auditoría y diagnóstico.
