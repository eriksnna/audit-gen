from app.rules import server_status
from app.storage import load_catalog

catalog = load_catalog("data/alerts.json")
print(server_status(["quota", "vss"], catalog))
print(server_status([], catalog))