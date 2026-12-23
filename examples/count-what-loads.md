# Case Study: Count What Loads, Not What Is Installed

## The Problem
A periodic review of a Claude Code setup (about 290 skills across plugins, 28 hooks, 37 scheduled jobs) was meant to find where tokens go and which steps could become scripts. Its first inventory pass produced three alarming numbers: 343 skills with 92.8K characters of descriptions listed in every session, 31 near-identical web-scraping skills, and 48 skill names defined in more than one place. The first recommendations were built on them: disable two plugin copies, trim the scraping family, split large skill bodies.

## What Was Wrong
The inventory script walked the plugin cache and the sync folders on disk. A cache holds every installed version and sometimes a whole repository. A marketplace entry then limits which skills a plugin actually exposes, and the settings file decides which plugins load at all. Counting files counted things the harness never loads.

| Claim | First count | What actually loads |
|-------|-------------|---------------------|
| Skills listed in every session | 343 | 290 |
| Description characters per session | 92.8K | 65.0K |
| Web-scraping skills resident | 31 | 6 local, plus 1 synced plugin entry |
| Duplicate names | 48 flagged | 28 flagged after counting only enabled plugins; at least 8 confirmed listed twice in a live session (a name-only entry, an estimated 100 tokens in total, not measured); the harness de-duplicated the rest |
| "Disable the example-skills plugin" | recommended | already off |
| Splitting large skill bodies | rated medium saving | under 1%: bodies load only when the skill is invoked |

Three of the recommendations were retracted before anything was built on them. The fix was to make the inventory count only enabled plugins, limited to the skills each marketplace entry declares, and to confirm the duplicate-name finding against a real session's skill list instead of the disk.

## The Second Check: Does the Saving Show Up?
Several mechanical helpers were built in the same review (a shortlist script that replaces reading a 50-100K character examples corpus with about 8K characters, a queue-folding script, and release helpers). Before claiming any saving, per-run spend for the affected skills was compared across the earlier change dates using the saved run rows and the pass bar written in advance. For every skill with enough runs, the bar failed or there were too few runs. Medians moved both ways: one skill rose 42% at the first change date and another 37% at the second, one fell 23% at the second date, and others were flat. The middle halves overlapped every time, so none of it counts as a result.

The strict and upper bounds also disagreed by a wide margin for the largest spender: about 10.7M relative units counting only the run, against about 45M counting follow-up chat in the same session. Most of that skill's cost was conversation after it finished, which no script removes. The practical lever is compacting the session, not editing the skill.

The shortlist script's 8K-versus-50-100K figure is a character count, not measured spend, so no saving is claimed. The recheck is scheduled once enough post-change runs exist.

## What to Do
- **Count what the harness loads.** Resolve enabled plugins from settings, then the skills each one declares, and count those. Disk is an upper bound at best.
- **Confirm a duplicate in the live list.** A name on disk twice is not a name listed twice.
- **Rate a saving by when the text loads.** Always-resident text (descriptions) costs every session. Text read on invocation (bodies, references) costs only the runs that reach it.
- **Report both bounds, and claim only from the strict one.** See [Evaluate Before Adopting](evaluate-before-adopting.md) for the same trap in a single skill.
- **Retract out loud.** A recommendation that fails the check goes in the record as retracted, with the number that replaced it.

## Limits
The plugin-exposure rule was read from this setup's marketplace files and settings; other harness versions may load differently. The duplicate check used one session's skill list, so "at least 8" is a floor. Some skills had too few runs to judge and the rest failed because their middle halves overlapped; neither is proof that nothing was saved.

## Related
- [Evaluate Before Adopting](evaluate-before-adopting.md): bounds, pass bars written before the data
- [Context Debt](context-debt.md): cost of always-loaded context that does not pay back
- [Second Brain Config Audit](second-brain-config-audit.md): the audit this inventory feeds
