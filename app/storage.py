import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLIENTS_DIR = ROOT / "data" / "clients"
WEEKS_DIR = ROOT / "data" / "weeks"
CATALOG_FILE = ROOT / "data" / "catalog.json"
OUTPUT_DIR = ROOT / "output"
TEMPLATES_DIR = ROOT / "templates"
ASSETS_DIR = ROOT / "assets"

CATEGORIES = {"error", "silent_failure", "warning", "none"}
SECTIONS = {"alerts", "licensing"}
CATALOG_KEYS = {"id", "name", "category", "client_text", "section", "show_in_report"}


def read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")


def list_clients():
    return sorted(p.stem for p in CLIENTS_DIR.glob("*.json"))


def load_client(slug):
    path = CLIENTS_DIR / f"{slug}.json"
    if not path.exists():
        raise SystemExit(f"Client not found: {path}")
    return read_json(path)


def load_catalog():
    entries = read_json(CATALOG_FILE)
    catalog = {}
    for entry in entries:
        missing = CATALOG_KEYS - entry.keys()
        if missing:
            raise SystemExit(f"Catalog entry {entry.get('id')!r} is missing: {sorted(missing)}")
        if entry["category"] not in CATEGORIES:
            raise SystemExit(f"Catalog entry {entry['id']!r}: invalid category {entry['category']!r}")
        if entry["section"] not in SECTIONS:
            raise SystemExit(f"Catalog entry {entry['id']!r}: invalid section {entry['section']!r}")
        catalog[entry["id"]] = entry
    return catalog


def week_path(slug, date):
    return WEEKS_DIR / slug / f"{date}.json"


def load_week(slug, date):
    path = week_path(slug, date)
    if not path.exists():
        raise SystemExit(f"Week file not found: {path}\nCreate it with: python main.py init {slug} --date {date}")
    return read_json(path)


def blank_week(client, date):
    return {
        "client": client["nome"],
        "date": date,
        "observations": "",
        "servers": [
            {
                "name": name,
                "audited": True,
                "protected": None,
                "last_point": "",
                "restore_listed_dirs": None,
                "incremental_size": "",
                "total_size": "",
                "alerts": [],
                "custom_alerts": [],
                "note": "",
            }
            for name in client.get("servidores", [])
        ],
        "sql_instances": [
            {
                "name": inst["nome"],
                "audited": True,
                "protected": None,
                "last_point": "",
                "databases": list(inst.get("bancos", [])),
                "alerts": [],
                "custom_alerts": [],
                "exceptions": [],
                "note": "",
            }
            for inst in client.get("instancias_sql", [])
        ],
    }