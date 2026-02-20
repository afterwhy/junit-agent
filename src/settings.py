from pathlib import Path
from typing import TypedDict

class Settings(TypedDict):
    root_dir: Path

SETTINGS: Settings = {
    "root_dir": Path('junit_agent').resolve()
}


