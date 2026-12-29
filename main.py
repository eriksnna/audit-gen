import argparse
from datetime import date, datetime

from app import report, rules, storage


def resolve_slugs(args):
    if args.all:
        return storage.list_clients()
    if not args.client:
        raise SystemExit("Give a client name or use --all.")
    return [args.client]


def cmd_list(args):
    for slug in storage.list_clients():
        print(slug)


def cmd_init(args):
    for slug in resolve_slugs(args):
        path = storage.week_path(slug, args.date)
        if path.exists():
            print(f"Skipped (already exists): {path}")
            continue
        storage.write_json(path, storage.blank_week(storage.load_client(slug), args.date))
        print(f"Created: {path}")


def cmd_report(args):
    catalog = storage.load_catalog()
    for slug in resolve_slugs(args):
        week = storage.load_week(slug, args.date)
        problems = rules.find_problems(week, catalog)
        if problems:
            print(f"[{slug}] fix these before generating:")
            for problem in problems:
                print(f"  - {problem}")
            continue
        today = datetime.strptime(args.date, "%Y-%m-%d")
        result = rules.evaluate(week, catalog, today)
        stem = report.file_stem(week)
        html_path = storage.OUTPUT_DIR / f"{stem}.html"
        text_path = storage.OUTPUT_DIR / f"{stem}.txt"
        storage.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        html_path.write_text(report.build_html(week, result), encoding="utf-8")
        text_path.write_text(report.build_message(week, result), encoding="utf-8")
        print(f"[{slug}] status: {result['status']}")
        if result["skipped"]:
            print(f"  not documented (not audited or last backup > {rules.MAX_AGE_DAYS} days): {', '.join(result['skipped'])}")
        print(f"  {html_path}\n  {text_path}")


def build_parser():
    parser = argparse.ArgumentParser(description="Weekly Acronis backup audit")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list", help="list clients").set_defaults(func=cmd_list)
    for name, func, text in (("init", cmd_init, "create blank week file(s)"),
                             ("report", cmd_report, "generate HTML and client message")):
        p = sub.add_parser(name, help=text)
        p.add_argument("client", nargs="?", help="client file name without .json")
        p.add_argument("--all", action="store_true", help="every client")
        p.add_argument("--date", default=date.today().isoformat(), help="YYYY-MM-DD (default: today)")
        p.set_defaults(func=func)
    return parser


if __name__ == "__main__":
    args = build_parser().parse_args()
    args.func(args)