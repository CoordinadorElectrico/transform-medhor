# Changelog

## [1.3.0] - 2026-02-12

### Added

- Soporte para clasificación de reliquidación preliminar (`relpre = 3`).
- Soporte para clasificación de reliquidación definitiva (`reldef = 4`).
- Filtro opcional de claves mediante `config\filtro_claves.toml`.
- Script `Abrir_filtro_claves.cmd`.
- Validación estricta opcional de claves solicitadas.
- Validación de registros esperados por clave según calendario operativo.

### Changed

- Los `.cmd` ahora pasan configuración horaria y filtro de claves al ejecutable.
- Se mantiene salida CSV con CRLF para compatibilidad con la plataforma objetivo.

### Existing

- Clasificación preliminar (`pre = 1`).
- Clasificación definitiva (`def = 2`).
- Calendario horario configurable mediante `config\calendario_horario.toml`.
- Empaquetado portable Windows con PyInstaller.