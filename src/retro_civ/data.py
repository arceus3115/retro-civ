from pathlib import Path
import json


DATA_DIR = Path(__file__).resolve().parents[2] / "data"
DEFAULT_UNITS_PATH = DATA_DIR / "units.json"


def load_unit_definitions(path=DEFAULT_UNITS_PATH):
    with open(path, "r", encoding="utf-8") as file_handle:
        return json.load(file_handle)
