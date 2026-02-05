from pathlib import Path
from typing import TypedDict

class Settings(TypedDict):
    root_dir: Path
    verbose: bool

SETTINGS: Settings = {
    "root_dir": Path('.').resolve(),
    "verbose": False
}


