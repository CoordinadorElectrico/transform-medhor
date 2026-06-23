from __future__ import annotations

import argparse
import calendar
import logging
import re
import shutil
import sys
import time
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal, Optional

import polars as pl
from tqdm import tqdm

# -----------------------------
# Constants / schema
# -----------------------------
APP_VERSION = "1.4.0"

INPUT_RE = re.compile(r"^MEDHOR_(SUR|NORTE)_(\d{4})\.csv$", re.IGNORECASE)

ClassificationMode = Literal["pre", "def", "relpre", "reldef"]

CLASS_CODE: dict[ClassificationMode, int] = {
    "pre": 1,
    "def": 2,
    "relpre": 3,
    "reldef": 4,
}

CLASS_LABEL: dict[ClassificationMode, str] = {
    "pre": "Preliminar",
    "def": "Definitivo",
    "relpre": "Reliquidación preliminar",
    "reldef": "Reliquidación definitiva",
}

VALID_ZONES = {"ALL", "SUR", "NORTE"}
VALID_KEY_FILTER_MODES = {"include"}

CALC_VERSION_MIN = 1
CALC_VERSION_MAX = 999

OUT_HEADER = [
    "hora mensual",
    "hora dia",
    "cuarto de hora",
    "clave",
    "medida 1",
    "medida 2",
    "medida 3",
    "Tipo Cálculo",
    "Periodicidad",
    "año",
    "fecha inicio",
    "fecha fin",
    "clasificacion",
    "version",
]


@dataclass(frozen=True)
class Meta:
    zona: Literal["SUR", "NORTE"]
    yymm: str
    year: int
    month: int
    fecha_inicio: str
    fecha_fin: str


@dataclass(frozen=True)
class CalendarRule:
    enabled: bool
    zone: str
    year: int
    month: int
    day: int
    hora_dia_inicio: int
    hora_dia_fin: int
    description: str
    source: str


@dataclass(frozen=True)
class DaySchedule:
    day: int
    hora_dia_inicio: int
    hora_dia_fin: int
    source_rule: Optional[CalendarRule]

    @property
    def hours_count(self) -> int:
        return self.hora_dia_fin - self.hora_dia_inicio + 1


@dataclass(frozen=True)
class OperationalCalendar:
    days: list[DaySchedule]
    total_hours: int
    expected_quarters_per_key: int


@dataclass(frozen=True)
class KeyFilterConfig:
    enabled: bool
    mode: Literal["include"]
    strict: bool
    keys: tuple[str, ...]
    config_path: Optional[Path]
    ignored_by_cli: bool


# -----------------------------
# Helpers
# -----------------------------
def is_unc_path(p: Path) -> bool:
    s = str(p)
    return s.startswith("\\\\") or s.startswith("//")


def app_base_dir() -> Path:
    # When frozen by PyInstaller, sys.executable points to the .exe.
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def resolve_user_path(raw_path: str) -> Path:
    p = Path(raw_path).expanduser()
    if not p.is_absolute():
        p = (Path.cwd() / p).resolve()
    return p


def setup_logger(log_path: Path) -> logging.Logger:
    logger = logging.getLogger("TransformMedhor")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    fmt = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s", "%Y-%m-%d %H:%M:%S")

    sh = logging.StreamHandler(stream=sys.stdout)
    sh.setFormatter(fmt)
    logger.addHandler(sh)

    fh = logging.FileHandler(log_path, encoding="utf-8")
    fh.setFormatter(fmt)
    logger.addHandler(fh)

    return logger


def validate_calc_version(value: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError("La versión de cálculo debe ser un número entero.")

    if not (CALC_VERSION_MIN <= value <= CALC_VERSION_MAX):
        raise ValueError(
            f"Versión de cálculo inválida: {value}. "
            f"Debe estar entre {CALC_VERSION_MIN} y {CALC_VERSION_MAX}."
        )

    return value


def parse_calc_version_arg(value: str) -> int:
    try:
        parsed = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(
            f"Versión de cálculo inválida: {value!r}. Debe ser un entero entre "
            f"{CALC_VERSION_MIN} y {CALC_VERSION_MAX}."
        ) from exc

    try:
        return validate_calc_version(parsed)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(str(exc)) from exc


def parse_positive_int_arg(value: str) -> int:
    try:
        parsed = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"Valor entero inválido: {value!r}.") from exc

    if parsed <= 0:
        raise argparse.ArgumentTypeError(f"Valor inválido: {parsed}. Debe ser mayor que 0.")

    return parsed


def parse_meta_from_filename(input_path: Path) -> Meta:
    m = INPUT_RE.match(input_path.name)
    if not m:
        raise ValueError(
            f"Nombre inválido: {input_path.name}\n"
            "Esperado: MEDHOR_(SUR|NORTE)_YYMM.csv (ej: MEDHOR_SUR_2601.csv)"
        )

    zona = m.group(1).upper()
    yymm = m.group(2)
    yy = int(yymm[:2])
    mm = int(yymm[2:])

    if not (1 <= mm <= 12):
        raise ValueError(f"Mes inválido en nombre de archivo: {input_path.name}")

    year = 2000 + yy
    last_day = calendar.monthrange(year, mm)[1]
    fecha_inicio = f"01/{mm:02d}/{year}"
    fecha_fin = f"{last_day:02d}/{mm:02d}/{year}"

    return Meta(zona=zona, yymm=yymm, year=year, month=mm, fecha_inicio=fecha_inicio, fecha_fin=fecha_fin)


def default_output_path(input_path: Path, meta: Meta, clasificacion: ClassificationMode) -> Path:
    return input_path.with_name(f"Medidas_Distribuidoras_{meta.zona}_{meta.yymm}{clasificacion}.csv")


def ts_suffix() -> str:
    return time.strftime("%Y%m%d_%H%M%S")


def ensure_unique_output_path(output_path: Path, logger: logging.Logger) -> Path:
    """Never overwrite: if exists, append timestamp."""
    if not output_path.exists():
        return output_path

    new_path = output_path.with_name(f"{output_path.stem}_{ts_suffix()}{output_path.suffix}")
    logger.warning(f"Salida ya existe. Se generará una nueva: {new_path}")
    return new_path


def disk_space_precheck(input_path: Path, output_path: Path, logger: logging.Logger) -> None:
    """
    Conservative precheck:
      required = max(3GB, 3x input_size)
    If output dir is UNC, warn and continue.
    """
    out_dir = output_path.parent

    if is_unc_path(out_dir):
        logger.warning("Salida en ruta UNC (red). No se valida espacio libre. Puede ser más lento.")
        return

    in_size = input_path.stat().st_size
    required = max(3 * 1024**3, in_size * 3)

    try:
        free = shutil.disk_usage(str(out_dir)).free
        logger.info(f"Entrada bytes : {in_size:,}".replace(",", "."))
        logger.info(f"Libre bytes   : {free:,}".replace(",", "."))
        logger.info(f"Requerido est.: {required:,}".replace(",", "."))
        if free < required:
            raise RuntimeError(
                "Espacio libre estimado insuficiente. "
                "Recomendación: ejecuta en disco local con más espacio, "
                "copiando el MEDHOR a local y luego copiando el resultado."
            )
    except Exception as e:
        logger.warning(f"No se pudo validar espacio libre (continuando). Detalle: {e}")


def count_rows_fast(path: Path, buf_size: int = 8 * 1024 * 1024) -> int:
    """
    Counts rows by counting '\n' in binary.
    Adjusts if file doesn't end with newline.
    """
    total = 0
    last_byte = b""

    with path.open("rb") as f:
        while True:
            b = f.read(buf_size)
            if not b:
                break
            total += b.count(b"\n")
            last_byte = b[-1:]

    if path.stat().st_size == 0:
        return 0

    if last_byte != b"\n":
        total += 1

    return total


def _require_bool(value: Any, field: str, idx: int | str) -> bool:
    if not isinstance(value, bool):
        raise ValueError(f"{idx}: campo '{field}' debe ser booleano true/false.")
    return value


def _require_int(value: Any, field: str, idx: int | str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{idx}: campo '{field}' debe ser entero.")
    return value


def _require_str(value: Any, field: str, idx: int | str) -> str:
    if not isinstance(value, str):
        raise ValueError(f"{idx}: campo '{field}' debe ser texto.")
    return value


# -----------------------------
# Calendar configuration
# -----------------------------
def resolve_calendar_config_path(raw_path: Optional[str]) -> Optional[Path]:
    """
    Resolves calendar config path.

    If user provided --calendar-config, it must exist.
    If not provided, tries conventional locations:
      1) current working directory / config / calendario_horario.toml
      2) parent of executable / config / calendario_horario.toml
      3) executable folder / config / calendario_horario.toml

    If none exists, returns None and all days are treated as normal 1..24.
    """
    if raw_path:
        p = resolve_user_path(raw_path)
        if not p.exists():
            raise FileNotFoundError(f"No existe el archivo de configuración horaria: {p}")
        return p

    candidates = [
        Path.cwd() / "config" / "calendario_horario.toml",
        app_base_dir().parent / "config" / "calendario_horario.toml",
        app_base_dir() / "config" / "calendario_horario.toml",
    ]

    for p in candidates:
        if p.exists():
            return p.resolve()

    return None


def load_calendar_rules(config_path: Optional[Path], logger: logging.Logger) -> list[CalendarRule]:
    if config_path is None:
        logger.info("Calendario horario: no se encontró configuración externa; se usarán días normales 1..24.")
        return []

    logger.info(f"Calendario horario: {config_path}")

    with config_path.open("rb") as f:
        data = tomllib.load(f)

    raw_rules = data.get("reglas", [])
    if raw_rules is None:
        raw_rules = []

    if not isinstance(raw_rules, list):
        raise ValueError("Configuración horaria inválida: 'reglas' debe ser una lista TOML [[reglas]].")

    rules: list[CalendarRule] = []

    for idx, raw in enumerate(raw_rules, start=1):
        label = f"Regla horaria #{idx}"

        if not isinstance(raw, dict):
            raise ValueError(f"{label}: debe ser una tabla TOML.")

        enabled = _require_bool(raw.get("habilitado", True), "habilitado", label)
        zone = _require_str(raw.get("zona"), "zona", label).upper()
        year = _require_int(raw.get("anio"), "anio", label)
        month = _require_int(raw.get("mes"), "mes", label)
        day = _require_int(raw.get("dia"), "dia", label)
        start = _require_int(raw.get("hora_dia_inicio"), "hora_dia_inicio", label)
        end = _require_int(raw.get("hora_dia_fin"), "hora_dia_fin", label)
        description = str(raw.get("descripcion", "")).strip()
        source = str(raw.get("fuente", "")).strip()

        if zone not in VALID_ZONES:
            raise ValueError(f"{label}: zona inválida '{zone}'. Debe ser ALL, SUR o NORTE.")

        if not (1 <= month <= 12):
            raise ValueError(f"{label}: mes inválido {month}.")

        max_day = calendar.monthrange(year, month)[1]
        if not (1 <= day <= max_day):
            raise ValueError(f"{label}: día inválido {day} para {year}-{month:02d}.")

        if not (1 <= start <= 25):
            raise ValueError(f"{label}: hora_dia_inicio inválida {start}. Debe estar entre 1 y 25.")

        if not (1 <= end <= 25):
            raise ValueError(f"{label}: hora_dia_fin inválida {end}. Debe estar entre 1 y 25.")

        if start > end:
            raise ValueError(f"{label}: hora_dia_inicio no puede ser mayor que hora_dia_fin.")

        hours_count = end - start + 1
        if hours_count not in (23, 24, 25):
            raise ValueError(
                f"{label}: rango horario {start}..{end} produce {hours_count} horas. "
                "Solo se permiten días de 23, 24 o 25 horas."
            )

        rules.append(
            CalendarRule(
                enabled=enabled,
                zone=zone,
                year=year,
                month=month,
                day=day,
                hora_dia_inicio=start,
                hora_dia_fin=end,
                description=description,
                source=source,
            )
        )

    # Duplicate active rule validation
    seen: set[tuple[int, int, int, str]] = set()
    for r in rules:
        if not r.enabled:
            continue

        key = (r.year, r.month, r.day, r.zone)
        if key in seen:
            raise ValueError(
                f"Configuración horaria inválida: regla activa duplicada para "
                f"{r.year}-{r.month:02d}-{r.day:02d}, zona={r.zone}."
            )
        seen.add(key)

    logger.info(f"Reglas horarias cargadas: {len(rules)}")
    return rules


def find_applicable_rule(rules: list[CalendarRule], meta: Meta, day: int) -> Optional[CalendarRule]:
    """
    Rule precedence:
      1) Exact zone rule (SUR/NORTE)
      2) ALL rule
      3) None (normal 1..24)
    """
    exact: list[CalendarRule] = []
    all_zone: list[CalendarRule] = []

    for r in rules:
        if not r.enabled:
            continue
        if r.year != meta.year or r.month != meta.month or r.day != day:
            continue

        if r.zone == meta.zona:
            exact.append(r)
        elif r.zone == "ALL":
            all_zone.append(r)

    if len(exact) > 1:
        raise ValueError(f"Más de una regla exacta para {meta.year}-{meta.month:02d}-{day:02d}, zona={meta.zona}.")

    if len(all_zone) > 1:
        raise ValueError(f"Más de una regla ALL para {meta.year}-{meta.month:02d}-{day:02d}.")

    if exact:
        return exact[0]
    if all_zone:
        return all_zone[0]
    return None


def build_operational_calendar(
    meta: Meta,
    rules: list[CalendarRule],
    logger: logging.Logger,
) -> OperationalCalendar:
    last_day = calendar.monthrange(meta.year, meta.month)[1]
    days: list[DaySchedule] = []

    for day in range(1, last_day + 1):
        rule = find_applicable_rule(rules, meta, day)

        if rule is None:
            schedule = DaySchedule(day=day, hora_dia_inicio=1, hora_dia_fin=24, source_rule=None)
        else:
            schedule = DaySchedule(
                day=day,
                hora_dia_inicio=rule.hora_dia_inicio,
                hora_dia_fin=rule.hora_dia_fin,
                source_rule=rule,
            )

        days.append(schedule)

    total_hours = sum(d.hours_count for d in days)
    expected_quarters = total_hours * 4

    logger.info(f"Horas operativas del mes: {total_hours}")
    logger.info(f"Cuartos de hora esperados por clave: {expected_quarters}")

    for d in days:
        if d.source_rule is not None:
            r = d.source_rule
            logger.info(
                "Regla horaria aplicada: "
                f"{meta.year}-{meta.month:02d}-{d.day:02d} | "
                f"zona_regla={r.zone} | archivo_zona={meta.zona} | "
                f"hora_dia={d.hora_dia_inicio}..{d.hora_dia_fin} | "
                f"descripcion={r.description}"
            )

    return OperationalCalendar(days=days, total_hours=total_hours, expected_quarters_per_key=expected_quarters)


def build_hora_dia_expr(calendar_op: OperationalCalendar) -> pl.Expr:
    """
    Builds a vectorized expression for 'hora dia' from 'hora mensual'.

    It avoids joins and keeps the original row order.
    """
    hm = pl.col("hora mensual")
    cursor = 1
    expr = None

    for d in calendar_op.days:
        start_hm = cursor
        end_hm = cursor + d.hours_count - 1

        cond = (hm >= start_hm) & (hm <= end_hm)
        value = (hm - start_hm + d.hora_dia_inicio).cast(pl.Int16)

        if expr is None:
            expr = pl.when(cond).then(value)
        else:
            expr = expr.when(cond).then(value)

        cursor = end_hm + 1

    if expr is None:
        raise ValueError("Calendario operativo vacío; no se puede calcular hora dia.")

    return expr.otherwise(None).cast(pl.Int16).alias("hora dia")


# -----------------------------
# Key filter configuration
# -----------------------------
def resolve_keys_config_path(raw_path: Optional[str]) -> Optional[Path]:
    """
    Resolves optional key-filter config path.

    If user provided --keys-config, it must exist.
    If not provided, tries conventional locations:
      1) current working directory / config / filtro_claves.toml
      2) parent of executable / config / filtro_claves.toml
      3) executable folder / config / filtro_claves.toml

    If none exists, returns None and filter is disabled.
    """
    if raw_path:
        p = resolve_user_path(raw_path)
        if not p.exists():
            raise FileNotFoundError(f"No existe el archivo de filtro de claves: {p}")
        return p

    candidates = [
        Path.cwd() / "config" / "filtro_claves.toml",
        app_base_dir().parent / "config" / "filtro_claves.toml",
        app_base_dir() / "config" / "filtro_claves.toml",
    ]

    for p in candidates:
        if p.exists():
            return p.resolve()

    return None


def resolve_keys_config_path_for_ignore(raw_path: Optional[str], logger: logging.Logger) -> Optional[Path]:
    """
    Best-effort key-filter path resolution for --ignore-key-filter / --no-key-filter.

    Unlike resolve_keys_config_path(), this never fails if the file does not exist,
    because the user explicitly requested that the key filter must not be applied.
    """
    if raw_path:
        p = resolve_user_path(raw_path)
        if p.exists():
            return p.resolve()

        logger.warning(
            "Filtro de claves ignorado por parámetro. "
            f"No se exige existencia del archivo indicado en --keys-config: {p}"
        )
        return None

    return resolve_keys_config_path(None)


def load_key_filter_config(
    config_path: Optional[Path],
    logger: logging.Logger,
    *,
    ignore_key_filter: bool = False,
) -> KeyFilterConfig:
    if ignore_key_filter:
        if config_path is None:
            logger.info("Filtro de claves: ignorado por parámetro; se transformarán todas las claves.")
        else:
            logger.info(
                "Filtro de claves: configuración detectada pero ignorada por parámetro; "
                f"se transformarán todas las claves. config={config_path}"
            )

        return KeyFilterConfig(
            enabled=False,
            mode="include",
            strict=True,
            keys=tuple(),
            config_path=config_path,
            ignored_by_cli=True,
        )

    if config_path is None:
        logger.info("Filtro de claves: no se encontró configuración externa; se transformarán todas las claves.")
        return KeyFilterConfig(
            enabled=False,
            mode="include",
            strict=True,
            keys=tuple(),
            config_path=None,
            ignored_by_cli=False,
        )

    logger.info(f"Filtro de claves: {config_path}")

    with config_path.open("rb") as f:
        data = tomllib.load(f)

    enabled = _require_bool(data.get("habilitado", False), "habilitado", "Filtro de claves")
    mode = _require_str(data.get("modo", "include"), "modo", "Filtro de claves").lower().strip()
    strict = _require_bool(data.get("estricto", True), "estricto", "Filtro de claves")

    if mode not in VALID_KEY_FILTER_MODES:
        raise ValueError("Filtro de claves: 'modo' inválido. Actualmente solo se permite modo = \"include\".")

    raw_keys = data.get("claves", [])
    if raw_keys is None:
        raw_keys = []

    if not isinstance(raw_keys, list):
        raise ValueError("Filtro de claves: 'claves' debe ser una lista TOML.")

    keys: list[str] = []
    seen: set[str] = set()

    for i, raw_key in enumerate(raw_keys, start=1):
        if not isinstance(raw_key, str):
            raise ValueError(f"Filtro de claves: elemento #{i} de 'claves' debe ser texto.")

        key = raw_key.strip()
        if not key:
            raise ValueError(f"Filtro de claves: elemento #{i} de 'claves' está vacío.")

        if key in seen:
            logger.warning(f"Filtro de claves: clave duplicada ignorada: {key}")
            continue

        keys.append(key)
        seen.add(key)

    if enabled and not keys:
        raise ValueError(
            "Filtro de claves activado, pero la lista 'claves' está vacía. "
            "Agrega al menos una clave o cambia habilitado = false."
        )

    if enabled:
        logger.info(f"Filtro de claves activado: modo={mode}, estricto={strict}, claves_solicitadas={len(keys)}")
        for key in keys:
            logger.info(f"Clave solicitada: {key}")
    else:
        logger.info("Filtro de claves desactivado: se transformará todo el MEDHOR.")

    return KeyFilterConfig(
        enabled=enabled,
        mode="include",
        strict=strict,
        keys=tuple(keys),
        config_path=config_path,
        ignored_by_cli=False,
    )


# -----------------------------
# Input scan / validation
# -----------------------------
def build_input_scan(input_path: Path) -> pl.LazyFrame:
    return pl.scan_csv(
        input_path,
        has_header=False,
        separator=",",
        new_columns=["q", "clave", "m1", "m3", "unused"],
        schema_overrides=[pl.Int32, pl.Utf8, pl.Float64, pl.Float64, pl.Int8],
    )


def validate_total_rows_against_calendar(
    total_rows: Optional[int],
    calendar_op: OperationalCalendar,
    key_filter: KeyFilterConfig,
    logger: logging.Logger,
) -> None:
    """
    Validates full-file row count when no key filter is active.
    If key filter is active, validation is performed by validate_key_filter_against_input().
    """
    if key_filter.enabled:
        logger.info("Validación global de filas omitida porque el filtro de claves está activado.")
        return

    if total_rows is None:
        logger.warning("No se validará cantidad de filas contra calendario porque se usó --no-count.")
        return

    expected = calendar_op.expected_quarters_per_key

    if expected <= 0:
        raise ValueError("Calendario operativo inválido: cuartos de hora esperados por clave <= 0.")

    if total_rows % expected != 0:
        raise RuntimeError(
            "Cantidad de filas inconsistente con el calendario operativo.\n"
            f"Filas totales detectadas: {total_rows}\n"
            f"Cuartos de hora esperados por clave: {expected}\n"
            "Esto puede indicar que falta o sobra una regla de cambio horario en config\\calendario_horario.toml, "
            "o que el archivo MEDHOR no corresponde al periodo indicado en el nombre."
        )

    inferred_keys = total_rows // expected
    logger.info(f"Claves inferidas: {inferred_keys:,}".replace(",", "."))


def validate_key_filter_against_input(
    input_path: Path,
    key_filter: KeyFilterConfig,
    calendar_op: OperationalCalendar,
    logger: logging.Logger,
) -> Optional[int]:
    """
    If the key filter is enabled:
      - scans the input and counts rows by requested key,
      - validates missing keys if strict,
      - validates expected row count per found key,
      - returns total filtered rows for progress bar.

    If the key filter is disabled:
      - returns None.
    """
    if not key_filter.enabled:
        return None

    requested = list(key_filter.keys)
    expected_per_key = calendar_op.expected_quarters_per_key

    logger.info("Validando filtro de claves contra archivo MEDHOR...")
    logger.info(f"Cuartos de hora esperados por clave filtrada: {expected_per_key}")

    lf_counts = (
        build_input_scan(input_path)
        .select(pl.col("clave"))
        .filter(pl.col("clave").is_in(requested))
        .group_by("clave")
        .len()
    )

    counts_df = lf_counts.collect()

    counts: dict[str, int] = {}
    if counts_df.height > 0:
        for row in counts_df.iter_rows(named=True):
            counts[str(row["clave"])] = int(row["len"])

    found = set(counts.keys())
    missing = [key for key in requested if key not in found]

    if missing:
        msg = "Claves solicitadas no encontradas: " + ", ".join(missing)
        if key_filter.strict:
            raise RuntimeError(msg)
        logger.warning(msg)

    bad_counts = {
        key: rows
        for key, rows in counts.items()
        if rows != expected_per_key
    }

    if bad_counts:
        details = "; ".join(
            f"{key}: {rows} filas, esperado {expected_per_key}"
            for key, rows in bad_counts.items()
        )
        raise RuntimeError(
            "Una o más claves filtradas tienen cantidad de registros inconsistente con el calendario operativo. "
            + details
        )

    filtered_total = sum(counts.values())

    if filtered_total <= 0:
        raise RuntimeError(
            "El filtro de claves no produjo registros. "
            "Revisa config\\filtro_claves.toml o desactiva el filtro con habilitado = false."
        )

    logger.info(f"Claves solicitadas: {len(requested)}")
    logger.info(f"Claves encontradas: {len(found)}")
    logger.info(f"Filas filtradas esperadas/generadas: {filtered_total:,}".replace(",", "."))

    return filtered_total


# -----------------------------
# Core transform
# -----------------------------
def build_lazy_query(
    input_path: Path,
    meta: Meta,
    clasificacion: ClassificationMode,
    calc_version: int,
    calendar_op: OperationalCalendar,
    key_filter: KeyFilterConfig,
) -> pl.LazyFrame:
    calc_version = validate_calc_version(calc_version)

    lf = build_input_scan(input_path)

    if key_filter.enabled:
        lf = lf.filter(pl.col("clave").is_in(list(key_filter.keys)))

    q = pl.col("q")
    hour_idx = ((q - 1) // 4).cast(pl.Int32)

    m1 = pl.col("m1").fill_null(0.0)
    m3 = pl.col("m3").fill_null(0.0)

    base = lf.with_columns(
        [
            (hour_idx + 1).alias("hora mensual"),
            (((q - 1) % 4) + 1).cast(pl.Int8).alias("cuarto de hora"),
        ]
    )

    out = (
        base.with_columns(build_hora_dia_expr(calendar_op))
        .select(
            [
                pl.col("hora mensual"),
                pl.col("hora dia"),
                pl.col("cuarto de hora"),
                pl.col("clave").alias("clave"),
                m1.alias("medida 1"),
                m1.alias("medida 2"),
                m3.alias("medida 3"),
                pl.lit(1, dtype=pl.Int8).alias("Tipo Cálculo"),
                pl.lit("mensual").alias("Periodicidad"),
                pl.lit(meta.year, dtype=pl.Int32).alias("año"),
                pl.lit(meta.fecha_inicio).alias("fecha inicio"),
                pl.lit(meta.fecha_fin).alias("fecha fin"),
                pl.lit(CLASS_CODE[clasificacion], dtype=pl.Int8).alias("clasificacion"),
                pl.lit(calc_version, dtype=pl.Int16).alias("version"),
            ]
        )
    )

    return out


def transform(
    input_path: Path,
    output_path: Path,
    clasificacion: ClassificationMode,
    calc_version: int,
    chunk_size: int,
    count_for_progress: bool,
    calendar_config_path: Optional[Path],
    keys_config_path: Optional[Path],
    ignore_key_filter: bool,
    logger: logging.Logger,
) -> None:
    calc_version = validate_calc_version(calc_version)

    meta = parse_meta_from_filename(input_path)

    logger.info(f"TransformMedhor versión software: {APP_VERSION}")
    logger.info(f"Entrada : {input_path}")
    logger.info(f"Salida  : {output_path}")
    logger.info(f"Meta    : zona={meta.zona}, yymm={meta.yymm}, año={meta.year}, mes={meta.month}")
    logger.info(
        "Params  : "
        f"clasificacion={clasificacion}({CLASS_CODE[clasificacion]} - {CLASS_LABEL[clasificacion]}), "
        f"calc_version={calc_version}, columna_csv_version={calc_version}, "
        f"chunk_size={chunk_size}, count_for_progress={count_for_progress}, "
        f"ignore_key_filter={ignore_key_filter}"
    )

    rules = load_calendar_rules(calendar_config_path, logger)
    calendar_op = build_operational_calendar(meta, rules, logger)

    key_filter = load_key_filter_config(keys_config_path, logger, ignore_key_filter=ignore_key_filter)
    logger.info(
        "Filtro de claves efectivo: "
        f"enabled={key_filter.enabled}, ignored_by_cli={key_filter.ignored_by_cli}, "
        f"config_path={key_filter.config_path}"
    )

    total_rows: Optional[int] = None
    if count_for_progress:
        logger.info("Contando filas (para progreso exacto)...")
        total_rows = count_rows_fast(input_path)
        logger.info(f"Filas totales detectadas: {total_rows:,}".replace(",", "."))

    validate_total_rows_against_calendar(total_rows, calendar_op, key_filter, logger)
    filtered_total_rows = validate_key_filter_against_input(input_path, key_filter, calendar_op, logger)

    progress_total = filtered_total_rows if key_filter.enabled else total_rows

    t0 = time.perf_counter()

    lf = build_lazy_query(input_path, meta, clasificacion, calc_version, calendar_op, key_filter)

    tmp_path = output_path.with_suffix(output_path.suffix + ".tmp")
    if tmp_path.exists():
        tmp_path.unlink()

    output_path.parent.mkdir(parents=True, exist_ok=True)

    pbar = tqdm(total=progress_total, desc=f"Transformando {input_path.name}", unit="rows", smoothing=0.05)

    try:
        # IMPORTANT: write CRLF for legacy loaders.
        with tmp_path.open("w", encoding="utf-8", newline="") as f:
            f.write(";".join(OUT_HEADER) + "\r\n")

            for df in lf.collect_batches(chunk_size=chunk_size, maintain_order=True):
                df.write_csv(
                    f,
                    include_header=False,
                    separator=";",
                    line_terminator="\r\n",
                    quote_style="necessary",
                    float_precision=6,
                )
                pbar.update(df.height)

        tmp_path.replace(output_path)

        dt = time.perf_counter() - t0
        logger.info(f"OK: Transformación completada en {dt:0.1f} s.")
    finally:
        pbar.close()
        if tmp_path.exists():
            try:
                tmp_path.unlink()
            except Exception:
                pass


# -----------------------------
# CLI
# -----------------------------
def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="TransformMedhor",
        description=(
            "Transforma MEDHOR_ZONA_YYMM.csv a "
            "Medidas_Distribuidoras_ZONA_YYMM(pre|def|relpre|reldef).csv"
        ),
    )
    p.add_argument("input_csv", type=str, help="Ruta al MEDHOR_ZONA_YYMM.csv (ej: MEDHOR_SUR_2601.csv)")
    p.add_argument("--out", type=str, default=None, help="Ruta de salida (opcional).")
    p.add_argument(
        "--clasificacion",
        type=str,
        choices=["pre", "def", "relpre", "reldef"],
        default="pre",
        help="pre=1, def=2, relpre=3, reldef=4",
    )
    p.add_argument(
        "--calc-version",
        "--version",
        dest="calc_version",
        type=parse_calc_version_arg,
        default=1,
        metavar="N",
        help=(
            "Versión de cálculo que se escribirá en la columna CSV 'version'. "
            f"Debe estar entre {CALC_VERSION_MIN} y {CALC_VERSION_MAX}. "
            "Default: 1. Alias compatible: --version."
        ),
    )
    p.add_argument(
        "--chunk-size",
        type=parse_positive_int_arg,
        default=750_000,
        help="Filas por chunk (default: 750000).",
    )
    p.add_argument("--no-count", action="store_true", help="No contar filas antes (progreso indeterminado).")
    p.add_argument(
        "--calendar-config",
        type=str,
        default=None,
        help="Ruta al archivo TOML de calendario horario (ej: config\\calendario_horario.toml).",
    )
    p.add_argument(
        "--keys-config",
        type=str,
        default=None,
        help="Ruta al archivo TOML de filtro de claves (ej: config\\filtro_claves.toml).",
    )
    p.add_argument(
        "--ignore-key-filter",
        "--no-key-filter",
        dest="ignore_key_filter",
        action="store_true",
        help=(
            "Ignora el filtro de claves en esta ejecución, aunque exista o esté activado "
            "config\\filtro_claves.toml. Alias: --no-key-filter."
        ),
    )
    return p


def main() -> int:
    base_log_path = app_base_dir() / "TransformMedhor.log"
    logger = setup_logger(base_log_path)

    if len(sys.argv) == 1:
        print(
            'Uso: TransformMedhor.exe "MEDHOR_SUR_2601.csv" '
            "--clasificacion pre|def|relpre|reldef"
        )
        print("Clasificaciones: pre=1, def=2, relpre=3, reldef=4")
        print(f"Versión software: {APP_VERSION}")
        print("Opcional: --calc-version N  (default: 1; alias compatible: --version N)")
        print('Opcional: --calendar-config "config\\calendario_horario.toml"')
        print('Opcional: --keys-config "config\\filtro_claves.toml"')
        print("Opcional: --ignore-key-filter  (alias: --no-key-filter)")
        print(f"Log: {base_log_path}")
        return 2

    args = build_parser().parse_args()

    input_path = resolve_user_path(args.input_csv)

    if not input_path.exists():
        raise FileNotFoundError(f"No existe el archivo de entrada: {input_path}")

    meta = parse_meta_from_filename(input_path)

    clasificacion: ClassificationMode = args.clasificacion
    calc_version: int = validate_calc_version(args.calc_version)
    chunk_size: int = args.chunk_size

    if args.out:
        output_path = resolve_user_path(args.out)
    else:
        output_path = default_output_path(input_path, meta, clasificacion)

    output_path = ensure_unique_output_path(output_path, logger)

    output_log_path = output_path.with_suffix(".log")
    try:
        fh = logging.FileHandler(output_log_path, encoding="utf-8")
        fh.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(message)s", "%Y-%m-%d %H:%M:%S"))
        logger.addHandler(fh)
        logger.info(f"Log adicional junto a salida: {output_log_path}")
    except Exception:
        logger.warning("No se pudo crear log junto a la salida (continuando).")

    calendar_config_path = resolve_calendar_config_path(args.calendar_config)
    if calendar_config_path is not None:
        logger.info(f"Configuración horaria usada: {calendar_config_path}")
    else:
        logger.warning("No se usará configuración horaria externa. Todos los días se calcularán como 1..24.")

    if args.ignore_key_filter:
        keys_config_path = resolve_keys_config_path_for_ignore(args.keys_config, logger)
        if keys_config_path is not None:
            logger.info(f"Configuración de filtro de claves detectada, pero será ignorada: {keys_config_path}")
        else:
            logger.info("No se aplicará filtro de claves por parámetro de ejecución.")
    else:
        keys_config_path = resolve_keys_config_path(args.keys_config)
        if keys_config_path is not None:
            logger.info(f"Configuración de filtro de claves usada: {keys_config_path}")
        else:
            logger.warning("No se usará configuración externa de filtro de claves.")

    disk_space_precheck(input_path, output_path, logger)

    transform(
        input_path=input_path,
        output_path=output_path,
        clasificacion=clasificacion,
        calc_version=calc_version,
        chunk_size=chunk_size,
        count_for_progress=(not args.no_count),
        calendar_config_path=calendar_config_path,
        keys_config_path=keys_config_path,
        ignore_key_filter=args.ignore_key_filter,
        logger=logger,
    )

    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as e:
        print("\nERROR:", str(e))
        print("Revisa el log: TransformMedhor.log (carpeta del exe) y/o el .log junto a la salida.\n")
        raise