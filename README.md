# AI-Projects

Personal repository for AI agent skills, tools, workflows, and experiments.

## Projects

| Project | Description | Docs | Skill / Entrypoint |
| :--- | :--- | :--- | :--- |
| **`xi-retitle`** | Antigravity conversation retitler skill (`/xi-retitle`) — 2–4 word Title Case titles with a leading emoji and sticky locked anchor across topic pivots. | [README](./xi-retitle/README.md) · [HANDOFF](./xi-retitle/HANDOFF.md) · [REFERENCES](./xi-retitle/REFERENCES.md) | [`.agents/skills/xi-retitle/SKILL.md`](./.agents/skills/xi-retitle/SKILL.md) |
| **`xi-hierarchy-diagram`** | Monospace Unicode/ASCII hierarchy & data-flow ("plumbing") diagram skill (`/xi-hierarchy-diagram`) with conditional Plain English + Technical "Where Every Copy Lives" breakdown for cloud architectures. | — | [`.agents/skills/xi-hierarchy-diagram/SKILL.md`](./.agents/skills/xi-hierarchy-diagram/SKILL.md) |
| **`xi-sync-skills`** | One-command skill sync (`/xi-sync-skills`) that auto-detects Mac vs. Cloud, safely pulls `.agents/skills/` from GitHub, verifies `skills.json` / duplicates, and mirrors skills into Cloud Customizations. | — | [`.agents/skills/xi-sync-skills/SKILL.md`](./.agents/skills/xi-sync-skills/SKILL.md) |
| **`xi-btw-cloud`** | Cloud Remote Agents `/btw` & read-only `/fork` bridge (`/xi-btw-cloud`) — spawns 1 read-only swarm worker forked from `@coordinator`'s live context, plus an official Antigravity rollout/deprecation checker. | [`rollout_tracker.md`](./.agents/skills/xi-btw-cloud/references/rollout_tracker.md) | [`.agents/skills/xi-btw-cloud/SKILL.md`](./.agents/skills/xi-btw-cloud/SKILL.md) |
| **`xi-restaurant-scout`** | Zero-API-key Google Maps restaurant, bar & place discovery skill (`/xi-restaurant-scout`) powered by `gosom/google-maps-scraper` + optional spatial Michelin Guide CSV tagging (`tag` / `only` / `off`) and walkable venue pairings. | — | [`.agents/skills/xi-restaurant-scout/SKILL.md`](./.agents/skills/xi-restaurant-scout/SKILL.md) |
| **`xi-travel`** | General-purpose Airbnb trip-planning & multi-target stay research skill (`/xi-travel`) — extracts real bed layouts & checkout totals, computes one GPS estimate per listing across N targets with seasonal road checks, and outputs a 3-tab Google Sheet ranked by price per person. | [README](./xi-travel/README.md) · [HANDOFF](./xi-travel/HANDOFF.md) · [DECISIONS](./xi-travel/DECISIONS.md) | [`.agents/skills/xi-travel/SKILL.md`](./.agents/skills/xi-travel/SKILL.md) |
| **`antigravity-toolkit`** | Portable Antigravity slash-command coaching rule, 118-plugin Marketplace audit, and live-verified 5-vertical Build-vs-Borrow GitHub research (Travel, Food, Logistics, Jobs, Consumer Products). | [README](./antigravity-toolkit/README.md) · [HANDOFF](./antigravity-toolkit/HANDOFF.md) · [REFERENCES](./antigravity-toolkit/REFERENCES.md) · [Master Guide](./antigravity-toolkit/research/MASTER_BUILD_VS_BORROW_GUIDE.md) | [`rules/suggest_slash_commands.md`](./antigravity-toolkit/rules/suggest_slash_commands.md) |

## Repository Layout

```text
.
├── .gitignore
├── README.md                               # Monorepo index & skill setup
├── .agents/
│   └── skills/
│       └── <skill-name>/
│           └── SKILL.md                    # Canonical Antigravity skills (auto-discovered at repo root)
└── <project-name>/
    ├── README.md                           # Project overview & usage
    ├── HANDOFF.md                          # Project status, locked decisions & roadmap
    └── REFERENCES.md                       # Curated technical docs & upstream trackers
```

> **Why `.agents/skills/` stays at repo root:** Antigravity scans `.agents/skills/` **1 level deep** from the `.git` root across Desktop App, CLI, IDE, and Remote Agents. Keeping skills under `.agents/skills/<skill-name>/SKILL.md` enables zero-config discovery whenever this repo is attached, while each project's documentation and supporting code stay neatly organized in its own top-level folder.

## Using Skills Locally Across All Projects

To expose every skill in this repo across all local Desktop App, CLI, and IDE sessions without copying files, add the **absolute path** to `.agents/skills` in `~/.gemini/config/skills.json`:

```json
{
  "entries": [
    { "path": "/absolute/path/to/AI-Projects/.agents/skills" }
  ]
}
```

Then run `/skills reload` in Antigravity CLI (or start a new chat). For cloud Remote Agents without a connected repo, keep personal skills synced in **Customizations > Skills** (or via `update_skill` / `save_skill`).

## Conventions

- Keep every file in this repository free of personal PII, private Drive IDs, email addresses, and secrets.
- When updating any project's `HANDOFF.md`, bump `**Last Updated:**` (ISO-8601 with timezone) and `**Last Change:**`.
- Before editing a skill in `.agents/skills/`, verify parity with any live copy in personal **Customizations > Skills** and re-check `SKILL.md` size/token limits.
