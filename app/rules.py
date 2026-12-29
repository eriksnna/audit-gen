SEVERITY = ["success", "warning", "silent_failure", "error"]

def server_status(alert_ids, catalog):
    categories = [catalog[i]["category"] for i in alert_ids]
    return max(categories, key=SEVERITY.index, default="success")