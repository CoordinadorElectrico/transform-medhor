from __future__ import annotations

import fnmatch
import subprocess
import sys


EXPECTED_FILES = {
    ".gitattributes",
    ".gitignore",
    "Abrir_configuracion_horaria.cmd",
    "Abrir_filtro_claves.cmd",
    "CHANGELOG.md",
    "README.md",
    "README_USUARIO.txt",
    "TransformMedhor_DEF.cmd",
    "TransformMedhor_PRE.cmd",
    "TransformMedhor_RELDEF.cmd",
    "TransformMedhor_RELPRE.cmd",
    "assets/TransformMedhor.ico",
    "build/app.manifest",
    "build/version_info.txt",
    "config/calendario_horario.toml",
    "config/filtro_claves.toml",
    "requirements-build.txt",
    "src/transform_medhor.py",
    "tools/check_git_clean.py",
}

DANGEROUS_PATTERNS = [
    ".venv/*",
    "venv/*",
    "env/*",
    "ENV/*",
    "dist/*",
    "release/*",
    "__pycache__/*",
    "*/__pycache__/*",
    "*.log",
    "*.tmp",
    "*.bak",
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
    "*/_ERROR*.csv",
    "*.csv.tmp",
    "build/TransformMedhor/*",
    "build/_pyinstaller/*",
]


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
        print(result.stderr.strip())
        sys.exit(result.returncode)

    return [line.strip().replace("\\", "/") for line in result.stdout.splitlines() if line.strip()]


def matches_any(path: str, patterns: list[str]) -> list[str]:
    path_lower = path.lower()
    matches: list[str] = []

    for pattern in patterns:
        if fnmatch.fnmatchcase(path_lower, pattern.lower()):
            matches.append(pattern)

    return matches


def main() -> int:
    untracked = run_git(["ls-files", "--others", "--exclude-standard"])
    staged = run_git(["diff", "--cached", "--name-only"])

    candidates = sorted(set(untracked + staged))

    print()
    print("TransformMedhor - verificación automática Git")
    print("=" * 52)
    print(f"Archivos candidatos a revisión: {len(candidates)}")
    print()

    if not candidates:
        print("OK: no hay archivos nuevos ni staged para revisar.")
        return 0

    dangerous: list[tuple[str, list[str]]] = []
    unexpected: list[str] = []

    expected_lower = {p.lower() for p in EXPECTED_FILES}

    for path in candidates:
        danger_matches = matches_any(path, DANGEROUS_PATTERNS)

        if danger_matches:
            dangerous.append((path, danger_matches))
            continue

        if path.lower() not in expected_lower:
            unexpected.append(path)

    if dangerous:
        print("ERROR BLOQUEANTE: se detectaron archivos/carpetas que NO deben subirse.")
        print()
        for path, patterns in dangerous:
            print(f"  - {path}")
            print(f"    coincide con: {', '.join(patterns)}")
        print()
        print("Acción recomendada:")
        print("  1) No hagas commit.")
        print("  2) Revisa .gitignore.")
        print("  3) Si ya hiciste git add, ejecuta: git reset")
        print()
        return 1

    if unexpected:
        print("ERROR BLOQUEANTE: hay archivos no contemplados en la lista profesional esperada.")
        print()
        for path in unexpected:
            print(f"  - {path}")
        print()
        print("Esto no significa necesariamente que estén malos, pero deben revisarse antes de versionar.")
        print("Si son correctos, agrégalos explícitamente a EXPECTED_FILES en tools/check_git_clean.py.")
        print("Si son basura, agrégalos al .gitignore o elimínalos.")
        print()
        return 2

    print("OK: los archivos candidatos son seguros para commit.")
    print()
    print("Archivos aprobados:")
    for path in candidates:
        print(f"  - {path}")

    print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())