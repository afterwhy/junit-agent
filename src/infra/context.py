import itertools
from dataclasses import dataclass
from pathlib import Path
from typing import Optional


@dataclass(frozen=True, slots=True)
class Context:
    java_code: str
    related_classes: list[str]


@dataclass(frozen=True, slots=True)
class ClassDef:
    short_name: str
    full_name: str
    package: str


def parse_class_deff(class_name: str) -> ClassDef:
    class_name_parts = class_name.split(".")
    short_class_name = class_name_parts[len(class_name_parts) - 1]
    package = class_name.removesuffix(f".{short_class_name}")
    return ClassDef(short_class_name, class_name, package)


def read_class_content(root_dir: Path, class_def: ClassDef) -> str | None:
    class_dir = path_from_package(root_dir / "src" / "main" / "java", class_def.package)
    file = class_dir / f"{class_def.short_name}.java"
    print(f"reading class content: {file}")
    if not file.exists():
        return None
    return file.read_text(encoding="utf-8")


def path_from_package(root_dir: Path, package: str) -> Path:
    return root_dir / package.replace(".", "/")


def strip_import(import_statement: str) -> str:
    return import_statement.replace(";", "").replace("import ", "").replace(" ", "")


def collect_context(root_dir: Path, java_code: str, depth: int = 1) -> Context:
    related_classes = find_related_classes(root_dir, java_code, depth)
    return Context(java_code, related_classes)


def find_related_classes(root_dir: Path, java_code: str, depth: int) -> list[str]:
    if depth == 0:
        return []
    return flatten(
        [_find_related_classes(root_dir, x, depth - 1) for x in java_code.splitlines() if x.startswith("import ")]
    )


def _find_related_classes(root_dir: Path, import_statement: str, depth: int) -> list[str]:
    print(f"Extracting java code for import statement: {import_statement}...")
    class_def = parse_class_deff(strip_import(import_statement))
    code = read_class_content(root_dir, class_def)
    if code is None:
        print(f"Code is not found for import statement: {import_statement}")
        return []
    return [code] + find_related_classes(root_dir, code, depth)


# todo: move to util file
def flatten(list_of_lists):
    return list(itertools.chain.from_iterable(list_of_lists))
