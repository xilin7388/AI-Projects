# `antigravity-toolkit`

Personal Antigravity playbooks, portable global rules, Marketplace evaluations, and live-verified **Build vs. Borrow** open-source GitHub research across 5 consumer & productivity verticals: **Travel**, **Food & Dining**, **Logistics & Planning**, **Job Hunting**, and **Consumer Product Deep Research**.

> **Start here for new agent sessions:** Read [`HANDOFF.md`](./HANDOFF.md) first for current status, locked decisions, 2026 platform constraints, and copy-paste starter prompts.

---

## Folder Map

```text
antigravity-toolkit/
├── README.md                                 # This file: overview & quick start
├── HANDOFF.md                                # Agent continuation doc: state, decisions, guardrails & roadmap
├── REFERENCES.md                             # Official Antigravity docs, 60s vetting checklist & platform trackers
├── rules/
│   └── suggest_slash_commands.md             # Portable color-coded slash-command coaching global rule
└── research/
    ├── MASTER_BUILD_VS_BORROW_GUIDE.md       # Unified 6,255-word playbook (135 distinct verified repos)
    ├── verification.md                       # Live gh-api verification scorecard (156/156 URLs HTTP 200)
    └── verticals/
        ├── travel.md                         # Flights, hotels, awards, points/FHR, travel MCPs
        ├── food.md                           # Restaurants, Google Maps, Michelin, Tabelog, groceries, reservations
        ├── logistics.md                      # Self-hosted trip planners, booking parsers, transit, VROOM routing
        ├── jobs.md                           # Public ATS APIs, JobSpy, LinkedIn ban tiers, comp/review tools
        └── products.md                       # Post-shutdown Reddit/BIFL, YouTube teardowns, stealth crawlers, price trackers
```

---

## Quick Start

### 1. Install the Portable Slash-Command Coaching Rule on Any Machine
Copy [`rules/suggest_slash_commands.md`](./rules/suggest_slash_commands.md) into your machine's global rules directory:

```bash
mkdir -p ~/.gemini/config/rules
cp antigravity-toolkit/rules/suggest_slash_commands.md ~/.gemini/config/rules/suggest_slash_commands.md
```

*(Note: Every `.md` file inside `~/.gemini/config/rules/` **must** start with YAML frontmatter declaring `trigger: always_on`, `model_decision`, `glob`, or `manual`; files missing frontmatter are silently ignored by Antigravity.)*

### 2. Borrow-First Shared Core Stack (Powers All 5 Verticals)
Before writing any custom scraper, install this lean shared foundation (full details & verdicts in [`research/MASTER_BUILD_VS_BORROW_GUIDE.md`](./research/MASTER_BUILD_VS_BORROW_GUIDE.md)):
- **Google Maps Places & Deep Reviews:** `cablate/mcp-google-map` (official API MCP) + `gosom/google-maps-scraper` (built-in MCP + Skill, zero API key)
- **Post-Lockdown Reddit & Fresh Social:** `mvanhorn/last30days-skill` (native `SKILL.md` + MCP) + `jordanburke/reddit-mcp-server` (keyless Arctic Shift fallback) + local `ArthurHeitmann/arctic_shift` DuckDB dumps
- **Stealth Web & Clean Markdown Crawling:** `D4Vinci/Scrapling` (native MCP + skill) + `unclecode/crawl4ai`
- **Antigravity Marketplace Free Non-Coding Picks:** `Elephant-Goldfish Model` *(installed)*, `Keenable` *(keyless web Markdown reader)*, `Scientific Literature` *(peer-reviewed studies/trials)*

### 3. Build Only the Real Gaps
Custom skills built from this research will live under the repository root's [`.agents/skills/<skill-name>/SKILL.md`](../.agents/skills/) so Antigravity auto-discovers them across Desktop App, CLI, IDE, and Remote Agents. See [`HANDOFF.md`](./HANDOFF.md#6-recommended-next-steps--roadmap) for the prioritized build backlog.
