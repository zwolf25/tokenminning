# Case Study: A Headless Sizing Job — One Call, No Tools, No Cheap-First Step

> **Method / Reproduce**
> - **Data source:** The job's own per-record decision files (cost, model, action) and daily run logs; a 20-ticket benchmark run before the switch.
> - **Sample and date:** 70 costed production records from 8 daily runs, 2026-11-30 to 2026-12-07; the baseline is 161 records since 2026-11-21.
> - **Measured vs estimated:** Measured: cost per record as reported by the CLI, errors per run, records per step. The "before" figure is blended across steps, so the 6x is not a controlled comparison. Quality is compared against earlier recorded decisions, which are not ground truth. Tracker writes were read back for 3 of the 70 records.
> - **Reproduce:** No tool is shipped. Sum the cost field in your own job's decision logs per step and compare with your pre-change per-record cost.

## The Problem
A scheduled job sizes backlog tickets unattended: a t-shirt size, a confidence figure, an effort estimate in weeks, and a verdict on whether the ticket is routine maintenance. It ran as an agent with file-reading tools and a cheap first step (Haiku) that screened tickets before a Sonnet pass sized them.

Measured over 161 production sizing records since 2026-11-21, it cost about **$0.57 per record** (about $92 as reported by the CLI). That figure is blended across the job's step types, and it was the number to beat.

## The Approach
Three changes, each one a deletion:

1. **One call instead of an agent loop.** The method and a few condensed examples moved into the system prompt, and the ticket went in as the user message. The call runs headless with no tools, no MCP servers, no settings sources and no slash commands, so nothing is loaded that the call cannot use and there are no tool turns to pay for.
2. **Validate outputs in code, not in a second model.** Size, confidence and effort are checked against allowed values and ranges. Scope and rationale are length-capped. A bad response fails the one record, not the run.
3. **Drop the cheap-first step.** See the test below: once the expensive step was simple, the cheap screen no longer paid for itself.

The job stays unattended by design. The low stakes ("not maintenance" is an acceptable answer when in doubt) are what made the simple design acceptable. Pause switches, multi-vote checks and fallback chains were considered and dropped for the same reason.

## Results
Pre-change benchmark: 20 tickets, single-call Sonnet, about $0.13 per ticket (about $0.04 with a warm prompt cache).

Production since the change, 8 daily runs from 2026-11-30 to 2026-12-07, 70 costed records, **0 errors** in any run:

| Step | Records | Cost per record |
|---|---|---|
| Sizing | 29 | $0.085 |
| To Do triage | 21 | $0.097 |
| Concept review | 20 | $0.080 |
| **All steps** | 70 | **$0.087** |

The job costs about $0.80 a day for 10 records. Against the blended $0.57 baseline that is roughly a **6x drop** per record. Treat it as blended before against per-step after, not a controlled comparison: the before and after samples are different tickets, and no per-step baseline was pulled.

## The Cheap-First Test
A cheap model screening before an expensive one is the usual way to cut cost. Here it did not hold up once the expensive step was simplified. Both rows are from the 20-ticket benchmark:

| Setup | Cost per ticket, gated (Haiku first) | Cost per ticket, Sonnet only | Matches recorded verdict (gated / Sonnet only) | Tickets Haiku decided alone |
|---|---|---|---|---|
| Single call, no tools | $0.163 | $0.134 | 15 and 15 of 20 | 3 of 20 |
| With tools | $0.444 | $0.470 | 17 and 16 of 20 | 6 of 20 |

With tools, the gate saved about 5%. With a single call it cost about 22% more, because Haiku decided only 3 of 20 tickets alone and the other 17 paid for both calls. The lesson is narrower than "cheap-first never works": **re-test whether the cheap step still pays after you simplify the expensive one.** Its break-even moved when the expensive call got cheaper.

## The Quality Tradeoff
This is not equal quality. Old step (Haiku screen, rerun) against the new single Sonnet call, 20 tickets:

| Measure | Old | New |
|---|---|---|
| Same maintenance verdict as recorded | 18 | 15 |
| Exact size match | 11 | 13 |
| Within one size | 20 | 20 |
| Tickets judged maintenance-sized | 10 | 5 |

The new call agrees less on the maintenance verdict and calls fewer tickets maintenance. In production, 4 of 29 sizing records (14%) were moved out as maintenance, against 2 of 10 (20%) on the first run, so the direction holds on a small sample.

Limits on that table:
- The recorded decisions are not ground truth. They were made by earlier runs, and some came from the old Haiku step, which may favor the old setup in this comparison.
- The old Haiku step agreed with its own earlier verdict only 10 of 16 times on rerun, so the baseline itself is noisy.
- Nobody re-sized the 70 production tickets by hand.

Accepted because the job is low stakes and errors fall on the conservative side. If wrong sizes were costly, this table would be the reason not to ship it.

## What Was Not Measured
- Whether every tracker write succeeded. A hand spot-check of 3 recent records found one with the expected comment (size, confidence, effort) and status change matching the logged decision, one "kept" record with correctly no write, and one moved to the backlog with a status change matching the run and no comment, which is what the code does for that route (it comments only when archiving, icebox-ing or moving a maintenance-sized ticket to Concept). That is a spot-check, not an audit: the other 67 records were not read back.
- Quality against a human-sized ground truth.
- Savings in dollars over a full month. The 8-day window is the evidence, not a forecast.

## Reusable Pattern
Unattended batch step → one call with the method in the system prompt → code validates the output → measure the cheap-first gate again whenever the expensive step changes.

Applies to any scheduled job where the model's task is a bounded judgment on one item at a time.
