"""Regenerate the fake transcripts and ccusage file used by the tool demos (stdlib, seeded, no real data)."""
import json, os, random

random.seed(7)
HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = "demo-model"


def turn(i, ctx, task=None):
    content = [{"type": "tool_use", "name": "mcp__tasks__get_task", "input": {"task_id": task}}] if task else []
    usage = {"input_tokens": 200, "cache_read_input_tokens": ctx, "cache_creation_input_tokens": 500, "output_tokens": random.randint(300, 900)}
    return json.dumps({"type": "assistant", "message": {"id": f"m{i}", "model": MODEL, "content": content, "usage": usage}}) + "\n"


# (session, [(turns, context size), ...], task id or None): later phases carry more context
SESSIONS = [
    ("s1", [(120, 60_000), (30, 110_000)], "docs1"),
    ("s2", [(90, 70_000), (60, 130_000), (40, 320_000)], "api2"),
    ("s3", [(60, 90_000), (110, 340_000)], "api2"),
    ("s4", [(80, 65_000)], None),
]
os.makedirs(f"{HERE}/transcripts/demo-project", exist_ok=True)
n = 0
for name, phases, task in SESSIONS:
    with open(f"{HERE}/transcripts/demo-project/{name}.jsonl", "w") as f:
        for count, ctx in phases:
            for _ in range(count):
                n += 1
                f.write(turn(n, ctx + random.randint(-5_000, 5_000), task if n % 40 == 0 else None))
        if task:
            f.write(turn(n + 1, 60_000, task))  # ensure the task id appears at least once
            n += 1
json.dump({"daily": [{"date": "2026-01-01", "modelBreakdowns": [{"modelName": MODEL, "cost": 48.0}]}]}, open(f"{HERE}/ccusage.json", "w"), indent=1)
