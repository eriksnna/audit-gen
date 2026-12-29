import json
from pathlib import Path

def load_catalog(path):
    items = json.loads(Path(path).read_text(encoding="utf-8"))
    return {item["id"]: item for item in items}