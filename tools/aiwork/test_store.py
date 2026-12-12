"""Plain-assert check for merge_tasks / delete_task on a temp DB. Run: .venv/bin/python test_store.py"""
import sqlite3
import tempfile
from pathlib import Path

import store

store.DB_PATH = Path(tempfile.mkdtemp()) / "t.db"
store.init_db()

a = store.create_task("alpha task")
b = store.create_task("beta task")
c = store.create_task("gamma task")
store.add_note(b, "note b")
store.add_note(c, "note c")
store.attach_link(a, "url", "http://x")
store.attach_link(b, "url", "http://x")  # duplicate of a's link
store.attach_link(c, "doc", "d.md")

assert store.merge_tasks(a, [b, c, "nope9", a], title="merged", next_action="go") == [b, c]
assert store.get_task(b) is None and store.get_task(c) is None
t = store.get_resume_context(a)
assert t["title"] == "merged" and t["next_action"] == "go"
assert [n["text"] for n in t["notes"]] == ["note b", "note c", f"Merged from: {b}, {c}"]
assert sorted((l["kind"], l["ref"]) for l in t["links"]) == [("doc", "d.md"), ("url", "http://x")]

try:
    store.merge_tasks("nope9", [a])
    raise SystemExit("expected ValueError")
except ValueError:
    pass

assert store.delete_task(a) and not store.delete_task(a)
x1 = store.create_task("zeta thing")
assert store.delete_task(x1)
assert store.create_task("zeta thing") != x1  # ids never reused after delete


# --- reminders ---
from datetime import datetime, timedelta, timezone
iso = lambda **kw: (datetime.now(timezone.utc) + timedelta(**kw)).isoformat()
r1, r2, r3 = (store.create_task(t) for t in ("rem one", "rem two", "rem three"))
assert store.get_task(r1)["remind_at"] is None
past, future = iso(minutes=-5), iso(hours=2)
assert store.set_reminder(r1, past, "call vendor") and store.set_reminder(r2, future)
assert not store.set_reminder("nope9", future)
assert [t["id"] for t in store.due_reminders()] == [r1]                  # future one not due
store.mark_reminder_sent(r1)
assert store.due_reminders() == []                                       # sent: not re-sent
assert store.set_reminder(r1, past, "again") and [t["id"] for t in store.due_reminders()] == [r1]  # change re-arms
assert store.get_task(r1)["remind_msg"] == "again"
assert store.clear_reminder(r1) and store.get_task(r1)["remind_at"] is None and store.get_task(r1)["remind_msg"] is None
store.set_reminder(r1, past, "x"); store.complete_task(r1)               # done clears it
t = store.get_task(r1); assert t["remind_at"] is None and t["remind_msg"] is None and t["remind_sent_at"] is None
assert store.set_reminder(r3, past) and store.update_task(r3, status="done") and store.get_task(r3)["remind_at"] is None
assert store.due_reminders() == []                                       # done tasks never fire
# migration: a DB from before reminders gains the columns via store.init_db, data intact
mig = str(store.DB_PATH) + ".mig"
c = sqlite3.connect(mig); c.executescript("CREATE TABLE tasks (id TEXT PRIMARY KEY,title TEXT NOT NULL,status TEXT NOT NULL DEFAULT 'open',project TEXT,next_action TEXT,ai_summary TEXT,context_json TEXT,created_at TEXT NOT NULL,updated_at TEXT NOT NULL);"
    "INSERT INTO tasks VALUES ('m1','Old','open',NULL,NULL,NULL,NULL,'2026-01-01','2026-01-01');"); c.commit(); c.close()
keep = store.DB_PATH; store.DB_PATH = mig; store.init_db()
assert store.get_task("m1")["title"] == "Old" and store.get_task("m1")["remind_at"] is None
assert store.set_reminder("m1", past, "ok") and store.get_task("m1")["remind_msg"] == "ok"
store.DB_PATH = keep
print("ok")