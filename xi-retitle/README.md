# `xi-retitle` — Antigravity Conversation Retitler Skill

A lightweight Google Antigravity Agent Skill (`/xi-retitle`) that generates and updates conversation titles to **2–4 words in Title Case** with a **leading emoji** and a **locked anchor** (`<Emoji> <AnchorWord>`) that persists across topic pivots.

- `🍔 Food Recipes` → `🍔 Food Videos` → `🍔 Food Video Lighting`
- `📕 Learning Git Basics` → `📕 Learning Slash Commands` → `📕 Learning Personal Agent Skills`

## Repository Structure

```text
AI-Projects/
├── .agents/
│   └── skills/
│       └── xi-retitle/
│           └── SKILL.md                    # Canonical Antigravity skill definition (repo root)
└── xi-retitle/
    ├── README.md                           # Quick start & usage
    ├── HANDOFF.md                          # Project state, design decisions & roadmap
    └── REFERENCES.md                       # Verified Antigravity docs, limits & upstream trackers
```

## Installation & Setup

### Option 1: Use in this repository (automatic)
Antigravity automatically discovers [`.agents/skills/xi-retitle/SKILL.md`](../.agents/skills/xi-retitle/SKILL.md) at the repo root in any Desktop App, CLI, IDE, or Remote Agent session attached to `AI-Projects`.

### Option 2: Enable across all local projects (App + CLI + IDE)
Add the repo's `.agents/skills` directory to `~/.gemini/config/skills.json` using an **absolute path**:

```json
{
  "entries": [
    { "path": "/absolute/path/to/AI-Projects/.agents/skills" }
  ]
}
```

Or copy/symlink `.agents/skills/xi-retitle` directly into `~/.gemini/config/skills/xi-retitle/`. In Antigravity CLI, run `/skills reload` (or start a new conversation) to refresh slash commands.

### Option 3: Sync to Remote Agents (Cloud / Web)
Upload [`.agents/skills/xi-retitle/SKILL.md`](../.agents/skills/xi-retitle/SKILL.md) under **Customizations > Skills** (or save via `save_skill` / `update_skill`) so `/xi-retitle` is available even in sessions without a connected repository.

## Usage

Invoke on demand inside any Antigravity chat:

| Command | Behavior |
| :--- | :--- |
| `/xi-retitle` | Generates/updates the 2–4 word title while keeping the locked `<Emoji> <AnchorWord>`. |
| `/xi-retitle <hint>` | Steers the 1–3 dynamic words (e.g., `/xi-retitle focus on lighting`). |
| `/xi-retitle current: 🍔 Food Recipes` | Extracts and locks the anchor from a title you already set manually. |
| `/xi-retitle anchor: 🍳 Cooking` | Explicitly overrides or restores the locked anchor (e.g., after `/compact`). |
| `/xi-retitle options` | Shows 3 ranked candidates sharing the exact same locked anchor. |

> **Current Antigravity note:** Because Antigravity does not yet expose an official programmatic conversation-rename tool or hook, `/xi-retitle` outputs a one-click copyable title block (for App/Web header or sidebar `⋮ → Rename`) and a ready-to-paste `/rename <Title>` block (for CLI). If Antigravity adds an official rename tool later, the skill is already instructed to call it automatically.

## Docs

- See [`HANDOFF.md`](./HANDOFF.md) for full architecture, locked design decisions, and roadmap.
- See [`REFERENCES.md`](./REFERENCES.md) for verified Antigravity documentation links, discovery precedence, size/token budgets, and upstream feature-request trackers.
