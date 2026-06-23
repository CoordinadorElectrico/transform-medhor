from __future__ import annotations

import fnmatch
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path


EXPECTED_FILES = {
    ".gitattributes",
    ".gitignore",
    "Abrir_configuracion_horaria.cmd",
    "Abrir_filtro_claves.cmd",
    "CHANGELOG.md",
    "README.md",
    "README_USUARIO.txt",
    "TransformMedhor_AVANZADO.cmd",
    "TransformMedhor_DEF_v1.cmd",
    "TransformMedhor_PRE_v1.cmd",
    "TransformMedhor_RELDEF_v1.cmd",
    "TransformMedhor_RELPRE_v1.cmd",
    "assets/TransformMedhor.ico",
    "build/app.manifest",
    "build/version_info.txt",
    "config/calendario_horario.toml",
    "config/filtro_claves.toml",
    "requirements-build.txt",
    "src/transform_medhor.py",
    "tools/check_git_clean.py",
}


OBSOLETE_FILES = {
    "TransformMedhor_DEF.cmd",
    "TransformMedhor_PRE.cmd",
    "TransformMedhor_RELDEF.cmd",
    "TransformMedhor_RELPRE.cmd",
    "build/build.ps1",
}


DANGEROUS_PATTERNS = [
    ".venv",
    ".venv/*",
    "venv",
    "venv/*",
    "env",
    "env/*",
    "ENV",
    "ENV/*",
    "dist",
    "dist/*",
    "release",
    "release/*",
    "__pycache__",
    "__pycache__/*",
    "*/__pycache__",
    "*/__pycache__/*",
    "*.log",
    "*.tmp",
    "*.bak",
    "*.swp",
    "~$*",
    "*.zip",
    "*.7z",
    "*.rar",
    "*.exe",
    "*.dll",
    "*.pyd",
    "*.spec",
    "MEDHOR_*.csv",
    "*/MEDHOR_*.csv",
    "Medidas_Distribuidoras_*.csv",
    "*/Medidas_Distribuidoras_*.csv",
    "*_ERROR*.csv",
    "*/*_ERROR*.csv",
    "*.csv.tmp",
    "*/*.csv.tmp",
    "build/TransformMedhor",
    "build/TransformMedhor/*",
    "build/_pyinstaller",
    "build/_pyinstaller/*",
    "build/build.ps1",
    "TransformMedhor_*_v0.cmd",
    "TransformMedhor_*_v[2-9].cmd",
    "TransformMedhor_*_v[1-9][0-9].cmd",
    "TransformMedhor_*_v[1-9][0-9][0-9].cmd",
]


@dataclass(frozen=True)
class GitItem:
    path: str
    kind: str
    status: str


def normalize_path(path: str) -> str:
    return path.strip().replace("\\", "/")


def run_git(args: list[str]) -> list[str]:
    result = subprocess.run(
        ["git", *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )

    if result.returncode != 0:
        print("ERROR ejecutando git", " ".join(args))
        if result.stderr.strip():
            print(result.stderr.strip())
        sys.exit(result.returncode)

    return [normalize_path(line) for line in result.stdout.splitlines() if line.strip()]


def run_git_name_status(args: list[str], kind_for_non_deletions: str) -> list[GitItem]:
    lines = run_git(args)
    items: list[GitItem] = []

    for line in lines:
        parts = line.split("\t")
        status = parts[0]

        if status.startswith("R") or status.startswith("C"):
            if len(parts) >= 3:
                old_path = normalize_path(parts[1])
                new_path = normalize_path(parts[2])
                items.append(GitItem(path=old_path, kind="deleted", status=f"{status}-old"))
                items.append(GitItem(path=new_path, kind=kind_for_non_deletions, status=f"{status}-new"))
            continue

        if len(parts) < 2:
            continue

        path = normalize_path(parts[1])

        if status == "D":
            items.append(GitItem(path=path, kind="deleted", status=status))
        else:
            items.append(GitItem(path=path, kind=kind_for_non_deletions, status=status))

    return items


def git_items_to_review() -> list[GitItem]:
    items: list[GitItem] = []

    for path in run_git(["ls-files", "--others", "--exclude-standard"]):
        items.append(GitItem(path=path, kind="untracked", status="??"))

    items.extend(run_git_name_status(["diff", "--cached", "--name-status"], "staged"))
    items.extend(run_git_name_status(["diff", "--name-status"], "unstaged"))

    unique_items = sorted(set(items), key=lambda item: (item.path.lower(), item.kind, item.status))
    return unique_items


def matches_any(path: str, patterns: list[str]) -> list[str]:
    path_lower = path.lower()
    matches: list[str] = []

    for pattern in patterns:
        if fnmatch.fnmatchcase(path_lower, pattern.lower()):
            matches.append(pattern)

    return matches


def is_expected(path: str) -> bool:
    expected_lower = {p.lower() for p in EXPECTED_FILES}
    return path.lower() in expected_lower


def is_obsolete(path: str) -> bool:
    obsolete_lower = {p.lower() for p in OBSOLETE_FILES}
    return path.lower() in obsolete_lower


def path_exists(path: str) -> bool:
    return Path(path).exists()


def print_section(title: str) -> None:
    print()
    print(title)
    print("-" * len(title))


def main() -> int:
    tracked_files = set(run_git(["ls-files"]))
    items = git_items_to_review()

    deleted_paths = {item.path for item in items if item.kind == "deleted"}

    print()
    print("TransformMedhor - verificación automática Git")
    print("=" * 56)
    print("Versión esperada del repositorio: v1.4.0")
    print(f"Archivos candidatos a revisión: {len(items)}")
    print()

    dangerous: list[tuple[str, str, list[str]]] = []
    unexpected: list[GitItem] = []
    approved: list[GitItem] = []
    allowed_deletions: list[GitItem] = []
    required_deletions_missing: list[str] = []
    missing_expected: list[str] = []

    for expected in sorted(EXPECTED_FILES):
        if not path_exists(expected):
            missing_expected.append(expected)

    for obsolete in sorted(OBSOLETE_FILES):
        if obsolete in tracked_files and obsolete not in deleted_paths:
            required_deletions_missing.append(obsolete)

    for item in items:
        path = item.path

        if item.kind == "deleted":
            if is_expected(path):
                dangerous.append(
                    (
                        path,
                        "se está eliminando un archivo requerido por v1.4.0",
                        ["EXPECTED_FILES"],
                    )
                )
            else:
                allowed_deletions.append(item)
            continue

        danger_matches = matches_any(path, DANGEROUS_PATTERNS)

        if danger_matches:
            dangerous.append((path, item.kind, danger_matches))
            continue

        if is_obsolete(path):
            dangerous.append(
                (
                    path,
                    item.kind,
                    ["archivo obsoleto; debe eliminarse, no versionarse"],
                )
            )
            continue

        if not is_expected(path):
            unexpected.append(item)
            continue

        approved.append(item)

    if missing_expected:
        print("ERROR BLOQUEANTE: faltan archivos requeridos por la estructura oficial v1.4.0.")
        print()
        for path in missing_expected:
            print(f"  - {path}")
        print()
        print("Acción recomendada:")
        print("  1) Crea o restaura los archivos faltantes.")
        print("  2) Revisa nombres exactos, especialmente launchers *_v1.cmd.")
        print("  3) Vuelve a ejecutar: python tools\\check_git_clean.py")
        print()
        return 3

    if required_deletions_missing:
        print("ERROR BLOQUEANTE: hay archivos obsoletos todavía versionados o presentes sin eliminación staged.")
        print()
        for path in required_deletions_missing:
            print(f"  - {path}")
        print()
        print("Estos archivos pertenecen a versiones anteriores o fueron descartados para v1.4.0.")
        print("Acción recomendada:")
        print("  1) Elimínalos del árbol de trabajo.")
        print("  2) Ejecuta: git add -A")
        print("  3) Vuelve a ejecutar: python tools\\check_git_clean.py")
        print()
        return 4

    if dangerous:
        print("ERROR BLOQUEANTE: se detectaron archivos/carpetas que NO deben subirse.")
        print()
        for path, kind, patterns in dangerous:
            print(f"  - {path}")
            print(f"    estado: {kind}")
            print(f"    coincide con: {', '.join(patterns)}")
        print()
        print("Acción recomendada:")
        print("  1) No hagas commit.")
        print("  2) Revisa .gitignore.")
        print("  3) Si ya hiciste git add, ejecuta: git reset")
        print("  4) Elimina basura local o deja staged solo las eliminaciones correctas.")
        print()
        return 1

    if unexpected:
        print("ERROR BLOQUEANTE: hay archivos no contemplados en la lista profesional esperada.")
        print()
        for item in unexpected:
            print(f"  - {item.path}")
            print(f"    estado: {item.kind}, git={item.status}")
        print()
        print("Esto no significa necesariamente que estén malos, pero deben revisarse antes de versionar.")
        print("Si son correctos, agrégalos explícitamente a EXPECTED_FILES en tools/check_git_clean.py.")
        print("Si son basura, agrégalos al .gitignore o elimínalos.")
        print()
        return 2

    print("OK: los archivos candidatos son seguros para commit.")
    print()

    if approved:
        print_section("Archivos aprobados")
        for item in approved:
            print(f"  - {item.path}  [{item.kind}, {item.status}]")

    if allowed_deletions:
        print_section("Eliminaciones permitidas")
        for item in allowed_deletions:
            print(f"  - {item.path}  [{item.status}]")

    if not approved and not allowed_deletions:
        print("No hay archivos nuevos, modificados, staged o eliminados para revisar.")

    print()
    print("Reglas v1.4.0 verificadas:")
    print("  - Launchers oficiales esperados: *_v1.cmd")
    print("  - Launcher avanzado esperado: TransformMedhor_AVANZADO.cmd")
    print("  - Launchers antiguos sin sufijo deben eliminarse")
    print("  - Launchers temporales *_v2.cmd, *_v3.cmd, etc. no se versionan")
    print("  - No se versionan .venv, dist, release, ZIPs, EXEs, logs, MEDHOR reales ni salidas generadas")
    print()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())