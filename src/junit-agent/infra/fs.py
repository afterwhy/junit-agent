from pathlib import Path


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


def test_path_for(project_root: Path, package: str, class_name: str) -> Path:
    pkg_path = package.replace(".", "/") if package else ""
    root = project_root / "src/test/java" / pkg_path
    root.mkdir(parents=True, exist_ok=True)
    return root / f"{class_name}Test.java"
