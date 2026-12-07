# Project Handoff: `xi-retitle` (Antigravity Conversation Retitler Skill)

**Last Updated:** 2026-12-07T14:31:33-08:00
**Last Change:** Bootstrapped `xi-retitle` into `xilin7388/AI-Projects` multi-project repo (`.agents/skills/xi-retitle/SKILL.md` at repo root, docs under `xi-retitle/`) and verified exact parity with live personal skill

---

## 1. Project Overview

`xi-retitle` is a personal Google Antigravity (AGY) Agent Skill that generates and updates the title of the active conversation to **2–4 words in Title Case** with a **leading emoji** and a **locked sticky anchor** (`<Emoji> <AnchorWord>`).

**Problem solved:** Long conversations frequently pivot away from their opening prompt. Updating the title keeps sidebar threads searchable and relevant, while locking the leading `<Emoji> <AnchorWord>` preserves visual continuity so you never lose track of which thread is which.

**Examples:**
- `🍔 Food Recipes` → pivot → `🍔 Food Videos` → pivot → `🍔 Food Video Lighting`
- `📕 Learning Git Basics` → pivot → `📕 Learning Slash Commands` → pivot → `📕 Learning Personal Agent Skills`

---

## 2. Current State (What Is Already Done)

- **Git repository initialized (`xilin7388/AI-Projects`):** Bootstrapped in multi-project layout with canonical skill at repo root `.agents/skills/xi-retitle/SKILL.md` and project docs under `xi-retitle/` (`README.md`, `HANDOFF.md`, `REFERENCES.md`), plus top-level `README.md` and `.gitignore`.
- **Live personal skill verified in sync:** `xi-retitle` (saved via Antigravity's `save_skill` tool) was checked via `lookup_skill("xi-retitle")` and confirmed to match `.agents/skills/xi-retitle/SKILL.md` verbatim.
- **Size & token budget verified:**
  - `name`: `10 / 64` chars (`xi-retitle`)
  - `description`: `458 / 1,024` chars (includes explicit positive & negative triggers)
  - Markdown body: `122` lines / `5,993` bytes (well within the 500-line recommendation and 24,000-byte preloaded body limit)

---

## 3. Locked Design Decisions

Preserve these settled decisions unless the user explicitly asks to change them:

| Dimension | Locked Decision | Rationale |
| :--- | :--- | :--- |
| **Skill name** | `xi-retitle` (`/xi-retitle`) | Avoids collision with built-in Antigravity CLI commands `/rename` and `/title`. |
| **Title format** | `<Emoji> <AnchorWord> <DynamicTail>` (single space after emoji, Title Case, acronym preservation) | Clean, consistent visual scan across App, Web, and CLI sidebars. |
| **Word count** | **2–4 words total** (1 anchor word + 1–3 dynamic words) | Short enough not to truncate in narrow sidebars while still specific. |
| **Anchor strategy** | **Per-conversation anchor** derived from original opening topic on first run, then locked | Keeps each thread identifiable across pivots without requiring a rigid global taxonomy. |
| **Anchor persistence** | Assistant prints `Anchor: <Emoji> <AnchorWord>`; subsequent runs scan prior turns for it | Works uniformly across cloud Remote Agents, Desktop App, IDE, and CLI with zero external state files. |
| **Trigger behavior** | **On-demand only** (`/xi-retitle` or explicit rename request) | Negative triggers block unsolicited firing during normal pivots or code/git/file renames. |
| **Output format** | Minimal copy-ready title block + CLI `/rename <Title>` block + locked `Anchor:` footer | Zero friction across both GUI (App/Web) and terminal (CLI) workflows. |
| **Modifiers supported** | `anchor: <Emoji> <Word>`, `current: <Title>`, `<steering hint>`, `options` | Covers compaction recovery, pre-existing manual titles, steering, and 3-choice mode. |
| **Future-proofing** | Check active tools for an official rename tool first; fall back to copy-ready output | Automatically upgrades to one-step programmatic renaming when Antigravity ships an API. |

---

## 4. Critical Platform Constraint (Verified as of 2026-12-07)

**Antigravity does not currently expose any official programmatic way for an agent, skill, or lifecycle hook to directly edit the active conversation's title.**

Verified across all Antigravity surfaces:
1. **Built-in agent tools:** No `set_conversation_title` or `rename_conversation` tool exists in App, CLI, IDE, or Remote Agents.
2. **Lifecycle hooks (`hooks.json`):** `SessionStart`, `PreToolUse`, `PostToolUse`, `PreInvocation`, `PostInvocation`, and `Stop` have no title-mutation field in their stdout JSON contract.
3. **Antigravity CLI (`agy`):**
   - `/rename <name>` is a **user-only** interactive TUI slash command (agents cannot invoke slash commands directly).
   - `agy conversations` supports `list`, `clean`, and `compact` only — no `rename` subcommand.
   - `/title` and `title.sh` control the **terminal window title**, not the saved conversation title.
   - Direct edits to `~/.gemini/antigravity-cli/conversations/*.db` are explicitly unsupported/fragile and do not exist in Remote Agents.
4. **Antigravity App / Web / Remote Agents:** Conversations are renamed manually via the chat header title banner or sidebar `⋮ → Rename`.

> **Guardrail for future agents working on this repo:** Never implement workarounds that mutate internal SQLite `.db` files, probe undocumented host/local APIs, or use browser/GUI automation to click rename menus. Wait for official Antigravity tool or hook support (tracked in `REFERENCES.md`).

---

## 5. Repo Integration & Sync Strategy

When initializing this Git repository, keep `.agents/skills/xi-retitle/SKILL.md` as the **single source of truth in Git**, then wire it into whichever surfaces you use:

1. **Repo-scoped (automatic):** Commit `.agents/skills/xi-retitle/SKILL.md` to the Git repo. Antigravity automatically discovers it in any workspace/Remote Agent session attached to the repo.
2. **All local projects (Desktop App + CLI + IDE) without duplicating files:** Point `~/.gemini/config/skills.json` at the checked-out repo's `.agents/skills` folder using an **absolute path** (Antigravity does not expand `~` inside manifests):
   ```json
   {
     "entries": [
       { "path": "/absolute/path/to/AI-Projects/.agents/skills" }
     ]
   }
   ```
3. **Cloud Remote Agents (across non-repo chats):** Keep the personal skill synced in **Customizations > Skills** (or update via `update_skill` / `save_skill` with `overwrite: true` whenever `.agents/skills/xi-retitle/SKILL.md` changes in Git).
4. **Precedence reminder:** Workspace `.agents/skills/` overrides personal `~/.gemini/config/skills/` on the same skill name. In CLI only, `~/.gemini/antigravity-cli/skills/` and `~/.gemini/skills/` override everything else — avoid stale duplicate copies there.

---

## 6. Recommended Next Steps / Roadmap

1. ~~**Bootstrap the Git repo:**~~ *(Done — initialized and pushed to `xilin7388/AI-Projects` with `.agents/skills/xi-retitle/SKILL.md` at repo root and docs under `xi-retitle/`.)*
2. **Add automated CI / lint checks (optional):**
   - Validate YAML frontmatter (`name` kebab-case ≤ 64 chars matching folder name, `description` ≤ 1,024 chars, body < 500 lines and < 24,000 bytes).
   - Add a lightweight prompt/regression test fixture verifying pivot scenarios, acronym preservation, and word-count bounds.
3. **Consider optional enhancements as you use `/xi-retitle`:**
   - **Strict slash-command-only mode:** Add `disable-model-invocation: true` to `SKILL.md` frontmatter if you ever want `/xi-retitle` to fire *only* on explicit `/xi-retitle` invocation (and never on natural-language phrasing).
   - **Personal emoji/anchor preference table:** Optionally add a `references/anchors.md` file (loaded on demand) if you want consistent emojis for recurring domains (e.g., food, travel, learning, coding).
   - **Plugin packaging:** If you expand this repo into a multi-skill personal toolkit, add `plugin.json` (schema in `xi-retitle/REFERENCES.md`) and validate with `agy plugin validate --strict .`. Note that plugin skills are namespaced as `<plugin>:<skill>`.
4. **Watch upstream for official rename API:** Monitor `discuss.ai.google.dev/t/203624` and `google-antigravity/antigravity-cli#1734`. When Antigravity ships a conversation-title tool or hook output field, update **Step 3** of `SKILL.md` with the exact official tool name and parameter schema.

---

## 7. Multi-Agent Handoff Checklist (For the Next Agent)

Before making changes in this repository:
1. Read `xi-retitle/HANDOFF.md` (check `Last Updated` / `Last Change`), `xi-retitle/REFERENCES.md`, and `.agents/skills/xi-retitle/SKILL.md`.
2. Verify whether the live personal skill (`lookup_skill("xi-retitle")`) matches `.agents/skills/xi-retitle/SKILL.md` in Git so neither drifts.
3. Keep all files in this repo 100% free of personal PII, private Drive IDs, email addresses, or unrelated personal configuration.
4. After modifying `SKILL.md`, re-verify size/token bounds and update `Last Updated` + `Last Change` in `xi-retitle/HANDOFF.md`.
