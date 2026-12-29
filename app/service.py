from datetime import datetime

from app import report, rules, storage


def generate(week, catalog):
    today = datetime.strptime(week["date"], "%Y-%m-%d")
    result = rules.evaluate(week, catalog, today)
    stem = report.file_stem(week)
    html_path = storage.OUTPUT_DIR / f"{stem}.html"
    text_path = storage.OUTPUT_DIR / f"{stem}.txt"
    message = report.build_message(week, result)
    storage.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    html_path.write_text(report.build_html(week, result), encoding="utf-8")
    text_path.write_text(message, encoding="utf-8")
    return result, html_path, text_path, message