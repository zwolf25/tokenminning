# Changelog

One entry per release, newest first. Not a log of every commit — see git history for that.

## v0.12.2 — 2026-12-25

- README reorganized so the first screen says what the repo is and shows it running. The tagline is now a plain sentence, the Before/After and Quick Start come before "Why Tokenminning?", and the nav links Quick Start and [Counterexamples](examples/counterexamples.md).
- Badges cut from six to three (CI status, latest release, license). The stars, commits per month, last commit, "PRs welcome" and Medium badges were removed; Medium stays linked in the nav.
- Removed the "Tooling Measured Results" table, which restated illustrative figures already in case studies 6 to 8 with their Method / Reproduce boxes, and five Technique Guides rows that duplicated case studies. No case-study page changed.

## v0.12.1 — 2026-12-25

- Added [Counterexamples: Where It Did Not Work](examples/counterexamples.md): the zero-saving and retracted results from this repo in one place (`loop-detect` found 0 loops in 13,753 calls, retrieval search had 0 voiced misses in 3,306 messages, LLMLingua rejected, one group with no baseline, the -89% vs +9% counting trap, and three corrected claims). It adds no new figures.
- Added a Privacy section to the README: which tools print aggregates, that `retrieval-gaps` prints excerpts of your messages, and which tools touch the network (`scheduled-pull`, and `anydoc_to_md.py` through `uv`).
- Added fake fixtures and a one-line demo for [`skill-usage`](tools/skill-usage) and [`retrieval-gaps`](tools/retrieval-gaps), in the README Quick Start and in CI. Every tool that reads transcripts now runs without your own data.
- `loop-detect` now prints one stderr line, once, when `jq` is missing, instead of doing nothing silently; the self-test covers it. Its README now says it is untested in headless and subagent sessions.

## v0.12.0 — 2026-12-22

- Added the case study [Count What Loads, Not What Is Installed](examples/count-what-loads.md): a skill inventory that walked the plugin cache reported 343 skills, 92.8K description characters, 31 scraping skills and 48 duplicate names. Counting only enabled plugins and the skills each marketplace entry declares gave 290, 65.0K, 6 (plus 1 synced entry) and at least 8 names actually listed twice (28 flagged after the fix; an estimated 100 tokens in total). Three recommendations were retracted, and body splitting was re-rated from medium to under 1% because bodies load only on invocation.
- The same case reports that the earlier savings rounds failed the pre-written pass bar or had too few runs, and that the largest spender's cost was mostly follow-up chat (about 10.7M strict against 45M upper bound), which a script cannot remove. No saving is claimed for the new helper scripts; the recheck is scheduled.

## v0.11.0 — 2026-12-22

- Added the case study [Scheduled Script Pull over Live MCP Reads](examples/scheduled-pull-over-mcp.md): repeated reads go to a scheduled pull, and writes and rare one-off reads stay on MCP. Standard ETL practice; the contribution is the agent-token measurement from real transcripts. Live reads had a roughly 3x heavier tail than a local archive. A change gate or a digest queue made reads about 4-8x smaller, and a quiet week costs nothing. One of four groups showed no gap and is reported as dropped.
- Added [`tools/scheduled-pull`](tools/scheduled-pull): one standard-library script with three patterns (`archive` issues into a grep-able file, `gate` pages into a hash-and-diff queue, `digest` feeds into an empty-when-quiet queue). Runs on public data; the self-test is offline.
- CI now runs the scheduled-pull self-test.

## v0.10.0 — 2026-12-11

- Added [`tools/aiwork`](tools/aiwork): a small local task store that Claude reads and writes through an MCP server (14 tools). Park unfinished work with just the context you need, attach notes and links, set a reminder, and resume later. It is the task-id source behind [Cost Attribution to Tasks](examples/cost-attribution-to-tasks.md). Standard library plus the `mcp` package, no LLM inside, no network.
- Configuration is two environment variables: `AIWORK_DB` (database path) and `AIWORK_TZ` (reminder time zone, default `America/New_York`). The README documents the schema rules every writer of the database must follow.
- Reminders are stored but not delivered. The README says so and shows where to plug in your own notifier.
- CI now runs the aiwork self-checks (`test_store.py`, `test_remind_time.py`).

## v0.9.11 — 2026-12-10

- Added a second case to [Evaluate Before Adopting](examples/evaluate-before-adopting.md): the same skill showed about -89% per run counting follow-up chat and about +9% counting only the run itself. Report both bounds, fix the pass bar before the data arrives, and check that one run is one run before taking a median.

## v0.9.10 — 2026-12-08

- Corrected the `honey-usage` finding in the [Honey/eso CCR case study](examples/honey-eso-ccr-evaluation.md). The "47% off from stale pricing" claim was a guess. Re-measured on Honey v1.4.0: totals differ from `ccusage` by 7.8%, and one cause is proven (1-hour cache writes billed at 2x, priced at 1.25x). Other gaps are unexplained.

## v0.9.9 — 2026-12-08

- Corrected the [Honey/eso CCR case study](examples/honey-eso-ccr-evaluation.md). It said a `PostToolUse` hook failed because of a Claude Code bug ([#68951](https://github.com/anthropics/claude-code/issues/68951)). The bug was our own payload: for Bash, `updatedToolOutput` must be the object `{stdout, stderr, interrupted}`, and a bare string is silently ignored. Re-tested on Claude Code 2.1.236: string ignored, object works. The recommendation to pipe through `eso crush` in the same command stands, now because it is simpler. Same correction in [visual-validation-pipeline](examples/visual-validation-pipeline.md) and the [visual-diff](tools/visual-diff) skill description.

## v0.9.8 — 2026-12-08

- Added `fixtures/`, a set of fake transcripts and a demo CLAUDE.md stack, plus a one-command demo for [claude-md-lint](tools/lint), [context-threshold](tools/context-threshold) and [cost-by-task](tools/cost-by-task). You can now run them without your own data, and CI runs the demos. `skill-usage` and `retrieval-gaps` still have none.
- README: a Quick Start that runs on the fake data in under a minute, and a Before/After section with an image ([SVG](resources/before-after.svg), plus a [1200x630 PNG](resources/before-after.png) for sharing). The numbers come from the demo files, not a real setup.
- Replaced the remaining organization-specific wording in the examples with generic terms.

## v0.9.7 — 2026-12-08

- Corrected [Stalled Unattended Runs](examples/stalled-unattended-runs.md): added the share of scheduled sessions that stalled (32 of 57 still on disk), replaced "no work done" with what was actually checked, and labelled the fail-fast advice as untested. Fixed the header line breaks.

## v0.9.6 — 2026-12-07

- Added [Headless Sizing Job](examples/headless-sizing-job.md) as Case Study 16: an unattended ticket-sizing job rebuilt as one no-tools call with the method in the system prompt, outputs validated in code and the cheap first step dropped. Cost fell from about $0.57 (blended) to $0.087 per record over 70 production records with 0 errors. The case study includes the cheap-first re-test (it cost 22% more once the main call was simplified) and the quality tradeoff (fewer maintenance verdicts, 15 vs 18 matches), and says what was not measured.
- Added [Stalled Unattended Runs](examples/stalled-unattended-runs.md) as Case Study 17: 33 scheduled sessions ended on a rejected permission prompt (about 2.6M relative units, 49-minute median wait). No saving is claimed; the fix was removing the schedules.
- Replaced organization-specific names and paths in the examples with neutral ones.

## v0.9.5 — 2026-11-19

- README results tables now match the case-study boxes: the document-processing and competitor-research figures (99%+) are labeled **illustrative** (back-of-envelope, never counted on real files) instead of "estimated". The Evidence legend gains that term, and a stale pointer to backlog item B-002 is replaced by a pointer to the Method / Reproduce boxes.

## v0.9.4 — 2026-11-19

- Every case study in [`examples/`](examples/index.md) now opens with a **Method / Reproduce** box: data source, sample and date, what is measured versus estimated, and how to re-check it. Case studies 6 (document processing) and 7 (web scraping) are labeled illustrative, because their figures were never counted on real files. Dates are the day each file was written where exact data windows were not recorded.
- [`BACKLOG.md`](BACKLOG.md): B-002 shipped.

## v0.9.3 — 2026-11-12

- README landing page is smaller (27 KB → 21 KB): the 15 case-study `<details>` blocks are now one table row each, with the full write-up in [`examples/`](examples/index.md).
- README "Real-World Results" and "Tooling Measured Results" gain an **Evidence** column (measured, estimated, single run, qualitative). The unsourced "100x faster", "100% tool consistency" and "100+ skills" claims are reworded or marked as observed, not measured, in the README, [`skill-tooling-pattern.md`](examples/skill-tooling-pattern.md) and [`examples/index.md`](examples/index.md).
- Quick Start is now three runnable steps built on [`claude-md-lint.py`](tools/lint/claude-md-lint.py), replacing a `grep` of private paths and two comment-only steps.
- [`BACKLOG.md`](BACKLOG.md): re-review adds seven items (B-007, B-008, B-017, B-018, B-027, B-028, B-029) and reprioritizes; five items shipped. GitHub topics and homepage are now set.

## v0.9.2 — 2026-11-02

- CI now runs every check on `macos-latest` as well as Ubuntu, so the macOS branches in `loop-detect` and `statusline` are tested.
- `tools/doc-convert/anydoc_to_md.py` now exits with the `uv run --with firecrawl-anydoc` command when `anydoc` is missing, instead of a `ModuleNotFoundError` traceback. Added a `--self-test` for that message, run in CI. It does not run a real AnyDoc conversion; the [README](tools/doc-convert/README.md) says so.

## v0.9.1 — 2026-11-02

- Added [`BACKLOG.md`](BACKLOG.md) — a living list of planned updates and improvements (33 items from a full review at v0.9.0, with IDs, priorities and maintenance rules), linked from the README and [CONTRIBUTING](CONTRIBUTING.md).

## v0.9.0 — 2026-10-26

- Added [`tools/loop-detect`](tools/loop-detect) — a `PreToolUse` hook that asks for confirmation on the 3rd identical tool call in a row, to catch retry loops (bash plus `jq`). No measured savings: zero such loops in the author's 13,753-call history. Includes a `--self-test`, run in CI.

## v0.8.1 — 2026-10-25

- Replaced the nine AI-generated PNGs in `resources/` (11.5 MB) with seven hand-built SVGs (48 KB) on one dark-card style, plus two Mermaid diagrams for the decision tree and before/after flow. Text is now real text, so a number change is an edit, not a regeneration. Fixed the typo ("Retrieval"), garbled labels and other-vendor logos in the old images, and removed the duplicated "Visual Reference" table. `ContextSurface` and the cover image now have alt text that states their point.

## v0.8.0 — 2026-10-25

- Added [`tools/retrieval-gaps`](tools/retrieval-gaps) — mines your own Claude Code transcripts for the times you had to point Claude at the right file ("it's in the X wiki", "you missed that"), so you can count real retrieval misses before building retrieval infrastructure. Python stdlib, local, no model tokens; includes a `--self-test`, run in CI. Extracted from the new [Evaluate Before Adopting](examples/evaluate-before-adopting.md) case study.

## v0.7.0 — 2026-10-22

- Added [`tools/skill-usage`](tools/skill-usage) — silent `PostToolUse` hook that logs one JSONL line per skill call, plus a stdlib Python report of calls, last-used date, and installed skills never or rarely used against the size of their always-loaded listing entry (measured in characters, not tokens). Extracted from the [Skill Tooling Pattern](examples/skill-tooling-pattern.md) setup. Includes a `--self-test`.

## v0.6.0 — 2026-10-17

- Added [`tools/statusline`](tools/statusline) — the context-size status line from the [Context-Length Threshold](examples/context-length-threshold.md) case study as a standalone script (bash plus `jq`): grey, amber at 60% of the compact window, red at or over it. Includes a `--self-test`, run in CI.
- Added [`tools/cost-by-task`](tools/cost-by-task) — Claude Code spend per task id, joined from your own transcripts and reconciled to `ccusage` (Python stdlib plus the `ccusage` CLI). Extracted from the [Cost Attribution to Tasks](examples/cost-attribution-to-tasks.md) case study; needs a task tracker exposed as MCP tools (set `--tool-prefix` and `--id-field`). Includes a `--self-test`, run in CI.
- Added [`tools/derived-stale`](tools/derived-stale) — content-hash staleness check for derived documents (Python stdlib, no dependencies): sidecar hash, 5% size materiality, a thin-source guard that keeps a `.prev` backup, and a peer-median thin check. Extracted from the [Stale Detection](examples/derived-doc-staleness.md) case study (output lint and weekly nudge not included). Includes a `--self-test`, run in CI.

## v0.5.2 — 2026-10-11

- Extended the [Context-Length Threshold](examples/context-length-threshold.md) case study with a portable status line script (context size against the auto-compact window, colored as it nears it) and a `ccusage` before/after audit recipe, including the pitfalls hit while measuring: `ccusage` reprices history, a cost-per-day drop is confounded by workload and model mix, and a cap on context does nothing for sessions that are long in turns rather than large in context.

## v0.5.1 — 2026-10-08

- Added [Incremental Wiki Refresh](examples/incremental-wiki-refresh.md) as Case Study 15: a content-hash gate, diff-first folding and a normalization fix for an export-and-fold pipeline. One measured run used about 121K fresh tokens for a whole session against a 565K baseline for the fold alone (single run, different queues).

## v0.5.0 — 2026-10-02

- `claude-md-lint` now reports resident size: a first `resident-size` row with total chars and approximate tokens (chars/4) across the stack, and chars per file on each `tier` row. This is the measurement behind the [CLAUDE.md Context Trim](examples/claude-md-context-trim.md) case study (32,157 to 25,365 bytes), which could previously only be counted by hand. `--self-test` covers it; see [`tools/lint`](tools/lint).

## v0.4.1 — 2026-10-01

- Added [Trimming Always-Loaded CLAUDE.md Context](examples/claude-md-context-trim.md) as Case Study 14: resident context cut from 32,157 to 25,365 bytes (about 21%, ~1.7K tokens per session, chars/4 estimate) by removing text that is already injected elsewhere, stated in two files, or rarely needed. Routing was checked statically on 8 prompts, not in a live session. Added it to the README and `examples/index.md` tables.

## v0.4.0 — 2026-09-23

- Added [`tools/lint`](tools/lint) — two zero-dependency Python linters on one findings format. `vault-lint` runs the mechanical wiki checks from the [Wiki Lint](examples/vault-lint-case-study.md) case study (required frontmatter, broken `[[wikilinks]]`, required sections in order, trailing `## Recap`), generalized to flags so it needs no particular vault layout. `claude-md-lint` is the deterministic slice of the [Config Audit](examples/second-brain-config-audit.md) rubric: size including `@imports`, missing imports and paths, 3+ line cross-file duplicates, settings pasted as prose, and a per-file tier. Contradictions and vague advice stay with a model. Both have a `--self-test`, run in CI.

## v0.3.0 — 2026-09-20

- Added [`tools/context-threshold`](tools/context-threshold) — cost per turn versus context size from your own Claude Code transcripts (Python stdlib, no dependencies): bucket table plus the knee where per-turn cost passes 2x the baseline with at least 30% of spend above it. Extracted from the [Context-Length Threshold](examples/context-length-threshold.md) case study; on the author's data it reproduces the case study's table and 250k knee. Includes a `--self-test`, run in CI.

## v0.2.7 — 2026-09-20

- Repo cleanup after a full review. Fixed 5 broken image links and a stray link in [Second Brain Token Optimization](examples/second-brain-system.md), renamed `resources/TokenmaxxingVsTokenminning` to `.png`, and removed 6 unused images (~9 MB).
- Promoted [Context-Length Threshold](examples/context-length-threshold.md) and [Cost Attribution to Tasks](examples/cost-attribution-to-tasks.md) to Case Studies 12 and 13 in the README; added them, and Context Debt, to `examples/index.md` and the README tables, plus two new Real-World Results rows.
- Tools: added `package.json` to `doc-convert` and `visual-diff` (local `npm install`), a `--self-test` for `doc-convert`, a usage check and error exit in `anydoc_to_md.py`, and a `VISUAL_DIFF_CACHE_DIR` override.
- Added `scripts/check-links.py` and a GitHub Actions workflow that checks links, unused images and both tool self-tests.
- Corrected contributing guidance (there is no `techniques/` folder), refreshed stale plugin-version text, and re-checked the Claude Code hook bug in the Honey/eso study (still open as of 2026-09-20).

## v0.2.6 — 2026-09-20

- Added [Cost Attribution to Tasks](examples/cost-attribution-to-tasks.md) case study: joins per-session transcript cost to task ids (reconciled to ccusage); found 44% of spend in sessions with no task and no single expensive task. Includes method, caveats, and the `/todos <id>` session-start rule.

## v0.2.5 — 2026-09-20

- Revised the [Context-Length Threshold](examples/context-length-threshold.md) case study from ~300k to ~250k using a more defensible baseline (cheapest well-populated bucket), documented how the baseline choice moves the knee, and linked the per-model `context-length-threshold` skill.

## v0.2.4 — 2026-09-20

- Added [Context-Length Threshold](examples/context-length-threshold.md) case study: per-turn cost from raw transcripts across 311 sessions shows ~2.4x cost at 300k context and ~4–5x at 500k+; turns above 300k are 30% of turns but ~49% of spend. Adopted a `/compact` at ~300k rule; includes caveats (assumed rate ratios, upper-bound saving).

## v0.2.3 — 2026-09-20

- Extended [Second Brain Config & Memory Audit](examples/second-brain-config-audit.md) with a follow-up on the `claude-md-audit` rubric (adapted from Alex Tong's MIT-licensed skill): noise taxonomy, tiers instead of scores, the no-precedence rule for cross-file contradictions (from Alex's `hierarchy` mode), AUTO-vs-QUESTION fixes, and measured character reductions (-29% home file, -22% project file, -22% collaborator template) plus a triage-regression found during verification.

## v0.2.2 — 2026-09-20

- Extended [Second Brain Token Optimization](examples/second-brain-system.md) with a "Promotion" section (contributing local knowledge to the shared vault as a raw note, verify-then-trim, pointer wikis, owner/collaborator role split, measured local-size reduction with the caveat that it is not a per-session token saving) and a new anti-pattern: a derived-file sync that overwrites hand-curated fields.

## v0.2.1 — 2026-09-18

- Added [Stale Detection for Derived Documents](examples/derived-doc-staleness.md) case study: content-hash staleness with a size-materiality check, a guard against regenerating from a source thinner than the existing output, an output lint that catches skipped skill steps, and a peer-median thin-source check. Includes the measured cost of a plain refresh (about 86K tokens) versus rebuilding a thin source (about 400K), three dogfooding bugs, and the limits (no first-run saving, padding not detectable).
- Extended [Web Scraping Escalation](examples/web-scraping-escalation.md) with a "Delegation" section: the fallback ladder must be carried in every subagent prompt.

## v0.2.0 — 2026-09-14

- Added [`tools/visual-diff`](tools/visual-diff) — pixel-diff pre-filter for screenshot/slide/UI-mockup validation (pure JS via `pixelmatch`/`pngjs`, no native dependencies): skips vision entirely when a screenshot hasn't meaningfully changed against its cached baseline, crops to just the changed region otherwise. Extracted from the new [Pixel-Diff Screenshot Validation](examples/visual-validation-pipeline.md) case study (benchmarked on 30 synthetic cases; hit rates chosen, not observed in production).
- Cross-linked from README.md (Techniques table, Case Studies) and examples/index.md.

## v0.1.0 — 2026-09-07

First runnable code in the repo.

- Added [`tools/doc-convert`](tools/doc-convert) — zero-token document conversion (any doc → Markdown, Markdown → styled DOCX), extracted from the [Document Processing Pipeline](examples/document-processing.md) case study.
- Added [`tools/memory-template`](tools/memory-template) — a copy-pasteable agent memory pattern (typed frontmatter, self-shrinking index), extracted from the [Memory Systems](examples/memory.md) guide.
- Cross-linked both from README.md, examples/index.md, and their originating case studies.
