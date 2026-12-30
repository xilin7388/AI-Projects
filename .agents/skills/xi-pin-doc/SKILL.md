---
name: xi-pin-doc
description: Saves and maintains key project requirements, architecture specs, history logs, and side-by-side comparison docs as emoji-prefixed Artifacts (📌_<slug>.md) pinned to the very top of the Antigravity Artifacts dropdown using a single standardized template. Enforces a Bump-to-Top protocol so the pinned doc stays #1 as new plans, mocks, or walkthroughs are added, with optional repo mirroring and strict privacy scrubbing. Use whenever the user invokes /xi-pin-doc or asks to pin, save, or maintain a key project reference, history, or requirements doc in Artifacts.
---

# Pinned Project Reference Artifacts (`/xi-pin-doc`)

Antigravity's **Artifacts** dropdown derives each entry's label from its filename and orders entries by **`Last Edited` descending**. This skill keeps key project references, comparisons, requirements, and history docs immediately visible at **#1** with a leading emoji and a **strict, uniform template**.

---

## 1. Naming & Emoji Convention

Always write pinned docs directly inside `<Artifact Directory>` with `UserFacing: true` and `RequestFeedback: false`:

- **Default pinned doc (Comparison, Architecture, or History):** `📌_<short_slug>.md`
  - Example: `📌_job_tools_comparison.md` → **`📌 Job Tools Comparison`**
  - Example: `📌_studio_history.md` → **`📌 Studio History`**
- **Optional secondary emojis** (only when a conversation needs 2+ distinct pinned docs):
  - `📋_<slug>.md` — Requirements / Guardrails Spec
  - `🗺️_<slug>.md` — Architecture / Surface Matrix
- Keep `<short_slug>` to **2–4 lowercase snake_case words** so the dropdown title never truncates.

---

## 2. Canonical Document Template (Mandatory)

Every pinned doc **must** use this exact shell so all pinned artifacts read identically side-by-side:

```markdown
# <Emoji> <Title> — <Doc Type>

**Last Updated:** `<ISO-8601 timestamp with timezone>`  
**Last Change:** <Concise 1-line summary of the latest update (include `synced with <repo path>` if mirrored).>

> [!NOTE]
> This is an always-updating single source of truth maintained automatically whenever features, rules, data sources, or URLs change across <Project/Scope>. Zero passcodes, OAuth tokens, or personal PII are stored here.

---

## <Unnumbered Primary Matrix H2>

| Dimension | ... |
| :--- | :--- |
| ... | ... |

---

## Decision & Change Log

- **YYYY-MM-DD:** <1 concise sentence describing what shipped, pivoted, or was fixed.>
- **YYYY-MM-DD:** <Earlier entry, reverse-chronological.>
```

### Hard Formatting Rules
- **Unnumbered H2 headings only** — never write `## 1.`, `## 2.`, etc.
- **Required `> [!NOTE]` banner** directly below `**Last Updated:**` / `**Last Change:**` declaring single source of truth + zero-PII/secrets.
- **One primary matrix table** (no duplicate appendix tables listing the same paths or rules twice).
- **Flat reverse-chronological changelog** — `- **YYYY-MM-DD:** <1 concise sentence>` bullets only; no nested `###` date subheadings or multi-paragraph walls of text.
- **Compact footprint** — keep the entire doc scannable on ~1–2 screens (~30–65 lines).

---

## 3. Three Standard Archetypes

Choose the primary matrix heading & rows that match the doc type:

1. **Comparison / Surface Matrix** (`## Side-by-Side Matrix`):
   - **Columns:** One column per tool / surface / app.
   - **Rows:** `Audience`, `Data Source`, `Primary Action`, `Key Features`, `Visual Design`, `Live URLs / Entrypoints`, `Repos & Local Paths`.
2. **Requirements / Guardrails Spec** (`## Core Requirements & Invariants`):
   - **Columns:** `Area`, `Requirement / Invariant`, `Status`, `Verification`.
3. **History / Status Log** (`## Project Snapshot`):
   - **Columns:** `Dimension` × one column per active project/plugin/skill.
   - **Rows:** `Audience / Scope`, `Current State`, `Key Capabilities`, `Core Guardrails`, `Entrypoints & Artifacts`, `Repos & Local Paths`.

---

## 4. Bump-to-Top Protocol (Staying #1 in Artifacts)

Because the Artifacts list sorts by `Last Edited` descending, creating a new plan, mock, or walkthrough pushes older artifacts down.

Whenever this conversation already has a pinned doc (`📌_*.md`, `📋_*.md`, or `🗺️_*.md`) and you write or update another user-facing artifact or ship a project change:
1. Update the pinned doc **last** in that turn (append/update the matrix or top bullet of `## Decision & Change Log` and bump `**Last Updated:**` + `**Last Change:**`).
2. Keep updates surgical via `edit_file` (never clobber prior decisions or rewrite from stale memory).
3. Avoid noisy empty timestamp bumps if no content changed (unless the user explicitly asks to re-pin).

---

## 5. Repo Mirror & Pre-Save Compliance Checklist

- **Two-way Repo Mirror:** If the pinned doc maps to a canonical file inside a repo (e.g., `JOB_TOOLS_COMPARISON.md`), update both files in the **same turn** and note the mirror path in `**Last Change:**`.
- **Pre-Save Checklist:**
  1. Filename matches `📌|📋|🗺️_<2-4_snake_words>.md` inside `<Artifact Directory>` (`UserFacing: true`, `RequestFeedback: false`).
  2. Header has exact `**Last Updated:**` (ISO-8601 + timezone, two trailing spaces) and `**Last Change:**`.
  3. `> [!NOTE]` single-source-of-truth + zero-PII banner sits right below HEAD.
  4. All `##` headings are unnumbered; only one primary archetype matrix table.
  5. `## Decision & Change Log` uses flat `- **YYYY-MM-DD:**` reverse-chronological bullets.
  6. Zero passcodes, API keys, OAuth tokens, phone numbers, home addresses, or unrelated private calendar/chat items.
