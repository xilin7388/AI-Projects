# AI-Projects

Personal repository for AI agent skills, tools, workflows, and experiments.

## Projects

| Project | Description | Docs | Skill / Entrypoint |
| :--- | :--- | :--- | :--- |
| **`xi-retitle`** | Antigravity conversation retitler skill (`/xi-retitle`) — 2–4 word Title Case titles with a leading emoji and sticky locked anchor across topic pivots. | [README](./xi-retitle/README.md) · [HANDOFF](./xi-retitle/HANDOFF.md) · [REFERENCES](./xi-retitle/REFERENCES.md) | [`.agents/skills/xi-retitle/SKILL.md`](./.agents/skills/xi-retitle/SKILL.md) |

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
