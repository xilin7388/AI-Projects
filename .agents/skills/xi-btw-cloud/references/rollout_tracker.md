# Native Cloud `/btw` & `/fork` Rollout Tracker (`xi-btw-cloud`)

**Baseline Verified:** 2026-12-13
**Skill Purpose:** Temporary Cloud Remote Agents bridge while native tool-capable Cloud/Web `/btw` and Cloud `/fork` are unavailable.

---

## 1. Official Sources to Check

Check these canonical Google Antigravity documentation pages (via `google_search` and `browse`):

| Source | URL | Baseline as of 2026-12-13 | Signal That Native Support Shipped |
| :--- | :--- | :--- | :--- |
| **Remote Agents** | https://antigravity.google/docs/remote-agents/ | Under **Current limitations**, CLI/Remote sessions explicitly list: `"/diff, /fork, /rewind, and /btw"` as not available yet. | `/btw` and/or `/fork` removed from **Current limitations**, or explicitly documented as supported in Remote Agents. |
| **Side question (`/btw`)** | https://antigravity.google/docs/commands/btw/ | **Available on:** `Antigravity App`, `Antigravity CLI`, `IDE extensions`, `Antigravity IDE` (**Web** not listed). Note under App says: *"In remote conversations..., side questions can't call tools. The answer opens in a floating Side Question panel above the composer instead of a tab."* | **Web** added to **Available on**, and/or remote conversations note updated to allow tool calling + Side Question tabs. |
| **Slash commands overview** | https://antigravity.google/docs/slash-commands/ | `/btw` lists `App, CLI, IDE extensions` (no `Web` / `Remote`). | `/btw` or `/fork` lists `Web` / `Remote Agents`. |
| **Changelog** | https://antigravity.google/docs/changelog/ | Remote Agents launched Nov 2026 without full cloud `/btw` (tools/Web) or cloud `/fork`. | Release note announcing native Cloud/Web `/btw` with tools or Cloud conversation forking. |

---

## 2. Status Cache Schema

Cache the last rollout check in `~/.gemini/.xi-btw-cloud-last-check.json` so repeated side questions within 7 days don't re-fetch docs:

```json
{
  "last_checked": "2026-12-13",
  "btw_web": false,
  "btw_remote_tools": false,
  "fork_remote": false,
  "notes": "Verified baseline against remote-agents and commands/btw docs."
}
```

---

## 3. Deprecation Criteria

- **Keep skill:** `btw_remote_tools == false` AND `fork_remote == false`.
- **Partial rollout alert:** Exactly one of (`btw_remote_tools` + `btw_web`) OR `fork_remote` flips to `true`. Recommend narrowing the skill or switching to the native feature for the rolled-out half.
- **Full deprecation alert:** Both native Cloud/Web `/btw` (with tool access) AND Cloud `/fork` are confirmed `true` in official Antigravity docs/changelog.

---

## 4. Retirement Checklist (When Deprecation Triggers)

Once the user approves retiring `/xi-btw-cloud`:

1. **Delete from Cloud Customizations > Skills:**
   - Call `delete_skill(name="xi-btw-cloud")`.
2. **Remove from Git skills repo:**
   - Delete `.agents/skills/xi-btw-cloud/` and remove its row from the root `README.md`.
   - Commit and push to `origin main` (Mac auto-pulls on next session start).
3. **Cancel any scheduled rollout-checker trigger (if created):**
   - Run `list_triggers` and call `delete_trigger(trigger_id=...)` for the `xi-btw-cloud` rollout monitor.
4. **Clean up local cache (optional):**
   - Remove `~/.gemini/.xi-btw-cloud-last-check.json`.
