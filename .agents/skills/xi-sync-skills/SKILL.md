---
name: xi-sync-skills
description: Pulls and syncs reusable personal Antigravity skills across GitHub (.agents/skills/), local Mac (~/.gemini/config/skills.json), and Cloud Customizations > Skills (save_skill). Automatically detects whether it is running on a local Mac or a Cloud Remote VM, safely runs git pull --ff-only, checks for stale duplicates or drift, and mirrors Git skills into Cloud Customizations when on Cloud. Use whenever the user invokes /xi-sync-skills or asks to pull, sync, refresh, or audit their Antigravity skills across Mac and Cloud.
---

# Sync Personal Skills (`/xi-sync-skills`)

One-command skill sync across **GitHub** (canonical `.agents/skills/` repo), **Local Mac** (`skills.json`), and **Antigravity Cloud Customizations > Skills** (`save_skill`) — so you never have to remember `git pull` paths or reload steps.

## Modes

- **Default (`/xi-sync-skills`):** Pull latest skills from GitHub (`--ff-only`), verify wiring/duplicates, and (if on Cloud) mirror any new or updated skills into Cloud Customizations > Skills.
- **Audit only (`/xi-sync-skills status`):** Dry-run parity check with zero writes (`git fetch` / local check only; no `git pull`, no `save_skill`).
- **Push (`/xi-sync-skills push`):** Privacy-scrub local edits under `.agents/skills/`, commit and push to `origin main`, and mirror to Cloud Customizations if running on Cloud.

---

## Step 1: Detect Environment & Locate the Canonical Skills Repo

Determine automatically whether this session is running on **Local Mac** or a **Cloud Remote VM**:

1. **Local Mac** (`uname -s` is `Darwin`, or `~/.gemini/config/skills.json` exists):
   - Parse `~/.gemini/config/skills.json` for the `.agents/skills` entry path and resolve its parent repo root (`REPO_DIR`).
   - Fallback if `skills.json` has no `.agents/skills` entry: check `$HOME/.gemini/antigravity/scratch/AI-Projects`.
2. **Cloud Remote VM** (Linux remote sandbox with `save_skill` / `list_skills` tools):
   - Locate the attached Git repo containing `.agents/skills/` (check current workspace via `git rev-parse --show-toplevel`, or search `$HOME/*/*/.agents/skills` up to depth 3).
   - If no skills repo is attached in this Cloud chat, list active skills via `list_skills`, report that no repo is mounted, and instruct the user to attach their skills repo to sync new Git-authored skills into Cloud Customizations.

---

## Step 2A: Local Mac Workflow (Pull & Verify)

Run these steps cleanly without hardcoding any username:

1. **Inspect working tree before pulling:**
   ```bash
   git -C "$REPO_DIR" status --porcelain
   ```
   - **If clean** (and not `status` mode): pull fast-forward only:
     ```bash
     git -C "$REPO_DIR" rev-parse --short HEAD
     git -C "$REPO_DIR" pull --ff-only
     git -C "$REPO_DIR" rev-parse --short HEAD
     ```
   - **If dirty** (uncommitted edits exist): **do not overwrite or stash automatically.** Report the modified/untracked files and ask whether to commit & push them or discard/stash before pulling.
2. **List discovered repo skills:**
   - Scan `"$REPO_DIR/.agents/skills/*/SKILL.md"` (strictly 1 level deep) and confirm each folder has a valid `SKILL.md`.
3. **Verify `skills.json` wiring & check for accidental duplicates:**
   - Confirm `~/.gemini/config/skills.json` contains the exact absolute path to `"$REPO_DIR/.agents/skills"` (no `~` shorthand).
   - Check `~/.gemini/config/skills/`, `~/.gemini/skills/`, and `~/.gemini/antigravity-cli/skills/` for duplicate folders sharing the same skill name as a repo skill. Flag any duplicates clearly (never auto-delete without user confirmation).
4. **Report results + reload hint:**
   - Print a compact summary: commit change (`old → new` or `Already up to date`), active repo skills list, and any warnings.
   - If new or updated skills were pulled, remind the user in 1 line:
     - **Desktop App:** Open a fresh chat, or press `Cmd+R` (or quit & reopen) if the `/` autocomplete menu still caches the old list.
     - **CLI:** Run `/skills reload`.

---

## Step 2B: Cloud Remote VM Workflow (Pull Git → Mirror to Cloud Customizations)

When running in a Cloud Remote VM with the skills repo attached:

1. **Pull latest from GitHub** (if clean and not `status` mode):
   ```bash
   git -C "$REPO_DIR" pull --ff-only
   ```
2. **Compare Git vs. Cloud Customizations > Skills:**
   - Enumerate every `"$REPO_DIR/.agents/skills/<skill-name>/SKILL.md"`.
   - Check live Cloud skills via `list_skills` and `lookup_skill("<skill-name>")`.
   - Normalize frontmatter whitespace/trailing newline when comparing body text so harmless YAML reformatting does not trigger false diffs.
3. **Mirror missing or updated skills** (skip in `status` mode):
   - For any repo skill missing or outdated in Cloud Customizations, call `save_skill` with `skill_dir: "$REPO_DIR/.agents/skills/<skill-name>"` and `overwrite: true`.
   - Verify with `list_skills` that all repo skills are now live across non-repo Cloud and iOS chats.
4. **Report a crisp parity table:**
   - Columns: `Skill` | `GitHub (main)` | `Cloud Customizations` | `Status` (`Created`, `Updated`, `In sync`).

---

## Step 3: Push Mode (`/xi-sync-skills push`)

Only run when the user explicitly asks to push changes:

1. **Mandatory Privacy Scrub:** Inspect `git -C "$REPO_DIR" diff` and any untracked `SKILL.md` files to verify **zero** personal PII, home addresses, private emails, private Drive file IDs, hardcoded personal home paths (`/Users/<name>`), or tokens/secrets. Stop and warn if any are found.
2. **Validate Skill Bounds:** Check `name` (lowercase kebab-case ≤ 64 chars matching folder), `description` (≤ 1,024 chars), and body (< 500 lines / < 24,000 bytes).
3. **Commit & Push:** Stage only intended skill/README changes, commit with a concise message, and `git push origin main`.
4. **Mirror Counterpart:**
   - If pushed from **Cloud**, also run `save_skill(..., overwrite: true)` so non-repo Cloud/iOS chats update immediately.
   - If pushed from **Mac**, remind the user to run `/xi-sync-skills` in a repo-attached Cloud chat if they also want non-repo Cloud/iOS chats updated.
