# scheduled-pull

Three small patterns for moving repeated reads out of the model and into a scheduled script. Zero dependencies (Python 3 stdlib), local, no model tokens. Extracted from the [Scheduled Script Pull over Live MCP Reads](../../examples/scheduled-pull-over-mcp.md) case study.

```bash
python3 scheduled-pull.py archive cli/cli OUTDIR            # issues -> one grep-able markdown file
python3 scheduled-pull.py gate STATE URL_OR_FILE...         # changed pages -> STATE/queue.json + unified diffs
python3 scheduled-pull.py gate-done STATE URL_OR_FILE...    # after the agent handled them
python3 scheduled-pull.py digest STATE FEED_URL_OR_FILE     # new feed items -> STATE/digest-queue.md
python3 scheduled-pull.py --self-test
```

Run them from cron or launchd. The agent reads the output, never the source.

- **archive:** fetches issues from a public GitHub-style API (no auth, 60 requests an hour, 10 pages of 100) and writes `OUTDIR/<owner>_<repo>.md`. The agent runs `grep` on it. Bodies are cut at 600 characters.
- **gate:** hashes each page body (line endings and trailing spaces normalized). Unchanged pages cost nothing. A changed page gets a unified diff, and the queue entry gives its size next to the page size, so the agent reads the diff unless the diff is most of the page. State only advances on `gate-done`, so a failed run re-queues.
- **digest:** one line per feed item not seen before (RSS or Atom). An empty `digest-queue.md` means the agent has nothing to read.
- A local file path works anywhere a URL does, which is how the self-test runs offline.
- Not included: auth, retries, scheduling, and any judgment about what a diff means.

Try it on public data:

```bash
python3 tools/scheduled-pull/scheduled-pull.py digest /tmp/sp https://github.com/cli/cli/releases.atom
python3 tools/scheduled-pull/scheduled-pull.py gate /tmp/sp https://raw.githubusercontent.com/cli/cli/trunk/README.md
```
