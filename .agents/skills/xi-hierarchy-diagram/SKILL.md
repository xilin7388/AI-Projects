---
name: xi-hierarchy-diagram
description: Renders crisp, column-aligned Unicode/ASCII hierarchy and data-flow ("plumbing") diagrams inside fenced text blocks using bracketed [System] headers, ├─/└─ tree branches, and labeled directional arrows (<--sync-->, ───action───►, vertical │/▼). For cloud, multi-environment, or sync architectures, automatically pairs the diagram with a Plain English + Technical "Where Every Copy Lives" inventory separating each physical/cloud storage layer (ignored for non-infrastructure diagrams). Use whenever the user invokes /xi-hierarchy-diagram or asks to visualize or explain a hierarchy, system architecture, cloud storage plumbing, sync topology, or parent-child data flow.
---

# Hierarchy & Plumbing Diagram (`/xi-hierarchy-diagram`)

Generate clean, scannable, monospace Unicode/ASCII diagrams that explain **both hierarchy (parent → child structure) and plumbing (how data, syncs, or triggers flow between systems)** without clunky ASCII boxes that break across desktop, mobile, and terminal screens.

When used on a **cloud, distributed, or multi-environment architecture**, pair the diagram with a structured **"Where Every Copy Lives"** companion breakdown so the user knows the exact physical/cloud home of every component (and skip that companion section for non-infrastructure diagrams).

## Core Visual Grammar

Always wrap the diagram in a fenced ` ```text ` code block with a **2-space left margin** and **spaces only** (never tabs).

| Element | Exact Syntax | Purpose |
| :--- | :--- | :--- |
| **System / Domain Header** | `[System Name]` | Lightweight bracketed anchor (no heavy `+----+` borders) |
| **Tree Branch (middle)** | ` ├─ Child item` | Child component under a `[System]` header (1-space indent) |
| **Tree Branch (last)** | ` └─ Last child` | Final child component under a `[System]` header |
| **Wrapped Child Detail** | ` │   > Sub-detail` | Continuation line under a `├─` child (or `     > Sub-detail` under `└─`) |
| **Two-Way Sync Arrow** | `<--mechanism-->` | Bidirectional sync/pipe (`<--tool-->` or `<---verb--->`) |
| **One-Way Flow Arrow** | `───action───►` | Unidirectional push, injection, trigger, or copy (`─` U+2500, `►` U+25BA) |
| **Vertical Drop Flow** | `│` then `▼` | Top-to-bottom transfer (`│` U+2502, `▼` U+25BC) with optional `(condition)` left and `action` right |
| **Right-Column Note** | `(plus ...)` | Secondary detail aligned directly under a right-column target |

## 3-Zone Column Layout

Organize every diagram into three cleanly aligned visual zones:

1. **Left Zone (Origin / Hierarchy):** `[Parent System]` header with sibling paths or `├─` / `└─` child items underneath.
2. **Middle Zone (Plumbing / Mechanism):** Labeled horizontal arrows (`<--...-->` or `───...───►`) stating *what moves it* or *when it fires* (e.g., `sync_script.py`, `git pull/push`, `injected at boot`, `wakes up worker`).
3. **Right Zone (Destination / Outcome):** Target system, concrete file path, or resulting action—left-aligned on a single vertical column.

## Alignment & Hygiene Rules (Mandatory)

1. **Align arrowheads and target columns strictly:**
   - Pad dashes (`─` or `-`) so all `►` arrowheads in a group end at the **exact same character column**.
   - Start every right-column target at the **exact same character column** (2 spaces after the arrowhead).
   - Align vertical `│` stems and `▼` pointers at the **exact same column** directly beneath the source and above the destination.
2. **Zero wide glyphs inside aligned columns:** Never put emojis inside aligned columns (emoji width varies by font and breaks column alignment). Stick to ASCII + standard single-width Unicode box-drawing (`─`, `│`, `├`, `└`, `►`, `▼`).
3. **Keep width readable:** Target **≤ 105 characters per line** whenever possible. Wrap long child items with ` │   > ...` and put secondary target notes on the next line in parentheses `(plus ...)` instead of overflowing horizontally.
4. **Stay scannable (6–18 lines):** One diagram should fit comfortably in a single viewport. If a system has more than ~18 lines or two unrelated layers, split it into two small diagrams rather than one giant wall of text.
5. **Privacy & scoping:** Follow active privacy rules—never include unrequested PII, secrets, tokens, or unrelated personal identifiers in diagrams.

## Conditional Companion: "Where Every Copy Lives" (Cloud & Architecture Mode)

- **Include this module** whenever the diagram covers a **cloud architecture, distributed system, sync pipeline, or local-vs-cloud setup** (multiple servers, account backends, VMs/containers, Git hosts, object/Drive storage, caches, or databases) — or whenever the user asks where components live.
- **Ignore/omit this module** for non-infrastructure diagrams (org charts, conceptual taxonomies, UI component trees, decision flows) or when the user explicitly requests diagram-only output.

When active, follow the diagram with two crisp parts:

### Part 1: Decode "The Cloud" (Storage Layer Map)
Never lump different services under a vague `"in the cloud"` label. Enumerate each distinct storage location in a compact table with:
- **Storage System** (Local vs. Cloud #1, Cloud #2, etc.)
- **Plain English** (who owns the server/disk + everyday analogy)
- **Technical Speak** (exact platform service, VM/container layer, database, repo, or filesystem path)
- **What Lives Here** (concrete artifacts stored there)

### Part 2: Per-Artifact Copy Inventory ("Where Each Equivalent Copy Lives")
For each key artifact/config/state in the diagram that exists across environments (e.g., local vs. cloud equivalent, mirror vs. live runtime copy), list **every separate copy** explicitly:

```markdown
#### <Artifact Name> — Where does it live?
There are <N> separate copies across your setup:

1. **<System / Service Name>** — *<Role: e.g., Live Cloud Copy / Canonical Source of Truth / Ephemeral Runtime Copy>*
   - **Plain English:** Where it physically/logically lives, what it is *not* (disambiguate lookalikes like "NOT Google Drive" or "NOT stored in Git"), and whether sync is automatic or manual/scripted.
   - **Technical Path / Store:** Exact service, path, bucket, table, or repo location.
   - **Currently Holds / Parity:** *(when live-inspectable)* Current version, timestamp, size, or sync lag—plus any one-way/isolation caveats.
```

## Reference Templates

### Pattern 1: Multi-System Sync & Boot Plumbing (Hybrid Tree + Vertical Drop)

```text
  [Local Laptop]                        [Cloud Storage]
  ~/.config/rules/*.md  <--sync.py--->  RULES.md (private mirror)
  workspace/project/    <--git push-->  [GitHub: org/repo]
                                              │
                        (only if repo         │ git clone on boot
                         attached to job)     ▼
  [Platform Account Backend]            /home/runner/org/repo/
   ├─ Global Rules      ───at boot───►  /home/runner/.config/RULES.md
   ├─ Account Skills    ───at boot───►  /home/runner/.config/skills/tool/SKILL.md
   │   > Custom UI                      (plus .sync-manifest.json)
   └─ Cron Triggers     ───on tick───►  wakes target worker & sends prompt
```

### Pattern 2: Pure Hierarchy → Runtime Effect (Companion Module Omitted)

```text
  [Organization Workspace]
   ├─ Production Env    ───deploys via CI───►  api.example.com (locked branch)
   │   > Protected                             (requires 2 approvals)
   ├─ Staging Env       ───auto on merge────►  staging.example.com
   └─ Preview Envs      ───per pull req─────►  pr-<id>.preview.example.com
```

## Pre-Output Check

Before sending the diagram, verify every line:
- [ ] Wrapped in ` ```text ` with spaces only (no tabs, no emojis in columns).
- [ ] Bracketed `[System]` headers, clean `├─` / `│` / `└─` tree glyphs.
- [ ] All `►` arrowheads in each group end on the exact same column; right-column destinations start on the exact same column.
- [ ] Any vertical `│` and `▼` share the exact same column index.
- [ ] Arrows carry concrete verbs/tools (`git pull/push`, `injected at boot`), never unlabeled bare arrows unless meaning is obvious.
- [ ] If explaining a cloud/multi-environment architecture, included the **Storage Layer Map** and **Per-Artifact Copy Inventory** with Plain English + Technical Speak; omitted if non-infrastructure.
