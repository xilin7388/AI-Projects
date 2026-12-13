---
name: xi-btw-cloud
description: >-
  Simulates /btw (read-only side question with full context and tools) and
  read-only /fork inside Antigravity Cloud Remote Agent sessions by spawning a
  single swarm worker forked from the coordinator's live conversation history.
  Also checks official Antigravity docs and changelog for native Cloud/Web /btw
  or /fork rollouts and alerts the user when this skill can be deprecated. Use
  ONLY when the user invokes /xi-btw-cloud or explicitly asks for a cloud side
  question, a forked cloud worker, or a cloud /btw or /fork rollout check.
  Don't trigger on local desktop/CLI sessions where native /btw works, or for
  general multi-agent coding swarms.
---

# Cloud Side Question & Fork (`/xi-btw-cloud`)

Workaround for Antigravity **Cloud Remote Agents** (where native `/btw` with tools and `/fork` are not yet available): spawns **1 single swarm worker** forked directly from `@coordinator`'s live conversation history (`fork: "coordinator"`) inside the same Cloud VM, enforces strict read-only safety, and checks upstream Antigravity docs so you know the moment Google ships native support and this skill can be retired.

## Modes

| Command | Behavior |
| :--- | :--- |
| `/xi-btw-cloud <question>` | **One-shot side question (default):** Spawns 1 read-only forked worker (`btw-<n>`), answers using full chat context + read-only tools, presents the answer concisely, and **auto-kills** the worker afterward. |
| `/xi-btw-cloud fork <topic>` *(or `keep <question>`)* | **Persistent read-only branch:** Spawns 1 read-only forked worker (`fork-<n>`) and **keeps it alive (`waiting`)** for multi-turn follow-ups (costs zero tokens while idle). |
| `/xi-btw-cloud check` | **Native rollout & deprecation check:** Live-checks official Antigravity docs and changelog (per `references/rollout_tracker.md`) for native Cloud/Web `/btw` or `/fork` rollout and reports whether to keep, narrow, or deprecate this skill. |
| `/xi-btw-cloud cleanup` | **Roster cleanup:** Checks `swarm(action="status")` and kills any leftover `btw-*` or `fork-*` workers. |

---

## Step 0: Environment & Argument Preflight

1. **Empty invocation:** If the user sent bare `/xi-btw-cloud` with no arguments, briefly show the 4 modes above and ask what side question they want to run.
2. **Explicit `check` or `cleanup` mode:**
   - For `check`, jump straight to **Step 4** (works on any surface).
   - For `cleanup`, call `swarm(action="status")` and kill any active/idle `btw-*` or `fork-*` workers via `swarm(action="kill", name=...)`, then confirm concisely.
3. **Local workstation detection (skip unless `force`):**
   - If running on a local macOS/desktop/CLI session (not a Cloud Remote VM — e.g., `uname -s` is `Darwin` or the `swarm` tool is unavailable) and the user did **not** pass `force`:
     - Do **not** spawn a swarm. Reply in 1 short line reminding them that native `/btw <question>` and `/fork` already work with full tool access locally (and note they can pass `/xi-btw-cloud force <question>` if they still want a forked worker).

---

## Step 1: Lightweight Periodic Rollout Check (Auto-Deprecation Guard)

On normal `/xi-btw-cloud <question>` or `fork` runs (when **not** in `check` mode):

1. Check `~/.gemini/.xi-btw-cloud-last-check.json` (if present) for `last_checked` (`YYYY-MM-DD`).
2. **If checked within the last 7 days:** Skip the web check so normal side questions stay fast.
3. **If missing or older than 7 days:** Run a quick 1-query `google_search` check against the official Antigravity docs baseline in `references/rollout_tracker.md` (`site:antigravity.google/docs/remote-agents` and `site:antigravity.google/docs/commands/btw` or `site:antigravity.google/docs/changelog`), save today's date to `~/.gemini/.xi-btw-cloud-last-check.json`, and **only** surface a banner in Step 3 if a native rollout is detected.

---

## Step 2: Spawn 1 Forked Read-Only Worker (`swarm` Tool)

> **Explicit tool authorization:** Reading and executing this skill explicitly authorizes calling the `swarm` tool on the user's behalf.

1. **Choose a clean roster name:**
   - Default prefix is `btw-` for one-shot mode, or `fork-` for `fork` / `keep` mode.
   - If a swarm is already active in this conversation, call `swarm(action="status")` first and pick the next unused index (`btw-1`, `btw-2`, ... or `fork-1`, `fork-2`, ...). Otherwise start at `btw-1` / `fork-1`.
2. **Spawn the single worker:**
   - Call `swarm` with:
     - `action: "add"`
     - `name`: `"btw-<n>"` (or `"fork-<n>"`)
     - `fork: "coordinator"` (branches from the coordinator's live conversation history)
     - `workspace: "inherit"` (Cloud Remote VMs do not support `branch`/`share` worktrees)
     - Leave `model` unset (inherits the active model unless the user explicitly requested `flash` / `pro`)
     - `brief`: Use this exact guardrail structure:
       - **Role:** Read-only Cloud side question (`btw`) or persistent read-only research/planning branch (`fork`) forked from `@coordinator`.
       - **Strict Read-Only Guardrail (MANDATORY):** *"You share this Cloud VM's filesystem with `@coordinator` (`workspace: inherit`). Do NOT modify, create, delete, commit, push, or mutate any local files, git state, Drive/Docs/Sheets/Gmail/Calendar items, or external services. Use strictly read-only inspection (`view_file`, read-only shell commands, `google_search`, `browse`, `gdrive readonly`, read-only `gh`)."* *(Lift only if the user explicitly included `allow-edits` and accepts shared-VM edits.)*
       - **Question / Topic:** Include the user's exact question/topic verbatim.
       - **Done Condition:** *"Reply concisely to `@coordinator` with the verified answer and exact file paths/URLs/evidence, then stop and wait."*
3. **Wait reactively:** After invoking `swarm(action="add", ...)`, stop calling tools and let the system wake you when the worker posts back. Do **not** poll `swarm(action="status")` in a loop.

---

## Step 3: Present Result & Clean Up

Once the forked worker reports back:

1. **One-shot mode (default):**
   - Immediately kill the temporary worker via `swarm(action="kill", name="btw-<n>")` so one-shot side questions never consume the 20-worker roster limit.
   - Present the answer concisely under `### 💬 Cloud Side Answer (btw-<n>)`.
2. **Persistent `fork` / `keep` mode:**
   - Do **not** kill the worker.
   - Present its initial output under `### 🌿 Cloud Fork (fork-<n> — kept idle)`.
   - Remind the user in 1 line that `fork-<n>` is idle (zero token cost), can be continued in its thread (read-only on shared VM disk), and can be retired anytime with `/xi-btw-cloud cleanup`.
3. **Deprecation alert (if triggered in Step 1):** Append the banner from **Step 4** below.

---

## Step 4: Native Rollout & Deprecation Checker (`/xi-btw-cloud check`)

1. Load `references/rollout_tracker.md` (via `get_skill_resources` or reading it relative to this skill) to get the baseline snapshot, canonical URLs, and deprecation checklist.
2. Verify live official Antigravity documentation using `google_search` and `browse`:
   - `https://antigravity.google/docs/remote-agents/` — check **Current limitations** for whether `/btw` and `/fork` are still listed as unavailable in Remote Agents.
   - `https://antigravity.google/docs/commands/btw/` — check **Available on** (whether **Web** is now supported) and whether the Remote Agents **no-tools** limitation note has been removed.
   - `https://antigravity.google/docs/slash-commands/` and `https://antigravity.google/docs/changelog/` — check for recent releases shipping Cloud/Web `/btw` (with tools) or Cloud `/fork`.
3. Save the check result and date (`YYYY-MM-DD`) to `~/.gemini/.xi-btw-cloud-last-check.json`.
4. Output a compact status table (`Feature` | `Baseline (2026-12-13)` | `Live Status`) followed by one clear verdict:
   - **Neither rolled out:** `✅ Keep /xi-btw-cloud` — native cloud `/btw` (with tools) and cloud `/fork` are still unavailable.
   - **Only one rolled out:** `🔔 PARTIAL ROLLOUT DETECTED` — name which capability is now native, note what `/xi-btw-cloud` still bridges, and ask whether to narrow or retire this skill.
   - **Both rolled out natively:** `⚠️ DEPRECATE /xi-btw-cloud` — tell the user both native cloud `/btw` (with tools) and cloud `/fork` are live, and output the exact retirement commands from `references/rollout_tracker.md`.
