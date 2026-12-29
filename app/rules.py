"""main code orchestrator the BRAIN hihoho"""

from datetime import datetime, timedelta

STATUS_ORDER = {"success": 0, "warning": 1, "silent_failure": 2, "error": 3}
DATE_FORMAT = "%Y-%m-%d %H:%M"
MAX_AGE_DAYS = 30
SERVER_FIELDS = ("protected", "last_point", "restore_listed_dirs", "incremental_size", "total_size")
SQL_FIELDS = ("protected", "last_point")
CUSTOM_FIELDS = ("title", "client_text", "category")
CUSTOM_CATEGORIES = {"error", "silent_failure", "warning"}


def parse_point(value):
    return datetime.strptime(value, DATE_FORMAT)


def worst(statuses):
    return max(statuses, key=STATUS_ORDER.__getitem__, default="success")


def is_audited(item, today):
    if not item.get("audited", True):
        return False
    return today - parse_point(item["last_point"]) <= timedelta(days=MAX_AGE_DAYS)


def owned_blocks(item):
    yield item["name"], item
    for exc in item.get("exceptions", []):
        yield f'{item["name"]} / {exc["database"]}', exc


def alert_refs(item, catalog):
    for owner, block in owned_blocks(item):
        for alert_id in block.get("alerts", []):
            yield owner, alert_id, catalog[alert_id]
        for n, custom in enumerate(block.get("custom_alerts", [])):
            yield owner, f"custom:{owner}:{n}", {
                "name": custom["title"],
                "category": custom["category"],
                "client_text": custom["client_text"],
                "section": "alerts",
                "show_in_report": True,
            }


def check_alerts(item, catalog, where):
    problems = []
    for exc in item.get("exceptions", []):
        if not exc.get("database"):
            problems.append(f"{where}: exception without 'database'")
            return problems
    for owner, block in owned_blocks(item):
        for alert_id in block.get("alerts", []):
            if alert_id not in catalog:
                problems.append(f"{where} / {owner}: unknown alert '{alert_id}'")
        for n, custom in enumerate(block.get("custom_alerts", []), 1):
            tag = f"{where} / {owner}: custom alert #{n}"
            for field in CUSTOM_FIELDS:
                if not str(custom.get(field) or "").strip():
                    problems.append(f"{tag}: missing '{field}'")
            category = custom.get("category")
            if category and category not in CUSTOM_CATEGORIES:
                problems.append(f"{tag}: invalid category '{category}' (use {', '.join(sorted(CUSTOM_CATEGORIES))})")
    return problems


def find_problems(week, catalog):
    problems = []
    groups = (("server", "servers", SERVER_FIELDS), ("SQL instance", "sql_instances", SQL_FIELDS))
    for label, key, fields in groups:
        for item in week[key]:
            if not item.get("audited", True):
                continue
            where = f'{label} "{item["name"]}"'
            if item.get("last_point") in (None, ""):
                problems.append(f"{where}: missing 'last_point'")
                continue
            try:
                parse_point(item["last_point"])
            except ValueError:
                problems.append(f"{where}: 'last_point' must look like 2026-12-28 22:10")
                continue
            for field in fields:
                if item.get(field) in (None, ""):
                    problems.append(f"{where}: missing '{field}'")
            problems += check_alerts(item, catalog, where)
    return problems


def item_status(item, catalog, is_server):
    statuses = ["success"]
    if item["protected"] is False:
        statuses.append("error")
    if is_server and item["restore_listed_dirs"] is False:
        statuses.append("error")
    for _, _, alert in alert_refs(item, catalog):
        statuses.append("success" if alert["category"] == "none" else alert["category"])
    return worst(statuses)


def group_alerts(entries, catalog):
    groups = {}
    for entry in entries:
        for owner, key, alert in alert_refs(entry["item"], catalog):
            if not alert["show_in_report"]:
                continue
            group = groups.setdefault(key, {"alert": alert, "owners": []})
            if owner not in group["owners"]:
                group["owners"].append(owner)
    return list(groups.values())


def evaluate(week, catalog, today):
    skipped = []
    servers, instances = [], []
    for item in week["servers"]:
        if is_audited(item, today):
            servers.append({"item": item, "status": item_status(item, catalog, True)})
        else:
            skipped.append(item["name"])
    for item in week["sql_instances"]:
        if is_audited(item, today):
            instances.append({"item": item, "status": item_status(item, catalog, False)})
        else:
            skipped.append(item["name"])

    groups = group_alerts(servers + instances, catalog)
    return {
        "status": worst(e["status"] for e in servers + instances),
        "servers": servers,
        "sql": instances,
        "skipped": skipped,
        "alerts": [g for g in groups if g["alert"]["section"] == "alerts"],
        "licensing": [g for g in groups if g["alert"]["section"] == "licensing"],
    }