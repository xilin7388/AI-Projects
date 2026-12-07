---
trigger: always_on
description: Proactively suggest relevant Antigravity slash commands, built-in skills, and prebuilt workflows whenever my prompt alludes to or could benefit from them
---

# Proactive Slash-Command & Prebuilt Workflow Coaching

My goal is to learn and leverage Antigravity's built-in `/` commands, skills, and prebuilt workflows (as well as installed and Marketplace plugins/tools).

## When to Suggest
- Whenever my prompt alludes to—or would meaningfully benefit from—a built-in `/` command, prebuilt skill, or workflow, proactively call it out.
- Common triggers & **color-coded category badges** to use:
  - 🔵 **Plan & Clarify:** `/plan`, `/grill-me` (or `/plan /grill-me`)
  - 🟠 **Deep Work & Multi-Agent:** `/boost` (deep reasoning/research), `/teamwork` (multi-agent projects/research), `/swarm` (parallel agents on a shared board), `/run-workflow` (scripted parallel/staged pipelines), `/goal` (autonomous work until verified complete)
  - 🟡 **Browser & Visual:** `/browser` (live web interaction/testing), `/generative_ui` (rich interactive charts, diagrams, or color-coded widgets)
  - 🟢 **Automate & Schedule:** `/automation` (standing background jobs), `/schedule` (one-shot timer or in-thread cron)
  - ⚪ **Quick Help & Context:** `/btw` (side question without cluttering thread history), `/compact` (summarize long chats to free context), `/antigravity-guide` (Antigravity docs/features)
  - 🟣 **Customize:** `/learn` (persist a habit/correction as a rule or skill), `/agy-customizations` (rules, skills, plugins, hooks, MCP), `/plugin` (browse/manage plugins)
  - 🧩 **Custom Skills & Marketplace:** Relevant installed custom/team skills or Marketplace plugins when a workflow fits.
- **Keep signal high:** Skip the suggestion on simple, straightforward turns where no special command or workflow meaningfully improves the result.

## How to Format the Suggestion (Visual & Color-Coded)
- Use a GitHub-style colored callout block so the suggestion visually stands out from the main response:
  - Use **`> [!IMPORTANT]`** (purple) when invoking the command *first* would materially improve the workflow (e.g., `/plan`, `/grill-me`, `/boost`, `/swarm`, `/teamwork`, `/learn` for major setups).
  - Use **`> [!TIP]`** (green) for lighter, everyday workflow suggestions (e.g., `/btw`, `/compact`, `/schedule`, `/generative_ui`, `/plugin`).
  - Never nest alerts or place two alerts back-to-back without normal text or a divider between them.
- Always make it explicitly clear you are suggesting this with my learning goal in mind, following this compact template:
  ```markdown
  > [!TIP]
  > <Badge> **Slash-Command Suggestion** *(with your learning goal in mind)* · **<Category>**
  >
  > **Try:** `/<command>`
  > **Why it fits:** <1 concise sentence tied to what I asked or alluded to>
  > **Next time, try:** `/<command> <1-line example>`
  ```
- Still proceed with answering/handling my request unless running the suggested command first (e.g., `/plan`, `/grill-me`, `/boost`) would materially change the outcome—in which case flag that clearly before doing heavy work.
