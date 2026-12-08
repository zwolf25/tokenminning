# Case Study: Unattended Runs That Never Finished

**Question:** Do scheduled Claude Code runs actually finish, or do they sit waiting for a person?

**Result:** 33 scheduled sessions (2026-09-18 to 2026-11-27) ended on a rejected permission prompt. In the transcripts still on disk, that is 32 of 57 scheduled sessions. Median wait: 49 minutes. Cost: about 2.6M relative units.

**Fix:** none engineered. I removed the schedules and run the jobs by hand. There is no measured saving, only an avoided loss.

> **Method / Reproduce**
> - **Data source:** The author's local Claude Code transcripts, one saved row per stalled scheduled session.
> - **Sample and date:** 33 stalled sessions, 2026-09-18 to 2026-11-27; recounted 2026-12-07 on one machine; share of sessions counted 2026-12-08.
> - **Measured vs estimated:** Measured: session counts and wait times. Units are relative (input 1, cache-read 0.1, cache-write 1.25, output 5) and an upper-bound estimate, not dollars. No saving is claimed: the fix was removing the schedules.
> - **Reproduce:** No tool is shipped. Apply the criterion in the Method section to your own transcripts: scheduler-started session whose last tool result is a rejected permission prompt.

---

## Method

Scheduled sessions run without a person at the keyboard. A tool call that needs approval has nobody to approve it. I scanned the local transcripts (`~/.claude/projects/**/*.jsonl`) for scheduled-task sessions whose last tool result was a rejected permission prompt.

- **Criterion:** session started by the scheduler, last tool result is a rejected permission prompt.
- **Wait:** time from the prompt to the session's last event.
- **Cost:** relative units, not dollars (input 1, cache-read 0.1, cache-write 1.25, output 5), taken as the upper-bound estimate (`units_upper`) saved per run.
- **Check:** one row per run is saved, so the counts can be recomputed and the list is auditable.

## Result

| | Value |
|:---|---:|
| Stalled runs | 33 |
| Share of scheduled sessions still on disk | 32 of 57 |
| Date range | 2026-09-18 to 2026-11-27 |
| Of those, 2026-11-06 to 11-27 | 28 runs, about 2.1M units |
| Total units | about 2.63M |
| Median wait | 49 minutes |
| Stalled runs after the schedules were removed (11-29) | 0 so far |

One of the 33 transcripts is no longer on disk, so it is left out of the share. In the other 32, no file edit tool succeeded before the stall, and the only successful shell command listed folders.

Causes seen: a shell command with no allow rule (a gate script run as step 0), and folder cleanup that stalled on ad hoc shell commands.

## What this does and does not show

- It shows spend and time lost. It does not show a saving: the fix was deleting the schedules, so there is no "after" run to compare.
- Units are relative and the counts come from one machine. The pattern is the finding, not the exact number.
- "Zero since 11-29" is only 8 days. It is consistent with the fix, not proof.

## Reusable check

For any unattended Claude Code job, list its recent sessions and ask: did the last tool result end in a rejected prompt?

1. Give every command a scheduled job runs an allow rule, or do not schedule it.
2. Untested idea: make the job fail fast when a prompt is rejected, instead of waiting.
3. Review the finished/stalled ratio after the first week of any new schedule.

Related: [Cost Attribution to Tasks](cost-attribution-to-tasks.md), [Evaluate Before Adopting](evaluate-before-adopting.md).
