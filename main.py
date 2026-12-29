import argparse
from datetime import date

from app import rules, service, storage


def resolve_slugs(args):
    if args.all:
        return storage.list_clients()
    if not args.client:
        raise SystemExit("Give a client name or use --all.")
    return [args.client]


def cmd_ui(args):
    from app.ui import run
    run()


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
        result, html_path, text_path, _ = service.generate(week, catalog)
        print(f"[{slug}] status: {result['status']}")
        if result["skipped"]:
            print(f"  not documented (not audited or last backup > {rules.MAX_AGE_DAYS} days): {', '.join(result['skipped'])}")
        print(f"  {html_path}\n  {text_path}")


def build_parser():
    parser = argparse.ArgumentParser(description="Weekly Acronis backup audit")
    sub = parser.add_subparsers(dest="command")
    sub.add_parser("ui", help="open the window (default)").set_defaults(func=cmd_ui)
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
    (args.func if args.command else cmd_ui)(args)