# Case Study: Second Brain Config & Memory Audit

**Before:** ~48.6 KB combined CLAUDE.md, MEMORY.md growing unbounded, no automated bloat prevention  
**After:** 34.4 KB combined CLAUDE.md (~29% ↓), MEMORY.md at 0 bytes, monthly auto-enforcement active  
**Recurring savings:** ~3,500 tokens/session (always-loaded content)

> **Method / Reproduce**
> - **Data source:** The author's CLAUDE.md files and MEMORY.md (private); the collaborator template.
> - **Sample and date:** One setup, one audit in July 2026, plus a later noise-taxonomy follow-up. Written 2026-08-01; exact dates not recorded.
> - **Measured vs estimated:** Measured: byte and character counts before and after. Estimated: tokens (chars/4) and the recurring ~3,500 tokens/session saving. Follow-up sizes are characters, not tokens.
> - **Reproduce:** Run [`tools/lint`](../tools/lint) (`claude-md-lint.py`) on your own files for before/after sizes.

---

## Context

A review of `alexgreensh/token-optimizer` (Claude Code plugin, PolyForm Noncommercial license — not adoptable) surfaced a key insight: **command-output compression (what RTK does) is only ~15-25% of real token waste**. The bigger opportunity is structural bloat — configs, stale memory, unused skills, duplicated instructions.

This session applied that lens to Zac's own Second Brain setup (personal + shared team vault, 17 collaborators).

---

## Root Causes

| ID | Problem | Why It Persisted |
|----|---------|------------------|
| **A** | CLAUDE.md files never audited for staleness/dead refs/contradictions | `wiki-cleanup` only migrated memory→wikis; never looked at CLAUDE.md itself |
| **B** | 4-layer CLAUDE.md hierarchy mislabeled (3 layers instead of 4) | Home-workspace layer (`~/CLAUDE.md`) was undocumented |
| **C** | Cross-file pointer drift (Project CLAUDE.md pointed to wrong file for hierarchy rules) | Skill migration (2026-07-15) updated skills but not routing docs |
| **D** | Memory classification incomplete — `feedback`/`user`/`reference` types had no destination | Only `project` type migrated to wikis; other 3 types accumulated forever |
| **E** | CLAUDE.md sections duplicated skill auto-injected descriptions | Plugin migration (2026-07-15) gave skills rich descriptions; CLAUDE.md wasn't trimmed |
| **F** | Web/Browser tool priority section (6.1 KB) duplicated in `ai-tools-and-workflows.md` wiki | Never consolidated after wiki created |
| **G** | Monthly scheduled task ran stale fallback logic; docs claimed "no automation" | Drift between code and documentation |
| **H** | No ongoing bloat enforcement — one-time trims regressed | No audit check for "CLAUDE.md section duplicates wiki/skill description" |

---

## Fixes Applied

### 1. CLAUDE.md consistency audit (new `wiki-cleanup` phase)
Added 4 checks to full-audit mode (shared skill → all 17 collaborators):
1. Referenced files exist
2. Self-reference accuracy ("this file" claims)
3. Dead skill/agent references
4. Cross-file contradiction

**Immediate catches:** 4 real bugs (hierarchy table, 3 dead skill refs, 2 empty wiki files deleted).

### 2. Memory architecture redesign — "near-blank MEMORY.md" policy
| Memory Type | Old Destination | New Destination |
|-------------|-----------------|-----------------|
| `project` | Wiki (as page) | Wiki (as page) |
| `feedback` | Memory (permanent) | Wiki section → `Rule:`/`Preference:` inline |
| `user` | Memory (permanent) | Persona doc (`shared/persona.md`) |
| `reference` | Memory (permanent) | CLAUDE.md pointer table |

**Live test:** 3 `feedback` memories migrated → MEMORY.md **0 bytes**.

**Duplicate elimination:** One memory had 90% overlap with existing wiki bullet → merged, avoided ~1.4 KB redundant content.

### 3. CLAUDE.md size minimization (category-C cuts only — confirmed homes)

| File | Cut | Verified Home |
|------|-----|---------------|
| Project CLAUDE.md | Inline RTK block (~1 KB) | Global CLAUDE.md `@RTK.md` import |
| Project CLAUDE.md | Model routing section | `shared/opus-routing.md` (verbatim match) |
| Project CLAUDE.md | Working-folder hygiene | `working-folder-cleanup` skill description |
| Project CLAUDE.md | Reference materials listing | Subfolder routing table only |
| Project CLAUDE.md | Team Second Brain stub detail | `team-second-brain-system.md` wiki |
| Project CLAUDE.md | 8 PM skill routing rows | Skills' auto-injected descriptions |
| `~/CLAUDE.md` | Web/Browser priority (6.1 KB) | `ai-tools-and-workflows.md` wiki |
| `~/CLAUDE.md` | PM routing table (1.8 KB) | Skills' auto-injected descriptions |
| `~/CLAUDE.md` | LLM Council section | Skill's 962-char description |

**Measured:**
| File | Before | After | Reduction |
|------|--------|-------|-----------|
| Project CLAUDE.md | ~26.5 KB | 19,923 B | ~25% |
| `~/CLAUDE.md` | ~22.1 KB | 14,482 B | ~35% |
| **Combined** | **~48.6 KB** | **34,405 B** | **~29%** |

### 4. Ongoing enforcement (mechanism, not one-time)
- **9th audit check** added to `wiki-cleanup`: flags CLAUDE.md sections duplicating wiki/skill descriptions → auto-compresses to pointer
- Runs monthly via existing scheduled task
- CLAUDE-template.md corrected so new collaborators start clean
- 16 collaborators notified via `inbox-share` with exact replacement text

---

## Token Savings

| Category | Amount | Confidence | Notes |
|----------|--------|------------|-------|
| **Always-loaded CLAUDE.md reduction** | **~3,500 tokens/session** | Measured (byte counts) | Recurs every session, all tasks |
| **MEMORY.md index eliminated** | ~225 tokens/session | Measured | Was permanently growing |
| **Duplicate content avoided** | ~1.4 KB (one instance) | Measured | 90% overlap merged |
| **Future feedback/user/reference memories** | Unbounded growth stopped | Structural | No fixed number — prevents accumulation |

**Not counted as token savings:**
- CLAUDE.md correctness bugs (dead refs, self-reference errors) → reliability
- Monthly cron, new audit check → mechanisms that preserve the above

---

## Mapping to Tokenminning Principles

| Principle | Applied Here |
|-----------|--------------|
| **Retrieve, don't preload** | CLAUDE.md now points to wikis/skills instead of inlining detail |
| **Compress, don't repeat** | 8 PM skill rows, Web/Browser section, LLM Council — all duplicated skill descriptions removed |
| **Structure, don't narrate** | Reference materials: file list → routing table by use case |
| **Eliminate context debt continuously** | 9th audit check + monthly cron = ongoing, not one-time |
| **Design systems, not prompts** | Memory classification system routes 4 types to 4 homes; not "clean up memory" prompt |
| **Optimize context, not complexity** | System is more complex (more routing), but context surface is smaller |
| **Spend tokens where reasoning matters** | Tokens now spent on *active* task context, not stale config |

---

## The Pattern: Config as Code, Audited Like Code

```
BEFORE:
  CLAUDE.md = documentation written once, rots forever
  Memory = append-only log, never expires
  Skills = rich descriptions, but CLAUDE.md duplicates them anyway

AFTER:
  CLAUDE.md = thin router, audited monthly for bloat/contradictions
  Memory = 4-type classification, every type has a real home (or is ephemeral)
  Skills = single source of truth for their own triggers; CLAUDE.md only points
```

**Key insight:** The largest token savings came not from compressing prompts, but from **removing information that never needed to be loaded in the first place** — duplicated skill descriptions, a 6 KB decision tree already in a wiki, an entire memory index that grew unbounded.

---

## Files Changed

**Personal:**
- `~/CLAUDE.md` — hierarchy corrected, trimmed
- `~/personal-vault/CLAUDE.md` — trimmed, memory policy added
- `~/Second Brain Obsidian/wikis/ai-tools-and-workflows.md` — 4 new subsections
- `~/Second Brain Obsidian/wikis/ai-empowerment-initiative.md` — 1 bullet enriched
- `~/Second Brain Obsidian/wikis/team-second-brain-system.md` — stub mechanism detail moved here
- `~/.claude/projects/.../memory/MEMORY.md` — 0 bytes
- `~/.claude/scheduled-tasks/monthly-wiki-cleanup/SKILL.md` — stale reference fixed

**Shared (all 17 collaborators):**
- `wiki-cleanup/SKILL.md` — memory classification, 4 CLAUDE.md checks, bloat check, version 1.0.40→1.0.47
- `team-wiki-cleanup/SKILL.md` — owner-tier config consistency phase
- `CLAUDE-template.md` — memory policy corrected, lean checklist
- 16 collaborator inbox notes — exact replacement text

---

## Follow-up: Turning the Checks into a Rubric (`claude-md-audit`)

The four checks above found bugs (dead refs, wrong hierarchy) but not *noise*: lines that cost context every session yet change nothing Claude does. A second pass adapted the rubric from Alex Tong's [`claude-md-audit`](https://github.com/alextongme/alex-tong-toolkit/tree/main/claude-md-audit) (MIT) into a standalone skill and replaced the checks inside `wiki-cleanup` with one call to it.

### What the rubric contains, and where each part came from

Alex's skill is a read-only scorer for a code repo: it awards points for signal, deducts for noise, and never edits. Rows marked **Alex** are his design, kept as is. Rows marked **This setup** are changes made while adapting it for a personal knowledge base (persona, routing rules, wiki pointers) that other files and skills depend on.

| Origin | Decision | Why |
|--------|----------|-----|
| **Alex** | **Noise taxonomy**: Duplicate, Wishlist, Stale Doc, Settings Leak, Railroader, Template Dump | Each label names the fix; "trim this" is not actionable |
| **Alex** | **No-precedence rule** (`hierarchy` mode, H2, v1.0.3) | Claude Code concatenates every CLAUDE.md into context and nothing overrides anything, so *every* cross-file contradiction is a coin flip per session and gets flagged, with a recommendation to delete one copy |
| **Alex** | **`@` imports count toward size** | `~/.claude/CLAUDE.md` importing two files is one file to the model |
| **Alex** | **Verify before flagging Stale Doc** | A false positive costs more trust than a missed finding; every dead-reference finding is checked against disk |
| **This setup** | **Tiers, not scores** (Strong / Functional / Needs work); signals reported present or absent | A numeric score invites gaming; a tier plus quoted lines does not |
| **This setup** | **AUTO vs QUESTION split**: the skill applies fixes itself, but only ones fully determined by verified facts (a renamed skill, a self-description that contradicts the file, a dangling pointer). Deletions, contradictions, and procedure moves are asked, each with a recommendation | Alex's skill stays read-only; here the audit is one step in a cleanup pipeline, so a report nobody applies saves nothing. The split keeps the risky edits with the human |
| **This setup** | **Edit-only tooling** (no `Write`/`Bash`) | Lets the auditor apply fixes without rewriting voice or wandering outside the audited stack |
| **This setup** | **Retuned for a knowledge base**: Duplicate means restating a skill's trigger description, a wiki section, or a parent CLAUDE.md; the codebase-file checks are dropped; persona and voice text is exempt except for verbatim duplicates or stale references; Stale Doc is verified against the skill list and wiki folder as well as paths | A personal CLAUDE.md routes to skills and wikis rather than describing a code repo |
| **This setup** | **Caller contract and wiring**: a fixed output format so other skills can consume findings; default mode runs from the setup health check collaborators run, `hierarchy` runs inside the vault's periodic cleanup; report-only when the caller is in a confirm-first phase | The audit runs where the drift happens instead of waiting to be remembered |

The skill listing is also always-loaded context. [`tools/skill-usage`](../tools/skill-usage) measures which installed skills are ever called; see [Measuring Skill Usage](skill-tooling-pattern.md#measuring-skill-usage).

Split trigger for wikis tightened the same way: a wiki is a split candidate only if it is over 15K chars **and** its sections fail a load-together test, not on size alone.

### Measured results (character counts; the skill has no shell, so no token counts)

| File | Before | After | Change |
|------|--------|-------|--------|
| `~/CLAUDE.md` (home workspace) | 14,520 | 10,284 | -29% |
| `personal-vault/CLAUDE.md` (vs. the 19,923 B figure above) | 19,923 | 15,484 | -22% |
| `CLAUDE-template.md` (what every new collaborator copies) | 26,733 | 20,729 | -22% |
| `RTK.md` | 1,112 | 853 | -23% |

The template change is the compounding one: the skill-routing table went from 65 rows to 14 by keeping only rows that disambiguate look-alike skills (every other skill already routes from its own trigger description).

### What the audit caught that the first pass did not

- An import described as `@RTK.md` when the file imported two files.
- A routing row for a plugin that was verifiably gone.
- A skill referenced under the wrong plugin prefix.
- A hand-built 49-line wiki list in CLAUDE.md, replaced by a `grep "^description:"` triage rule.

### Regression found while verifying

Replacing that list broke triage silently: 24 of 57 wikis had no `description:` frontmatter, so the grep would never surface them (including the core product-context wikis). Caught by hand-reading the output, not by the audit. Fix: a temporary list until each wiki got a description, then removed. Lesson: when a rule is replaced by a mechanism, test the mechanism against the real corpus before deleting the rule.

### Limits

- Existing collaborator copies of CLAUDE.md do not shrink when the template does. They only shrink if the collaborator runs the audit (wired into `second-brain-doctor` as check 9).
- Sizes are characters, not tokens, and one-time. The recurring saving is proportional but unmeasured here.

**Runnable version:** the deterministic checks of this rubric ship as `claude-md-lint` in [tools/lint](../tools/lint); the judgment-based ones stay with the audit skill.
