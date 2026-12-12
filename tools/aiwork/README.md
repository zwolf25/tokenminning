# aiwork: a small task store for Claude

A local SQLite task list that Claude reads and writes through an MCP server. Use it to park unfinished work with only the context you need, set reminders, and resume later. No LLM inside, no network, Python standard library plus the `mcp` package.

## Files

| File | Role |
|------|------|
| `store.py` | Schema and all reads and writes. The single source of truth for the contract below |
| `mcp_server.py` | MCP server, 14 tools |
| `remind_time.py` | Parses `in 2h`, `tomorrow 9am`, `fri 3pm`, `2026-10-25 14:30` into UTC |
| `cli.py` | Debug CLI. `python3 cli.py todos` prints the open list |
| `test_store.py`, `test_remind_time.py` | Plain-assert checks. Run each with `python3` |

## Install

```bash
pip install mcp
claude mcp add --scope user aiwork -e AIWORK_DB=$HOME/.aiwork/tasks.db -- python3 /path/to/tools/aiwork/mcp_server.py
```

Restart Claude Code. A running session keeps the tool list from when it connected.

## Configuration

| Variable | Default | Effect |
|----------|---------|--------|
| `AIWORK_DB` | `tasks.db` next to `store.py` | Path of the SQLite file. Use a local disk path, not a synced folder: SQLite WAL files and cloud sync produce conflict copies |
| `AIWORK_TZ` | `America/New_York` | Time zone for reminder input such as `tomorrow 9am` and for `cli.py` display. Stored values are always UTC |

## Reminders: stored, not delivered

`set_reminder` stores `remind_at` (UTC), `remind_msg` and `remind_sent_at`. Nothing in this package fires them. To get a ping, run your own notifier that polls `store.due_reminders()` and calls `store.mark_reminder_sent(id)` after sending. "Gone off" is also derivable from `remind_at <= now`, which is how a UI can flag a task without a daemon.

## Schema contract

Every writer of this database must follow the same rules. A second writer (for example a desktop app) is safe only if it keeps them.

- Table `tasks`: `id`, `title`, `status`, `project`, `next_action`, `ai_summary`, `context_json`, `created_at`, `updated_at`, plus nullable `sort_order REAL`, `remind_at`, `remind_msg`, `remind_sent_at`. The last four are added by guarded `ALTER TABLE` in `store.init_db`.
- Tables `notes` and `task_links` hold history and links. `id_seq` hands out mnemonic ids and is never reused after a delete.
- `status` is one of `open` (New), `in_progress`, `blocked` (On-Hold), `done`.
- Moving a task to `done`, by any path, clears `remind_at`, `remind_msg` and `remind_sent_at`.
- Changing `remind_at` resets `remind_sent_at` to NULL, so the reminder fires again. Do not resend an unchanged `remind_at`.
- Order is `ORDER BY sort_order IS NULL, sort_order, created_at`.
- Open with WAL and `busy_timeout=5000`, keep transactions short.

`test_store.py` builds a fixture DB through `store.py`. Reuse it to test any other writer against the same rules.

## MCP tools

`create_task`, `update_task`, `start_task`, `hold_task`, `complete_task`, `set_reminder`, `clear_reminder`, `delete_task`, `merge_tasks`, `list_tasks`, `get_task`, `add_note`, `attach_link`, `get_resume_context`.

`delete_task` and `merge_tasks` are irreversible. Have your Claude skill confirm with you first.
