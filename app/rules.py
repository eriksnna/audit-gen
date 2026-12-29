"""main code orchestrator the BRAIN hihoho"""

from datetime import datetime, timedelta

STATUS_ORDER = {"success": 0, "warning": 1, "silent_failure": 2, "error": 3}
DATE_FORMAT = "%Y-%m-%d %H:%M"
MAX_AGE_DAYS = 30
SERVER_FIELDS = ("protected", "last_point", "restore_listed_dirs", "incremental_size", "total_size")
SQL_FIELDS = ("protected", "last_point")


def parse_point(value):
    return datetime.strptime(value, DATE_FORMAT)


def worst(statuses):
    return max(statuses, key=STATUS_ORDER.__getitem__, default="success")


def is_audited(item, today):
    if not item.get("audited", True):
        return False
    return today - parse_point(item["last_point"]) <= timedelta(days=MAX_AGE_DAYS)


def alert_refs(item):
    for alert_id in item.get("alerts", []):
        yield item["name"], alert_id
    for exc in item.get("exceptions", []):
        owner = f'{item["name"]} / {exc["database"]}'
        for alert_id in exc.get("alerts", []):
            yield owner, alert_id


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
            for _, alert_id in alert_refs(item):
                if alert_id not in catalog:
                    problems.append(f"{where}: unknown alert '{alert_id}'")
    return problems


def item_status(item, catalog, is_server):
    statuses = ["success"]
    if item["protected"] is False:
        statuses.append("error")
    if is_server and item["restore_listed_dirs"] is False:
        statuses.append("error")
    for _, alert_id in alert_refs(item):
        category = catalog[alert_id]["category"]
        statuses.append("success" if category == "none" else category)
    return worst(statuses)


def group_alerts(entries, catalog):
    groups = {}
    for entry in entries:
        for owner, alert_id in alert_refs(entry["item"]):
            alert = catalog[alert_id]
            if not alert["show_in_report"]:
                continue
            group = groups.setdefault(alert_id, {"alert": alert, "owners": []})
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