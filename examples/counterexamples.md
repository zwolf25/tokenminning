# Counterexamples: Where It Did Not Work

Every other page here reports a saving. This one collects the cases from the same setup where the result was zero, was wrong, or was retracted. Read it before copying a technique: it shows which checks failed and what they cost.

> **Method / Reproduce**
> - **Data source:** the author's own Claude Code history and the case studies linked in each row. Nothing here is new data.
> - **Sample and date:** one setup, cases from 2026-07 to 2026-12. The counts quoted are the ones in the linked pages.
> - **Measured vs estimated:** each number is copied from its linked page, which says whether it was measured or estimated. This page adds no figures.
> - **Reproduce:** run the matching tool in [`tools/`](../tools) on your own transcripts. A different setup may well get a different answer; that is the point of sending yours (see the end).

## No saving found

| Case | What was expected | What the data showed | Lesson |
|---|---|---|---|
| [`loop-detect`](../tools/loop-detect) hook | Catch blind retry loops and save the tokens they burn | 0 runs of 3 or more identical consecutive calls in 300 transcripts (13,753 tool calls). Behavior in headless and subagent sessions has not been tested. | Count the failure before installing the guard. We kept the hook as a cheap guard and label it "no measured gain". |
| Retrieval search ([Evaluate Before Adopting](evaluate-before-adopting.md), [`retrieval-gaps`](../tools/retrieval-gaps)) | Vector search would fix missed lookups | The setup's own miss log read "(none yet)" 76 days after it was created, and the scan found 0 voiced misses in 3,306 messages. Nothing was installed. | A zero means "no voiced misses", not "no misses". A silent miss is invisible to this check. |
| LLMLingua prompt compression ([RTK & LLMLingua Evaluation](rtk-llmlingua-evaluation.md)) | Shrink prompts further | Rejected as the wrong use case. Three other repos were skipped for license, redundancy or a gated skill. | Rejecting a tool after reading its source is a result, not a skipped task. |
| A scheduled metrics snapshot ([Scheduled Pull over MCP](scheduled-pull-over-mcp.md)) | The same read savings as the other three groups | No live baseline existed in the transcripts, so there was no gap to measure. The group was reported as dropped. | When there is nothing to compare against, make no claim. |

## A saving that depended on where you stopped counting

[Evaluate Before Adopting](evaluate-before-adopting.md) reports one skill as about -89% per run counting the follow-up chat, and about +9% counting only the run itself. The upper bound read as a large saving and the strict bound showed none. The likely cause is that the "before" runs were followed by long chat. That is an inference, not traced run by run. Fix the pass bar and the counting window before the data arrives.

## Claims we got wrong and corrected

| Claim | Correction | Release |
|---|---|---|
| A `PostToolUse` hook failed because of a Claude Code bug. | The bug was our own payload. For Bash, `updatedToolOutput` must be an object `{stdout, stderr, interrupted}`; a bare string is silently ignored. | v0.9.9 |
| `honey-usage` was "47% off from stale pricing". | A guess. Re-measured: totals differ from `ccusage` by 7.8%, and one cause is proven (1-hour cache writes billed at 2x, priced at 1.25x). The rest is unexplained. | v0.9.10 |
| A skill inventory found 343 skills, 31 scraping skills and 48 duplicate names. | It walked the plugin cache, not what loads. Counting enabled plugins only gave 290 skills, 6 scraping skills (plus 1 synced entry) and at least 8 duplicate names. Three recommendations were retracted and body splitting was re-rated from medium to under 1%. See [Count What Loads](count-what-loads.md). | v0.12.0 |

## Send yours

If a technique here did not work on your setup, or worked better than reported, open a Discussion under Counterexamples with the number and how you counted it. See [CONTRIBUTING](../CONTRIBUTING.md).
