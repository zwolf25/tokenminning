# Case Study: Scheduled Script Pull over Live MCP Reads

> **Method / Reproduce**
> - **Data source:** The author's raw Claude Code transcripts (`~/.claude/projects/**/*.jsonl`) and one working directory of scheduled export scripts (private).
> - **Sample and date:** About 30 scheduled pulls; transcripts to 2026-12-22. Tool calls are paired with their results and counted in characters, then divided by 3.5 for a token estimate.
> - **Measured vs estimated:** Measured: result sizes per read. Estimated: tokens (characters / 3.5). Not measured: matched question-for-question comparisons, quality of what a digest drops, and re-reads in later turns. Small samples are flagged.
> - **Reproduce:** [`tools/scheduled-pull`](../tools/scheduled-pull) runs the three patterns on public data. The transcript measurement itself needs your own transcripts.

## The Problem

An agent that reads a source live through an MCP server pays for every read, every time, including the tail: the one call that returns 25,000 characters. A source you read again and again is a batch job in disguise.

This is standard ETL practice, not a new idea. What was missing was the agent-token measurement. The rule that came out of it: **repeated reads go to a scheduled pull; writes and rare one-off reads use MCP.**

I inventoried about 30 recurring pulls and sorted them by pattern. Three kept a measurable gap.

## Scenario 1: Archive, then grep (issue tracker)

A scheduled export writes one markdown archive per project. The agent greps it instead of calling the tracker.

| Read | Calls | Median | Mean | p90 |
|---|---:|---:|---:|---:|
| Live MCP, get one issue | ~20 | ~570 tokens | ~2.2k | ~7k |
| Live MCP, search | ~10 | ~565 tokens | ~2.1k | ~1.9k |
| Archive, grep | ~200 | ~540 tokens | ~880 | ~2.1k |

Medians tie. The gap is the tail: live reads average about 2.4x the archive's and the biggest was ~24,000 characters. Since November the archive took about 200 reads against about 30 live.

The claim that holds up is **bounded, predictable read size**, not a percentage saving. The live sample is small, each call answered a different question, and the live side's tool-schema load and extra round trip are not counted.

## Scenario 2: Scheduled fetch with a change gate (wiki pages and public web pages)

A scheduled job fetches pages, stores a content hash, and queues only pages whose hash changed, with a unified diff. The change-gate mechanics are in [Incremental Wiki Refresh](incremental-wiki-refresh.md); this is the read-size evidence.

| Read | Calls | Median |
|---|---:|---:|
| Live MCP, get one wiki page | ~40 | ~2.4k tokens |
| Local export, read whole | ~150 | ~2.4k tokens |
| Local grep or diff on the export | ~1,400 | ~640 tokens |
| Live web fetch of a public page | ~200 | ~2.3k tokens (p90 ~10.8k) |
| Monitor output (watch queue, diff) | ~170 | ~265 tokens (Bash) |

- **A local copy alone saves nothing** if the agent reads whole pages: 2.4k tokens either way.
- **The saving is the change gate.** Reading a diff or grepping the copy is about 3.8x smaller at the median for the wiki, and about 8x smaller per read for the public-page monitor. The live API has no "what changed" call, so the true counterfactual (re-fetch to find out) costs more than these numbers show.
- With nothing new, the queue is empty and the agent reads nothing.

Caveats: the live fetches were mostly ad hoc research, not monitoring, so the public-page comparison is not matched. The ~1,400 count includes the pipeline's own runs.

## Scenario 3: Queue plus digest (call records and evidence streams)

A scheduled job pulls raw records, distils each into a short digest, and queues only the new ones. The agent reads the queue, not the raw records.

| | Files | Total | Median per file |
|---|---:|---:|---:|
| Raw export | ~1,600 | ~160 MB | ~27k tokens |
| Digest | ~1,600 | ~40 MB | ~5.5k tokens |

About 4.9x smaller per record. The agent opened raw files about 25 times and digests about 270 times. The queues are empty today, which is the strongest case: a week with no news costs zero tokens.

Caveats: this is a file-size ratio, not an observed agent cost, because the history holds no live source to compare against. A digest is lossy and I have not measured what it drops.

## What did not hold up

A fourth group, scheduled metrics snapshots where the script does the counting, had no live baseline in the transcripts: those pulls were scripted from the start. There is no measured gap, so no claim. Its real argument is correctness (the model never counts), which needs a controlled test, not a transcript count.

## Takeaway

Move a read to a schedule when you repeat it, and make the script do the deciding: the archive keeps reads small, the hash gate hands over only the diff, and the queue gives the agent nothing when nothing is new. Keep MCP for writes and one-off reads. Measure first: one of four groups showed no gap.
