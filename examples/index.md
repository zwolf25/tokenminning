# Tokenminning Examples — Tooling Implementations

> **These three examples are new additions** showcasing the tooling stack that *achieves* the tokenminning principles documented in the original 7 philosophy examples. They demonstrate **production-hardened implementations** of "Design systems not prompts," "Compress don't repeat," "Retrieve don't preload," and "Eliminate context debt continuously."

---

## New Tooling Case Studies

| Example | Core Principle | Token Savings | Key Tools |
|---------|----------------|---------------|-----------|
| **[Document Processing Pipeline](document-processing.md)** | Compress don't repeat, Retrieve don't preload, Structure don't narrate, Design systems not prompts, Eliminate context debt | **99.3–99.6%** vs LLM-based extraction | `doc-convert`, `vtt-normalizer`, `doc-ingest` (local subprocesses + Haiku extraction) |
| **[Web Scraping Escalation Ladder](web-scraping-escalation.md)** | Retrieve don't preload, Optimize context not complexity, Escalation ladder, Stub Pattern, Eliminate context debt | **90–100%** credit savings via cache + free local fallbacks | `firecrawl` (40+ sub-skills), `scrapling` (fast + stealth), `webclaw`, `playwright` |
| **[Skill Tooling Pattern](skill-tooling-pattern.md)** | Design systems not prompts, Structure don't narrate, Thin Routers, Stub Pattern, Compress don't repeat | **Systematic** — eliminates prompt drift, enforces token discipline by contract | Versioned skills across 14 categories, plugin-managed |
| **[Derived-Doc Staleness](derived-doc-staleness.md)** | Eliminate context debt continuously, Design systems not prompts, Retrieve don't preload, Compress don't repeat | **Prevents bulk false refreshes** (about 86K tokens each) and lossy regeneration; 0 tokens when clean | content hash sidecar, size materiality, output lint, peer-median check |
| **[Context-Length Threshold](context-length-threshold.md)** | Eliminate context debt continuously, Measure don't guess | **~2.1x** per-turn cost at 250k context; 59% of one model's spend above the knee | raw transcripts, `ccusage`, `/compact` rule |
| **[CLAUDE.md Context Trim](claude-md-context-trim.md)** | Eliminate context debt continuously, Single source of truth, Thin routers | **~21%** less always-loaded context (32,157 → 25,365 bytes) | `claude-md-lint`, `claude-md-audit` skill |
| **[Incremental Wiki Refresh](incremental-wiki-refresh.md)** | Design systems not prompts, Eliminate context debt continuously, Measure don't guess | **~121K** fresh tokens for a whole session vs ~565K for the earlier fold alone (single run, not like-for-like) | content hash gate, unified diff, `--mark-folded` |
| **[Cost Attribution to Tasks](cost-attribution-to-tasks.md)** | Design systems not prompts, Eliminate context debt continuously | **44%** of spend had no task owner; per-task cost now reconciled to `ccusage` | transcripts, `/todos <id>` |
| **[Scheduled Script Pull over Live MCP Reads](scheduled-pull-over-mcp.md)** | Measure don't guess, Design systems not prompts, Retrieve don't preload | **~3x** heavier read tail live vs archive; **~4-8x** smaller reads via change gate or digest queue; no gap in one of four groups | `tools/scheduled-pull` |
| **[Count What Loads, Not What Is Installed](count-what-loads.md)** | Measure don't guess, Retrieve don't preload | **343 → 290** skills, **92.8K → 65.0K** description chars once only loaded skills are counted; 3 recommendations retracted; no saving claimed for the new helper scripts | enabled-plugin inventory, run snapshot |
| **[Headless Sizing Job](headless-sizing-job.md)** | Eliminate context debt continuously, Measure don't guess, Design systems not prompts | **~6x** lower cost per record (\$0.57 blended to \$0.087 over 70 production records, 0 errors); the cheap-first gate stopped paying | one no-tools call, output validation |
| **[Counterexamples: Where It Did Not Work](counterexamples.md)** | Measure don't guess | No new figures; collects zero-saving results and corrected claims | `loop-detect`, `retrieval-gaps` |
| **[Stalled Unattended Runs](stalled-unattended-runs.md)** | Measure don't guess, Eliminate context debt continuously | **33** scheduled sessions (about 2.6M relative units, 49 min median wait) ended on a rejected permission prompt; no saving claimed, the schedules were removed | local transcripts, run snapshot |

---

## Runnable Artifacts (Open Source)

Some of the tools referenced above are extracted and open-sourced in this repo — no company-specific setup required:

| Tool | What it does | Case Study | Path |
|------|---------------|-----------|------|
| **doc-convert** | Zero-token document conversion: any doc → Markdown, Markdown → styled DOCX | [Document Processing Pipeline](document-processing.md) | [tools/doc-convert](../tools/doc-convert) |
| **memory-template** | Copy-pasteable agent memory pattern: typed frontmatter + a self-shrinking index | [Memory Systems](memory.md) | [tools/memory-template](../tools/memory-template) |
| **visual-diff** | Pixel-diff pre-filter for screenshots: skip vision entirely when unchanged, crop to just the changed region otherwise | [Pixel-Diff Screenshot Validation](visual-validation-pipeline.md) | [tools/visual-diff](../tools/visual-diff) |
| **context-threshold** | Cost per turn vs context size from your own transcripts; finds your `/compact` knee | [Context-Length Threshold](context-length-threshold.md) | [tools/context-threshold](../tools/context-threshold) |
| **retrieval-gaps** | Mines your transcripts for "you missed that / it's in the X wiki" corrections, to count real retrieval misses before adding search infrastructure | [Evaluate Before Adopting](evaluate-before-adopting.md) | [tools/retrieval-gaps](../tools/retrieval-gaps) |
| **aiwork** | Local task store behind an MCP server: park work with notes and links, set reminders, resume later; supplies the task ids that cost-by-task joins | [Cost Attribution to Tasks](cost-attribution-to-tasks.md) | [tools/aiwork](../tools/aiwork) |
| **scheduled-pull** | Three stdlib patterns: archive issues to a grep-able file, hash-gate pages into a diff queue, digest feeds into an empty-when-quiet queue | [Scheduled Script Pull](scheduled-pull-over-mcp.md) | [tools/scheduled-pull](../tools/scheduled-pull) |
| **lint** | Two deterministic linters on one findings format: `vault-lint` (wiki hygiene) and `claude-md-lint` (CLAUDE.md size in lines and chars, dangling imports, duplicates) | [Wiki Lint](vault-lint-case-study.md), [Config Audit](second-brain-config-audit.md) | [tools/lint](../tools/lint) |

---

## How These Connect to Original Philosophy Examples

| Original Example | Philosophy | Tooling Implementation (New) |
|------------------|------------|------------------------------|
| **1. Coding** | Retrieve relevant files, not entire repo | `wiki-builder` fingerprint-dedup, `doc-ingest` batch extraction |
| **2. Knowledge** | Preserve decisions/constraints, not noise | `doc-ingest` 7-category schema, `wiki-builder` incremental merge |
| **3. RAG** | Better retrieval beats larger retrieval | `firecrawl` search→scrape→map→crawl ladder, `firecrawl-cached` |
| **4. Agents** | Context matches task | Each skill = one capability, loads on demand via thin router |
| **5. Memory** | Remember decisions, discard temporary work | `log-it`/`team-log-it` structured notes, `wiki-cleanup` audit |
| **6. MCP/Tools** | Enable tools intentionally | Many skills, each with `allowed-tools` frontmatter gate |
| **7. System vs Context** | Optimize surface, not size | Every skill returns stub (file path), never raw content |

---

## Quick Reference: The Complete Tokenminning Stack

```
┌─────────────────────────────────────────────────────────────────────┐
│                        TOKENMINNING ARCHITECTURE                    │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────────────┐  │
│  │   INPUTS     │───▶│   SKILLS     │───▶│      OUTPUTS         │  │
│  │              │    │              │    │                      │  │
│  │ • Documents  │    │ doc-convert  │    │ • .md files (stubs)  │  │
│  │ • VTT files  │    │ vtt-normalizer    │ • Structured notes   │  │
│  │ • URLs       │    │ doc-ingest   │    │ • Wiki updates       │  │
│  │ • Topics     │    │ firecrawl*   │    │ • Charts/Diagrams    │  │
│  │ • Questions  │    │ scrapling    │    │ • Competitor profiles        │  │
│  │              │    │ playwright   │    │ • Reports (MR)       │  │
│  │              │    │ gsd:*        │    │ • Specs/Plans      │  │
│  │              │    │ many skills  │    │ • Comms (LI/Med/Slack)│ │
│  └──────────────┘    └──────────────┘    └──────────────────────┘  │
│         │                   │                      │                │
│         ▼                   ▼                      ▼                │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │                    ENFORCED DISCIPLINE                        │  │
│  │  • Token rules in every SKILL.md ("do not break")            │  │
│  │  • Stub Pattern: output = file path, never content           │  │
│  │  • Thin Router: trigger phrase → skill (no prompt eng)       │  │
│  │  • Composability: skills call skills explicitly              │  │
│  │  • Versioning: plugin semver + git                           │  │
│  │  • Fallback ladders: encoded in skills, not memory           │  │
│  └──────────────────────────────────────────────────────────────┘  │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Measured Aggregate Impact

| Workflow | Before (Prompt-Based) | After (Skill System) | Improvement |
|----------|----------------------|---------------------|-------------|
| **50-page PDF → Wiki** | ~80K tokens, manual | ~500 tokens, automated | **99.4% ↓** |
| **2-hr VTT → Decisions** | ~45K tokens, error-prone | ~300 tokens, schema-enforced | **99.3% ↓** |
| **Competitor research (10 sites)** | ~500K tokens, ad-hoc | ~5K tokens, ladder + cache | **99% ↓** |
| **Research report** | $50+, 11 agents, manual | $15-25, 2-3 agents, pipeline | **~70% cost ↓** |
| **Context debt (stale clones)** | 66% of files | 0% (fingerprint dedup) | **Eliminated** |

---

## Getting Started

```bash
# View all installed skills
ls ~/.claude/skills/

# See skill descriptions (routing triggers)
cat ~/.claude/skills/doc-convert/SKILL.md | head -20

# Run a skill directly
doc-convert "convert this.pdf to markdown"

# The system auto-routes: "convert this vtt" → vtt-normalizer
#                         "ingest these documents" → doc-ingest
#                         "search for X" → firecrawl-search
```

---

## Repository Structure

```
tokenminning/
├── examples/
│   ├── index.md                           ← This file
│   ├── claude-code.md                     ← Original: context management
│   ├── context-debt.md                    ← Original: context debt reduction
│   ├── mcp.md                             ← Original: MCP tool discipline
│   ├── memory.md                          ← Original: memory as signal
│   ├── rag.md                             ← Original: better retrieval
│   ├── rtk-llmlingua-evaluation.md        ← Original: compression eval
│   ├── honey-eso-ccr-evaluation.md        ← Original: array-compression eval
│   ├── second-brain-config-audit.md       ← Original: config audit
│   ├── second-brain-system.md             ← Original: second brain optimization
│   ├── vault-lint-case-study.md           ← Original: vault linting
│   ├── wiki-pipeline.md                   ← Original: wiki pipeline optimization
│   ├── context-length-threshold.md        ← NEW: Cost per turn vs context size
│   ├── claude-md-context-trim.md          ← NEW: Trim always-loaded context
│   ├── incremental-wiki-refresh.md        ← NEW: Hash gate and diff-first folding
│   ├── count-what-loads.md                ← NEW: Count what loads, not what is installed
│   ├── scheduled-pull-over-mcp.md         ← Scheduled pulls vs live MCP reads
│   ├── cost-attribution-to-tasks.md       ← NEW: Cost joined to task ids
│   ├── headless-sizing-job.md             ← NEW: One call, no tools, no cheap-first step
│   ├── stalled-unattended-runs.md         ← NEW: Scheduled runs stuck on a permission prompt
│   ├── counterexamples.md                 ← NEW: Zero-saving results and corrected claims
│   ├── derived-doc-staleness.md           ← NEW: Hash-based staleness detection
│   ├── document-processing.md             ← NEW: Local document pipeline
│   ├── web-scraping-escalation.md         ← NEW: 7-level web ladder
│   ├── skill-tooling-pattern.md           ← NEW: Skill system as DSNP
│   └── visual-validation-pipeline.md      ← NEW: Pixel-diff screenshot validation
├── tools/
│   ├── doc-convert/                       ← Runnable: zero-token doc conversion
│   ├── memory-template/                   ← Runnable: agent memory pattern
│   ├── context-threshold/                 ← Runnable: cost-per-turn vs context size
│   ├── aiwork/                            ← Runnable: task store + MCP server
│   ├── cost-by-task/                      ← Runnable: transcript cost joined to task ids
│   ├── scheduled-pull/                    ← Runnable: archive, change gate, digest queue
│   ├── statusline/                        ← Runnable: context size on the status line
│   ├── loop-detect/                       ← Runnable: retry-loop guard hook
│   ├── lint/                              ← Runnable: vault-lint + claude-md-lint
│   └── visual-diff/                       ← Runnable: pixel-diff pre-filter
└── ...
```

---

## Contributing

These tooling examples are **living documentation** — they describe the actual production stack. When the stack evolves:

1. Update the relevant example file
2. Keep measured impact numbers current
3. Add new anti-patterns replaced
4. Cross-link to related examples

The goal: every tokenminning principle has a **working, measured implementation** in this repo.
