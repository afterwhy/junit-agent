from pathlib import Path
from typing import Optional


def strip_markdown(code: str) -> str:
    lines = code.strip().splitlines()
    if lines and lines[0].startswith("```"):
        lines = lines[1:]
    if lines and lines[-1].startswith("```"):
        lines = lines[:-1]
    return "\n".join(lines).strip()


def extract_package(java_code: str) -> str:
    for line in java_code.splitlines():
        line = line.strip()
        if line.startswith("package "):
            return line.replace("package", "").replace(";", "").strip()
    return ""


def find_project_root(java_file_path: str | Path) -> Optional[Path]:
    """
    Находит корневую папку Gradle-проекта, поднимаясь от Java-файла вверх.

    Args:
        java_file_path: Путь к Java-файлу (.java)

    Returns:
        Path к корневой папке Gradle или None, если не найдена
    """
    start_path = Path(java_file_path).resolve()

    # Поднимаемся по дереву директорий
    current = start_path.parent
    while current != current.parent:  # Пока не дошли до корня диска
        # Проверяем наличие settings.gradle - это корень Gradle-проекта
        if (current / 'settings.gradle').exists() or (current / 'settings.gradle.kts').exists():
            return current

        # Если нашли build.gradle без settings.gradle - это standalone проект
        if (current / 'build.gradle').exists() or (current / 'build.gradle.kts').exists():
            # Проверяем, нет ли выше settings.gradle (тогда это не корень)
            parent = current.parent
            if (parent / 'settings.gradle').exists() or (parent / 'settings.gradle.kts').exists():
                return parent  # Возвращаем родителя с settings.gradle
            return current  # Standalone проект

        current = current.parent

    return None


def test_path_for(project_root: Path, package: str, class_name: str) -> Path:
    pkg_path = package.replace(".", "/") if package else ""
    root = project_root / "src/test/java" / pkg_path
    root.mkdir(parents=True, exist_ok=True)
    return root / f"{class_name}Test.java"
