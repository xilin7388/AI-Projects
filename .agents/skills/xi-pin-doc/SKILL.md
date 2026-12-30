---
name: xi-pin-doc
description: Saves and maintains key project requirements, architecture specs, and side-by-side comparison docs as emoji-prefixed Artifacts (📌_<slug>.md) pinned to the very top of the Antigravity Artifacts dropdown. Enforces a Bump-to-Top protocol so the pinned doc stays #1 as new plans, mocks, or walkthroughs are added, with optional repo mirroring and strict privacy scrubbing. Use whenever the user invokes /xi-pin-doc or asks to pin, save, or maintain a key project reference or requirements doc in Artifacts.
---

# Pinned Project Reference Artifacts (`/xi-pin-doc`)

Antigravity's **Artifacts** dropdown derives each entry's label from its filename and orders entries by **`Last Edited` descending**. This skill keeps your key project requirements, specs, and architecture comparisons immediately visible at **#1** with a leading emoji.

---

## 1. Naming & Emoji Convention

Always write pinned docs directly inside `<Artifact Directory>` with `UserFacing: true` and `RequestFeedback: false`:

- **Default pinned reference / requirements doc:** `📌_<short_slug>.md`
  - Example: `📌_project_requirements.md` → renders as **`📌 Project Requirements`**
  - Example: `📌_job_tools_comparison.md` → renders as **`📌 Job Tools Comparison`**
- **Optional secondary emojis** (only when a conversation needs 2+ distinct pinned docs):
  - `📋_<slug>.md` — PRD / Requirements & Acceptance Criteria
  - `🗺️_<slug>.md` — Architecture / System Matrix / Surface Comparison
- Keep `<short_slug>` to **2–4 lowercase snake_case words** so the dropdown title never truncates.

---

## 2. Standard Pinned Document Structure

Include these sections (omitting any that don't apply):

1. **HEAD Metadata:**
   - `**Last Updated:**` exact ISO-8601 timestamp with timezone
   - `**Last Change:**` concise 1-line summary of the latest update
2. **Scope & Core Requirements:** Locked-in specs, invariants, and explicit exclusions/rejections.
3. **Key Architecture / Comparison Matrix:** Surfaces, URLs, data sources, repos, and visual/technical stack.
4. **Decision & Change Log:** Reverse-chronological dated bullets so critical decisions survive context compaction.

---

## 3. Bump-to-Top Protocol (Staying #1 in Artifacts)

Because the Artifacts list sorts by `Last Edited` descending, creating a new plan, mock, or walkthrough will push older artifacts down.

Whenever this conversation already has a `📌_*.md` (or `📋_*.md` / `🗺️_*.md`) pinned artifact and you write or update any other user-facing artifact or ship a project change:
1. Update the pinned artifact **last** in that turn (adding any new decision, URL, or status change and bumping `**Last Updated:**` + `**Last Change:**`).
2. Keep updates surgical via `edit_file` (never clobber prior decisions or rewrite the whole file from stale memory).
3. If no content changed but a new non-pinned artifact pushed it down, update `**Last Updated:**` only when the user asks to re-pin it (avoid noisy empty churn).

---

## 4. Optional Repo Mirror & Mandatory Privacy Scrub

- **Two-way Repo Mirror:** If the pinned doc corresponds to a canonical file inside a project repository (e.g., `JOB_TOOLS_COMPARISON.md` or `PROJECT_REQUIREMENTS.md`), update both the repo file and the `<Artifact Directory>/📌_*.md` artifact in the **same turn**.
- **Zero Secrets or PII:** Never write passcodes, API keys, OAuth tokens, personal phone numbers, home addresses, or unrelated private calendar/chat items into a pinned artifact.
