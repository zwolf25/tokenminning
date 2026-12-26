# Backlog

Living list of planned updates and improvements. Newest review first in the log at the bottom.

**How to maintain**
- One row per item. Give each a stable ID (`B-NNN`); never reuse IDs.
- Status: `todo` · `doing` · `done` · `dropped`. When an item ships, set `done` and name the release (for example `done v0.10.0`). Do not delete rows; move them to "Done" at release time.
- Priority: `P1` fixes something wrong or blocks adoption · `P2` improves quality · `P3` nice to have.
- Add the date and source of each new item in the review log. Re-review at every minor release.
- Large items become a GitHub issue; put the issue number in the Notes column.

**Next release:** v0.13.0 "Release hygiene" = B-031, B-036, B-037, B-011, B-013. v0.12.1 left B-005 (headless test) and B-028 (seed Discussions, needs confirmation) open.

## Open

### Correctness and reproducibility

| ID | Pri | Item | Notes | Status |
|----|-----|------|-------|--------|
| B-005 | P1 | `loop-detect` ships with zero measured savings (0 loops in 13,753 calls) and keys state on `transcript_path`. Behavior in headless or subagent sessions is untested. | Test in a non-interactive run (`ask` has no prompt there). Decision proposed: keep the tool, label it "no measured gain", and make it the lead entry of B-023. | doing: labeled \"no measured gain\" and listed in counterexamples (v0.12.1); headless test outstanding |
| B-008 | P2 | `anydoc_to_md.py` has an error path and self-test, but no real conversion runs in CI. | Add one tiny PDF or DOCX fixture and a CI step that converts it. | todo |
| B-035 | P2 | `tools/aiwork/mcp_server.py` (14 tools, the largest user-facing surface) is not exercised by CI; only `store.py` and `remind_time.py` are. | Add a smoke test that lists the registered tools. Needs the `mcp` package in CI, so pair with B-011. | todo |

### Trust and docs

| ID | Pri | Item | Notes | Status |
|----|-----|------|-------|--------|
| B-028 | P1 | Discussions enabled and nothing seeded. | Seed 2 pinned Discussions: "Counterexamples: where did this not work for you?" and "Share your own measured result". Outward-facing: confirm before posting. Pair with B-023. | todo |
| B-022 | P2 | Several pages name an employer and internal skills (README note, `skill-tooling-pattern`, `rtk-llmlingua-evaluation`, `web-scraping-escalation`). | Add a short "How to adapt" section per case study; confirm that every named item is cleared for public use. | todo |
| B-024 | P2 | Only Claude Code is covered. CONTRIBUTING asks for Cursor, Codex, Continue patterns. | Add one non-Claude tool pattern, or narrow the stated scope. | todo |
| B-037 | P3 | `count-what-loads` (v0.12.0) reports numbers from helper scripts, but readers have no "Try it" for it. | Check whether the scripts shipped; if not, add a small `tools/skill-inventory` with a fixture and self-test (minor release). | todo |
| B-038 | P2 | README first screen was abstract ("Maximize intelligence per token"), had six badges (stars, commits/month, last commit, PRs welcome, Medium, license) and four overlapping case-study lists. | Done in v0.12.2: plain-language tagline, Before/After and Quick Start first, three badges, Tooling Measured Results table and five duplicate guide rows removed. | doing |
| B-039 | P2 | No image of a tool actually running; every visual is a diagram or a card. | Add a terminal screenshot or short GIF of one tool (`context-threshold` or `claude-md-lint`) on the fixtures; keep it under 1 MB and regenerable by a script. | todo |
| B-040 | P2 | GitHub repo description is abstract ("A context engineering philosophy…"). Repo settings change, not a file change. | Rewrite with concrete nouns (Claude Code, CLAUDE.md, transcripts, measured). Confirm with Zac before changing. | todo |
| B-041 | P3 | Logo and Before/After SVG were never checked in light and dark GitHub themes. | Render both, then add `<picture>` variants only if one theme looks wrong. | todo |
| B-025 | P3 | Link-checked but not spell/format-checked. Mixed styles in tables. | Add `markdownlint` with a small config. | todo |
| B-026 | P3 | "Origin" says tokenminning was coined July 2026; no source. | Link the first public use. | todo |

### Tools and CI

| ID | Pri | Item | Notes | Status |
|----|-----|------|-------|--------|
| B-036 | P2 | The self-test list is copied in three places: `lint.yml`, the release skill preflight, and (partly) READMEs. It has already drifted once. | Add `scripts/run-selftests.sh`; CI and the release skill call it. | todo |
| B-031 | P2 | Release steps are manual (PR, tag, release, discussion). Last five commits are `release:` PRs. | Add `scripts/check-release.py` (CHANGELOG head == README What's New == next tag, bullets non-empty) and run it in CI; optionally a workflow that drafts the release from the CHANGELOG. | todo |
| B-011 | P2 | No pinned Python version in CI; tools claim "stdlib only". | Pin `actions/setup-python` (3.9 and latest) so the stdlib claim is tested. | todo |
| B-013 | P2 | `check-links.py` does not check `#anchor` targets. README nav can break silently. | Validate heading anchors for local `.md` targets. | todo |
| B-012 | P2 | `check-links.py` checks relative links only. External links can rot. | Weekly external-link check, non-blocking. | todo |
| B-014 | P3 | No shared test layout: each tool has its own inline `--self-test`. | Revisit when a tool passes ~300 lines. `aiwork/store.py` is now 328 but has real test files, so only `claude-md-lint.py` (241) is the watch item. | todo |
| B-018 | P3 | CI runs only on push and PR. | Add a weekly `schedule` trigger to `lint.yml`. Pair with B-011. | todo |
| B-015 | P3 | No version note per tool; Node 22 only in CI. | Add `engines` to the two `package.json` files (none today). | todo |
| B-016 | P3 | `tools/lint` has `findings.py` shared by two linters; no check that they stay in sync. | Add one cross-tool self-test. | todo |

### Process

| ID | Pri | Item | Notes | Status |
|----|-----|------|-------|--------|
| B-030 | P3 | No issue templates or PR template in `.github/` (only `workflows/` and `dependabot.yml`). Zero open issues, so low urgency. | Verify the account-level `.github` repo first; if absent, add case-study-proposal and tool-bug templates. | todo |

## Done

| ID | Item | Release |
|----|------|---------|
| B-001 | AnyDoc path: clear `uv run` error and self-test (real conversion still untested, see B-008) | v0.9.2 |
| B-010 | CI matrix adds `macos-latest` | v0.9.2 |
| B-002 | Method / Reproduce box on every case study | v0.9.4 |
| B-003 | README results tables gain an Evidence column | v0.9.3 |
| B-004 | unsourced "100+", "100% consistency" and "100x faster" claims reworded | v0.9.3 |
| B-020 | README case studies cut to one row each (27 KB → 21 KB) | v0.9.3 |
| B-021 | Quick Start replaced with a runnable 3-step `claude-md-lint.py` path | v0.9.3 |
| B-027 | GitHub topics and homepage set (repo settings, not a file change) | v0.9.3 |
| B-006 | `loop-detect` warns once on stderr when `jq` is missing | v0.12.1 |
| B-007 | Fixtures and demo lines for `skill-usage` and `retrieval-gaps`; every transcript-reading tool now has a public demo | v0.12.1 |
| B-023 | `examples/counterexamples.md` | v0.12.1 |
| B-033 | README Privacy section: what each tool reads, prints and fetches | v0.12.1 |
| B-017 | Dependabot for npm and github-actions (monthly); PRs already landing | before v0.12.0 |
| B-032 | Backlog linked from README and CONTRIBUTING | before v0.12.0 |
| B-029 | `examples/index.md` lists every case study (verified 2026-12-25, none missing) | before v0.12.0 |

## Review log

| Date | Source | Items added |
|------|--------|-------------|
| 2026-12-25 | README and visual review against five comparable repos (see the v0.12.2 changelog). Popular repos in this niche have few or no badges and often no images; content specificity, not decoration, is the common trait. Added B-038 to B-041. | B-038, B-039, B-040, B-041 |
| 2026-12-25 | Re-review at v0.12.0 against the repo (0 open issues, 0 open PRs, 12 releases since v0.9.2). Verified B-006, B-015, B-030 still true; closed B-017, B-029, B-032 as already done. Raised B-005, B-006, B-023, B-028, B-033 to P1; lowered B-030 to P3, B-014 note updated. Merged the three-way release-hygiene gap into B-031 and B-036. | B-035, B-036, B-037 |
| 2026-11-12 | Re-review at v0.9.2 against GitHub (0 open issues, 0 open PRs, 36 stars, 5 forks, no topics, community health 57%). Shipped B-003, B-004, B-020, B-021, B-027 in v0.9.3. | B-007, B-008, B-017, B-018, B-027, B-028, B-029 |
| 2026-11-02 | Full repo review at v0.9.0 (README, CONTRIBUTING, CHANGELOG, CI, all tools skimmed; `check-links.py` passes) | B-001 to B-033 |

Not checked in the 2026-12-25 review: no tool was run beyond reading source and CI config, the 26 `examples/*.md` bodies were not read line by line, and star/fork counts were not refreshed. Treat B-005 and B-037 as read-from-source, not reproduced.
