from pathlib import Path
from typing import TypedDict, List, Optional

class Settings(TypedDict):
    root_dir: Path
    verbose: bool

SETTINGS: Settings = {
    "root_dir": Path('.').resolve(),
    "verbose": False
}


