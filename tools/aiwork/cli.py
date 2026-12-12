#!/usr/bin/env python3
"""Debug CLI over store.py. Manual poking only — Claude uses the MCP server."""
import argparse
import json

import remind_time
import store


def todos_view():
    """Exact /todos default view: In Progress, then New; reminders as local time, gone-off ones first."""
    from datetime import datetime, timezone
    now = datetime.now(timezone.utc)
    empty = True
    for label, status in (("In Progress", "in_progress"), ("New", "open")):
        rows = []
        for t in store.list_tasks(status=status):
            line, gone = f"  {t['id']} — {t['title']}" + (f" ({t['project']})" if t.get("project") else ""), False
            if t.get("remind_at"):
                at = datetime.fromisoformat(t["remind_at"].replace("Z", "+00:00"))
                if at.tzinfo is None:
                    at = at.replace(tzinfo=timezone.utc)
                local = at.astimezone(remind_time.LOCAL_TZ).strftime("%a %b %-d %-I:%M%p")
                gone = at <= now
                line += f" 🔔 due {local}" if gone else f" ⏰ {local}"
            rows.append((not gone, line))
        if rows:
            empty = False
            print(label)
            print("\n".join(l for _, l in sorted(rows, key=lambda r: r[0])))  # stable: gone-off first
    if empty:
        print("No active tasks.")


def main():
    store.init_db()
    p = argparse.ArgumentParser(prog="aiwork")
    sub = p.add_subparsers(dest="cmd", required=True)

    a = sub.add_parser("add")
    a.add_argument("title")
    a.add_argument("--project")

    l = sub.add_parser("list")
    l.add_argument("--status", default="open")
    l.add_argument("--project")

    sub.add_parser("todos")  # the /todos default view; read-only

    d = sub.add_parser("done")
    d.add_argument("id")

    s = sub.add_parser("show")
    s.add_argument("id")

    n = sub.add_parser("note")
    n.add_argument("id")
    n.add_argument("text")

    args = p.parse_args()

    if args.cmd == "add":
        print(store.create_task(args.title, project=args.project))
    elif args.cmd == "list":
        for t in store.list_tasks(status=args.status, project=args.project):
            print(f"{t['id']:8}  {t['status']:7}  {t['title']}")
    elif args.cmd == "todos":
        todos_view()
    elif args.cmd == "done":
        print("done" if store.complete_task(args.id) else "not found")
    elif args.cmd == "show":
        print(json.dumps(store.get_resume_context(args.id), indent=2))
    elif args.cmd == "note":
        store.add_note(args.id, args.text)
        print("noted")


if __name__ == "__main__":
    main()
