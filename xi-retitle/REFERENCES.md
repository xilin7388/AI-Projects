# Technical References: Antigravity Skills, Hooks & Conversation Naming

**Last Verified:** 2026-12-07

Curated official documentation, schemas, discovery rules, and upstream issue trackers supporting the `xi-retitle` skill and future Antigravity customization work in this repository.

---

## 1. Official Antigravity Documentation

| Topic | URL | Why It Matters for This Repo |
| :--- | :--- | :--- |
| **Agent Skills** | https://antigravity.google/docs/skills/ | `SKILL.md` manifest format, progressive disclosure, negative triggers, surface paths, and hard size/token budgets. |
| **Customization Discovery** | https://antigravity.google/docs/customization-discovery/ | Scan depth (1 level), precedence rules, `skills.json` manifests, and reloading (`/skills reload`). |
| **Build Plugins** | https://antigravity.google/docs/build-plugins/ | `plugin.json` schema (`v1`), `disable-model-invocation` frontmatter field, and `agy plugin validate --strict`. |
| **Plugins Overview** | https://antigravity.google/docs/plugins/ | Installing plugins from GitHub URLs or local paths, Remote Agents plugin behavior. |
| **Lifecycle Hooks** | https://antigravity.google/docs/hooks/ | `hooks.json` schema, supported events (`SessionStart`, `PreToolUse`, `PostToolUse`, `PreInvocation`, `PostInvocation`, `Stop`), and stdin/stdout contracts. |
| **CLI Commands Reference** | https://antigravity.google/docs/cli/reference/ | Complete table of CLI slash commands (`/rename <name>`, `/skills reload`, `/resume`, `/title`) and `agy` subcommands. |
| **CLI Terminal Title Customization** | https://antigravity.google/docs/cli/title/ | Documents `title.sh` (note: controls **terminal window title**, not saved conversation title). |
| **CLI `/title` Command** | https://antigravity.google/docs/cli/commands/title/ | Interactive toggle for terminal window title updates (`/title on|off`). |
| **Search & Command Palette** | https://antigravity.google/docs/search/ | How renamed conversation titles are indexed and ranked in `Cmd+K`/`Ctrl+K` search and CLI `/resume`. |
| **`/agy-customizations` Command** | https://antigravity.google/docs/commands/agy-customizations/ | Built-in command that loads Antigravity's customization reference into agent context. |
| **`/learn` Command** | https://antigravity.google/docs/commands/learn/ | Built-in command for capturing session tweaks as reviewable updates to existing skills or rules. |
| **Rules** | https://antigravity.google/docs/rules/ | Distinction between Rules (persistent constraints) and Skills (on-demand procedures). |
| **Workflows to Skills Migration** | https://antigravity.google/docs/migration/workflows-to-skills/ | Legacy `.agents/workflows/` → modern `.agents/skills/<name>/SKILL.md` conventions. |

---

## 2. Upstream Issues & Community Threads (Conversation Renaming)

Track these threads for official programmatic conversation-title support:

- **Feature Request (Google AI Developers Forum, Nov 22, 2026):**
  [Expose an official way for agents or hooks to read and set the current conversation title](https://discuss.ai.google.dev/t/feature-request-expose-an-official-way-for-agents-or-hooks-to-read-and-set-the-current-conversation-title/203624)
  *Proposes `get_conversation_title` / `set_conversation_title` agent tools or a `{"setTitle": "..."}` hook output field.*
- **Cross-Posted CLI GitHub Issue:**
  https://github.com/google-antigravity/antigravity-cli/issues/1734
- **Related CLI Conversations Issue:**
  https://github.com/google-antigravity/antigravity-cli/issues/602
  *Notes that reading/touching `~/.gemini/antigravity-cli/conversations/*.db` directly is fragile and unsupported.*
- **Manual Renaming Behavior (Antigravity 2.0 App vs. IDE):**
  https://discuss.ai.google.dev/t/antigravity-2-0-ide-rename-session-conversation-name/168243
  *Documents manual UI renaming via the top title header or sidebar `⋮ → Rename`.*

---

## 3. Quick Technical Reference

### A. Skill Discovery Paths Across Surfaces

| Scope / Surface | Path | Notes |
| :--- | :--- | :--- |
| **Workspace / Git Repo** (App, CLI, IDE, Remote Agents) | `<repo>/.agents/skills/<skill-name>/SKILL.md` | Scanned up to `.git` root; **1 level deep** inside `skills/`. Legacy `.agent/skills/` still recognized; prefer `.agents/skills/`. |
| **Personal Global** (App + CLI + IDE) | `~/.gemini/config/skills/<skill-name>/SKILL.md` | Shared across all local projects and all three desktop/CLI surfaces. |
| **CLI-Only Personal** | `~/.gemini/antigravity-cli/skills/` and `~/.gemini/skills/` | Read by CLI only (not App). **Outranks** all other scopes in CLI. |
| **Remote Agents Personal** | `Customizations > Skills` (or `save_skill` tool) | Synced to cloud Remote Agent sessions automatically. |
| **Discovery Manifest** | `.agents/skills.json` or `~/.gemini/config/skills.json` | Adds external/nested skill folders (`entries`, `inherits`, `exclude`). No `~` expansion; no wildcards. |

**Precedence order (highest → lowest):**
1. Personal folder in shared repo (`.gemini/config.json` → `personal_customization_dir`)
2. Workspace `.agents/skills/` and workspace manifests
3. Personal `~/.gemini/config/skills/` and personal manifests
4. Built-in skills
*(Exception: CLI-only `~/.gemini/antigravity-cli/skills/` and `~/.gemini/skills/` override all of the above in CLI.)*

### B. `SKILL.md` Frontmatter & Budget Limits

```yaml
---
name: xi-retitle              # Optional (defaults to folder); lowercase kebab-case, 1-64 chars
description: >-               # Required; 1-1,024 chars; third-person + explicit negative triggers
  ...
# disable-model-invocation: true  # Optional (default false): force explicit /<name> invocation only
---
```

| Limit | Threshold | Runtime Behavior |
| :--- | :--- | :--- |
| Per-read file ceiling | 800 lines or 46,080 bytes (45 KiB) | Single-pass on-demand read cap |
| Preloaded body limit | 24,000 bytes (24 KB) | Truncates from bottom; `agy plugin validate` warns |
| Aggregate customization budget | 20,000 tokens | Shared across all active skills, subagents, workflows, and MCP tools (largest evicted first to name-only) |
| Agent Skills open standard bounds | `name` ≤ 64 chars, `description` ≤ 1,024 chars, body < 500 lines | Portability & reliable single-read loading |

### C. Lifecycle Hooks Contract (`hooks.json`) Summary

- **Locations:** `.agents/hooks.json` (workspace), `~/.gemini/config/hooks.json` (global), or `<plugin-root>/hooks.json`.
- **Events:** `SessionStart`, `PreToolUse`, `PostToolUse`, `PreInvocation`, `PostInvocation`, `Stop`.
- **Common stdin JSON fields:** `conversationId`, `workspacePaths`, `transcriptPath`, `artifactDirectoryPath`, `modelName`, `lastUserInput`, `hookEventName`, `cwd`.
- **Title support:** None as of 2026-12-07 (stdout contracts only support `decision`, `reason`, `overwrite`, `permissionOverrides`, `injectSteps`, `terminationBehavior`).

### D. Plugin Packaging Reference (Optional Future Path)

If converting this repository into an installable Antigravity plugin:
- Place `plugin.json` at repo root (or `.antigravity-plugin/plugin.json` for multi-tool repos) with `"$schema": "https://antigravity.google/schemas/v1/plugin.json"`.
- Store plugin skills at `skills/<skill-name>/SKILL.md` (or point `plugin.json` `"skills": ["./.agents/skills"]`).
- Validate and install via CLI:
  ```bash
  agy plugin validate --strict .
  agy plugin install .
  ```
- Note: Plugin-bundled skills are namespaced as `<plugin>:<skill>` to prevent collisions.
