#!/usr/bin/env python3
"""AI Work OS — MCP server. Exposes the task store to Claude. Makes ZERO Anthropic API calls:
the Claude session that invokes these tools IS the LLM layer. get_resume_context assembles a
packet deterministically; Claude reads it and reasons for free."""
from mcp.server.fastmcp import FastMCP

import remind_time
import store

store.init_db()
mcp = FastMCP("aiwork")


@mcp.tool()
def create_task(title: str, project: str = "", next_action: str = "") -> str:
    """Create a task. Returns the new mnemonic task id (e.g. 'buy milk' -> 'bm1')."""
    return store.create_task(title, project=project or None, next_action=next_action or None)


@mcp.tool()
def update_task(
    task_id: str,
    title: str = "",
    status: str = "",
    project: str = "",
    next_action: str = "",
    ai_summary: str = "",
) -> str:
    """Update fields on a task. Only non-empty args are applied.
    status must be one of: open, in_progress, done, blocked (blocked = On-Hold)."""
    fields = {}
    if title:
        fields["title"] = title
    if status:
        fields["status"] = status
    if project:
        fields["project"] = project
    if next_action:
        fields["next_action"] = next_action
    if ai_summary:
        fields["ai_summary"] = ai_summary
    if not fields:
        return "nothing to update"
    return "updated" if store.update_task(task_id, **fields) else "not found"


@mcp.tool()
def start_task(task_id: str) -> str:
    """Start a task — move it to in_progress."""
    return "in_progress" if store.start_task(task_id) else "not found"


@mcp.tool()
def complete_task(task_id: str) -> str:
    """Mark a task done."""
    return "done" if store.complete_task(task_id) else "not found"


@mcp.tool()
def hold_task(task_id: str) -> str:
    """Put a task on hold (status: blocked, displayed as On-Hold)."""
    return "blocked" if store.hold_task(task_id) else "not found"


@mcp.tool()
def set_reminder(task_id: str, when: str, message: str = "") -> str:
    """Set (or replace) a one-shot reminder on a task. `when` is local time (AIWORK_TZ, default America/New_York):
    'in 2h', 'tomorrow 9am', 'fri 3pm', or '2026-10-25 14:30'. `message` says what to do then.
    Stored only: delivery needs your own notifier (see README). Cleared on done."""
    try:
        at = remind_time.parse_when(when)
    except ValueError as e:
        return f"error: {e}"
    return f"reminder set for {at}" if store.set_reminder(task_id, at, message) else "not found"


@mcp.tool()
def clear_reminder(task_id: str) -> str:
    """Remove a task's reminder (also dismisses one that has already gone off)."""
    return "cleared" if store.clear_reminder(task_id) else "not found"


@mcp.tool()
def delete_task(task_ids: list[str]) -> dict:
    """Hard-delete tasks (with their notes and links) by exact id. Irreversible: confirm with the
    user first."""
    deleted = [t for t in task_ids if store.delete_task(t)]
    return {"deleted": deleted, "not_found": [t for t in task_ids if t not in deleted]}


@mcp.tool()
def merge_tasks(survivor_id: str, absorbed_ids: list[str], title: str = "", next_action: str = "") -> dict:
    """Merge absorbed tasks into survivor in one call: their notes and links move to the survivor,
    a 'Merged from' note lists their ids, and the absorbed tasks are hard-deleted. Non-empty title /
    next_action replace the survivor's. Irreversible: confirm the combined text with the user first."""
    merged = store.merge_tasks(survivor_id, absorbed_ids, title=title or None, next_action=next_action or None)
    return {"survivor": survivor_id, "merged": merged}


@mcp.tool()
def list_tasks(status: str = "open", project: str = "", limit: int = 50) -> list:
    """List tasks, oldest first (by created_at). status='' returns all statuses."""
    return store.list_tasks(status=status or None, project=project or None, limit=limit)


@mcp.tool()
def get_task(task_id: str) -> dict:
    """Get a single task by id."""
    return store.get_task(task_id) or {"error": "not found"}


@mcp.tool()
def add_note(task_id: str, text: str) -> str:
    """Append a timestamped note to a task's history."""
    store.add_note(task_id, text)
    return "noted"


@mcp.tool()
def attach_link(task_id: str, kind: str, ref: str) -> str:
    """Link an artifact to a task. kind: handoff, doc, file, session, url."""
    store.attach_link(task_id, kind, ref)
    return "linked"


@mcp.tool()
def get_resume_context(task_id: str) -> dict:
    """Assemble the full resume packet for a task — metadata, all notes, all linked artifacts,
    and the last ai_summary. Read this to continue long-running work without re-explaining."""
    ctx = store.get_resume_context(task_id)
    return ctx or {"error": "not found"}


if __name__ == "__main__":
    mcp.run()
