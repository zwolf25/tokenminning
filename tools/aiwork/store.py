"""AI Work OS — deterministic task store. No LLM. Shared by the MCP server and the CLI.

Single SQLite file, WAL mode, short transactions so several writers don't collide.
"""
import json
import os
import re
import sqlite3
from datetime import datetime, timezone

DB_PATH = os.environ.get("AIWORK_DB") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "tasks.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS tasks (
  id           TEXT PRIMARY KEY,
  title        TEXT NOT NULL,
  status       TEXT NOT NULL DEFAULT 'open',   -- open | in_progress | done | blocked
  project      TEXT,
  next_action  TEXT,
  ai_summary   TEXT,
  context_json TEXT,
  created_at   TEXT NOT NULL,
  updated_at   TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS task_links (
  task_id TEXT NOT NULL,
  kind    TEXT NOT NULL,                        -- handoff | doc | file | session | url
  ref     TEXT NOT NULL,
  PRIMARY KEY (task_id, kind, ref)
);
CREATE TABLE IF NOT EXISTS notes (
  id      INTEGER PRIMARY KEY AUTOINCREMENT,
  task_id TEXT NOT NULL,
  ts      TEXT NOT NULL,
  text    TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS id_seq (               -- high-water mark per id prefix: ids are never reused
  prefix TEXT PRIMARY KEY,
  n      INTEGER NOT NULL
);
"""

VALID_STATUS = {"open", "in_progress", "done", "blocked"}
REMIND_COLS = ("remind_at", "remind_msg", "remind_sent_at")
VALID_LINK_KINDS ={"handoff", "doc", "file", "session", "url"}
STOPWORDS = {"the", "a", "an", "to", "of", "for", "and", "or", "in", "on", "at", "with", "my", "your"}


def _now():
    return datetime.now(timezone.utc).isoformat()


def _norm(task_id):
    return task_id.strip().lower()


def _slugify(title):
    """Mnemonic id prefix from a title: word-initials (max 4), stopwords dropped.
    'buy milk' -> 'bm', 'call the vendor back' -> 'cvb', single word -> first 3 chars."""
    words = re.findall(r"[a-z0-9]+", title.lower())
    sig = [w for w in words if w not in STOPWORDS] or words
    if len(sig) >= 2:
        prefix = "".join(w[0] for w in sig[:4])
    elif sig:
        prefix = sig[0][:3]
    else:
        prefix = "task"
    return prefix


def _connect():
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA busy_timeout=5000")
    return conn


def init_db():
    with _connect() as conn:
        conn.executescript(SCHEMA)
        # manual order set by a UI; NULL = fall back to created_at
        cols = [r[1] for r in conn.execute("PRAGMA table_info(tasks)")]
        if "sort_order" not in cols:
            conn.execute("ALTER TABLE tasks ADD COLUMN sort_order REAL")
        # one-shot reminder (UTC ISO). Any other writer of this DB must mirror these columns.
        for col in REMIND_COLS:
            if col not in cols:
                conn.execute(f"ALTER TABLE tasks ADD COLUMN {col} TEXT")


def _row_to_task(row):
    d = dict(row)
    if d.get("context_json"):
        try:
            d["context"] = json.loads(d["context_json"])
        except json.JSONDecodeError:
            d["context"] = d["context_json"]
    else:
        d["context"] = None
    return d


# ---- writes -------------------------------------------------------------

def create_task(title, project=None, next_action=None, context=None):
    prefix = _slugify(title)
    now = _now()
    ctx = json.dumps(context) if context is not None else None
    with _connect() as conn:
        rows = conn.execute(
            "SELECT id FROM tasks WHERE id GLOB ?", (prefix + "[0-9]*",)
        ).fetchall()
        used = {int(r[0][len(prefix):]) for r in rows if r[0][len(prefix):].isdigit()}
        seq = conn.execute("SELECT n FROM id_seq WHERE prefix=?", (prefix,)).fetchone()
        n = max(used | {seq[0] if seq else 0}) + 1
        while True:
            tid = f"{prefix}{n}"
            try:
                conn.execute(
                    "INSERT INTO tasks (id,title,status,project,next_action,context_json,created_at,updated_at)"
                    " VALUES (?,?,?,?,?,?,?,?)",
                    (tid, title.strip(), "open", project, next_action, ctx, now, now),
                )
                conn.execute(
                    "INSERT INTO id_seq (prefix,n) VALUES (?,?)"
                    " ON CONFLICT(prefix) DO UPDATE SET n=MAX(n,excluded.n)", (prefix, n))
                return tid
            except sqlite3.IntegrityError:  # rare two-writer race on the same suffix
                n += 1


def update_task(task_id, **fields):
    task_id = _norm(task_id)
    allowed = {"title", "status", "project", "next_action", "ai_summary"}
    sets, vals = [], []
    for k, v in fields.items():
        if k == "context":
            sets.append("context_json=?")
            vals.append(json.dumps(v) if v is not None else None)
            continue
        if k not in allowed:
            raise ValueError(f"cannot update field: {k}")
        if k == "status" and v not in VALID_STATUS:
            raise ValueError(f"bad status: {v}")
        sets.append(f"{k}=?")
        vals.append(v)
    if not sets:
        return False
    if fields.get("status") == "done":  # a finished task keeps no reminder
        sets += [f"{c}=NULL" for c in REMIND_COLS]
    sets.append("updated_at=?")
    vals.append(_now())
    vals.append(task_id)
    with _connect() as conn:
        cur = conn.execute(f"UPDATE tasks SET {','.join(sets)} WHERE id=?", vals)
        return cur.rowcount > 0


def set_reminder(task_id, remind_at, message=""):
    """remind_at: UTC ISO string. Resets the sent flag so a changed time fires again."""
    with _connect() as conn:
        cur = conn.execute(
            "UPDATE tasks SET remind_at=?, remind_msg=?, remind_sent_at=NULL, updated_at=? WHERE id=?",
            (remind_at, message or None, _now(), _norm(task_id)))
        return cur.rowcount > 0


def clear_reminder(task_id):
    with _connect() as conn:
        cur = conn.execute(
            "UPDATE tasks SET remind_at=NULL, remind_msg=NULL, remind_sent_at=NULL, updated_at=? WHERE id=?",
            (_now(), _norm(task_id)))
        return cur.rowcount > 0


def due_reminders(now=None):
    """Reminders due and not yet sent by your notifier ('gone off' is derivable from remind_at alone)."""
    with _connect() as conn:
        rows = conn.execute(
            "SELECT * FROM tasks WHERE remind_at IS NOT NULL AND remind_at<=? AND remind_sent_at IS NULL"
            " AND status!='done' ORDER BY remind_at", (now or _now(),)).fetchall()
    return [_row_to_task(r) for r in rows]


def mark_reminder_sent(task_id):
    with _connect() as conn:
        conn.execute("UPDATE tasks SET remind_sent_at=? WHERE id=?", (_now(), _norm(task_id)))


def start_task(task_id):
    return update_task(task_id, status="in_progress")


def complete_task(task_id):
    return update_task(task_id, status="done")


def hold_task(task_id):
    return update_task(task_id, status="blocked")


def add_note(task_id, text):
    task_id = _norm(task_id)
    with _connect() as conn:
        if not conn.execute("SELECT 1 FROM tasks WHERE id=?", (task_id,)).fetchone():
            raise ValueError(f"no such task: {task_id}")
        conn.execute("INSERT INTO notes (task_id,ts,text) VALUES (?,?,?)", (task_id, _now(), text))
        conn.execute("UPDATE tasks SET updated_at=? WHERE id=?", (_now(), task_id))


def attach_link(task_id, kind, ref):
    task_id = _norm(task_id)
    if kind not in VALID_LINK_KINDS:
        raise ValueError(f"bad link kind: {kind}")
    with _connect() as conn:
        if not conn.execute("SELECT 1 FROM tasks WHERE id=?", (task_id,)).fetchone():
            raise ValueError(f"no such task: {task_id}")
        conn.execute(
            "INSERT OR IGNORE INTO task_links (task_id,kind,ref) VALUES (?,?,?)", (task_id, kind, ref)
        )


# ---- reads --------------------------------------------------------------

def get_task(task_id):
    task_id = _norm(task_id)
    with _connect() as conn:
        row = conn.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
    return _row_to_task(row) if row else None


def list_tasks(status="open", project=None, limit=50):
    q = "SELECT * FROM tasks WHERE 1=1"
    args = []
    if status:
        q += " AND status=?"
        args.append(status)
    if project:
        q += " AND project=?"
        args.append(project)
    q += " ORDER BY sort_order IS NULL, sort_order, created_at ASC LIMIT ?"
    args.append(limit)
    with _connect() as conn:
        rows = conn.execute(q, args).fetchall()
    return [_row_to_task(r) for r in rows]


def _notes(conn, task_id):
    rows = conn.execute(
        "SELECT ts,text FROM notes WHERE task_id=? ORDER BY id ASC", (task_id,)
    ).fetchall()
    return [dict(r) for r in rows]


def _links(conn, task_id):
    rows = conn.execute(
        "SELECT kind,ref FROM task_links WHERE task_id=? ORDER BY kind", (task_id,)
    ).fetchall()
    return [dict(r) for r in rows]


def search_tasks(query, limit=20):
    with _connect() as conn:
        rows = conn.execute(
            "SELECT * FROM tasks WHERE status!='done' AND title LIKE ?"
            " ORDER BY sort_order IS NULL, sort_order, created_at ASC LIMIT ?",
            (f"%{query}%", limit),
        ).fetchall()
    return [_row_to_task(r) for r in rows]


def delete_task(task_id):
    task_id = _norm(task_id)
    with _connect() as conn:
        conn.execute("DELETE FROM notes WHERE task_id=?", (task_id,))
        conn.execute("DELETE FROM task_links WHERE task_id=?", (task_id,))
        cur = conn.execute("DELETE FROM tasks WHERE id=?", (task_id,))
        return cur.rowcount > 0


def merge_tasks(survivor_id, absorbed_ids, title=None, next_action=None):
    """Fold absorbed tasks into survivor in one transaction: notes and links move over,
    a 'Merged from' note records the old ids, absorbed rows are hard-deleted.
    Returns the list of absorbed ids actually merged."""
    sid = _norm(survivor_id)
    aids = [a for a in dict.fromkeys(_norm(a) for a in absorbed_ids) if a != sid]
    with _connect() as conn:
        if not conn.execute("SELECT 1 FROM tasks WHERE id=?", (sid,)).fetchone():
            raise ValueError(f"no such task: {sid}")
        found = [a for a in aids if conn.execute("SELECT 1 FROM tasks WHERE id=?", (a,)).fetchone()]
        now = _now()
        for a in found:
            conn.execute("UPDATE notes SET task_id=? WHERE task_id=?", (sid, a))
            conn.execute(
                "INSERT OR IGNORE INTO task_links (task_id,kind,ref)"
                " SELECT ?,kind,ref FROM task_links WHERE task_id=?", (sid, a))
            conn.execute("DELETE FROM task_links WHERE task_id=?", (a,))
            conn.execute("DELETE FROM tasks WHERE id=?", (a,))
        sets, vals = ["updated_at=?"], [now]
        for col, v in (("title", title), ("next_action", next_action)):
            if v:
                sets.append(f"{col}=?")
                vals.append(v)
        conn.execute(f"UPDATE tasks SET {','.join(sets)} WHERE id=?", vals + [sid])
        if found:
            conn.execute("INSERT INTO notes (task_id,ts,text) VALUES (?,?,?)",
                         (sid, now, f"Merged from: {', '.join(found)}"))
    return found


def get_resume_context(task_id):
    """Assemble everything needed to resume a task. Deterministic — no LLM.
    The calling Claude reads this packet and continues the work."""
    task_id = _norm(task_id)
    with _connect() as conn:
        row = conn.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
        if not row:
            return None
        task = _row_to_task(row)
        task["notes"] = _notes(conn, task_id)
        task["links"] = _links(conn, task_id)
    return task


if __name__ == "__main__":
    init_db()
    print("db initialized at", DB_PATH)
