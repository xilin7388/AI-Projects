---
name: xi-retitle
description: >-
  Generates or updates the current Antigravity conversation title to 2-4 words
  in Title Case with a leading emoji, a locked anchor (emoji + first word) that
  persists across topic pivots, and an environment suffix (-- Local or -- Cloud),
  and automatically applies it via the local Conversations API when available.
  Use ONLY when the user invokes /xi-retitle or explicitly asks to rename,
  retitle, or update this conversation's title. Don't trigger proactively during
  normal pivots, and don't use for renaming files, code symbols, git branches,
  pull requests, or terminal window titles.
---

# Conversation Retitler (`/xi-retitle`)

Keep the current Antigravity conversation title short, scannable, and faithful
to where the conversation has pivoted—while preserving a sticky **Anchor**
(`<Emoji> <AnchorWord>`) so the thread stays immediately recognizable in the
sidebar.

## Title Rules

Every title MUST follow this exact format:

```text
<Emoji> <AnchorWord> <DynamicTail> -- <Local|Cloud>
```

1. **Single leading emoji + single space:** Exactly one common, widely
   supported Unicode emoji followed by one ASCII space (`📕 Learning Slash Commands -- Local`,
   not `📕Learning Slash Commands -- Local`). Avoid multi-emoji prefixes.
2. **Word count (2–4 words for the title core):** Count `<AnchorWord>` as Word 1,
   followed by **1 to 3 words** in `<DynamicTail>` (minimum 2 words, maximum 4
   words — **excluding** the trailing `-- Local` / `-- Cloud` tag).
3. **Environment suffix (Mandatory):** Always append `-- Local` or `-- Cloud` at
   the end to indicate where the session is running:
   - **`-- Local`** when running on local macOS desktop/CLI (`uname -s` = `Darwin` or local `$ANTIGRAVITY_LS_ADDRESS` present).
   - **`-- Cloud`** when running in an Antigravity Cloud Remote VM / Web / iOS session.
4. **Title Case with acronym preservation:** Capitalize each word in Title
   Case, while preserving standard acronyms and proper casing (e.g., `API`,
   `CLI`, `SQL`, `AGY`, `OAuth`, `iOS`, `GitHub`).
5. **High signal, zero fluff:**
   - Omit filler words (`Chat`, `Conversation`, `Discussion`, `Session`,
     `Help`, `Question`, `Misc`, `Update`) and unnecessary articles/prepositions
     (`the`, `a`, `an`, `for`, `about`, `with`) unless essential for clarity.
   - No trailing punctuation, quotes, colons, pipes, or markdown formatting (only the standard `-- Local` / `-- Cloud` suffix).
   - Never repeat `<AnchorWord>` inside `<DynamicTail>` (e.g., `🍔 Food Videos -- Local`,
     never `🍔 Food Food Videos -- Local`).

## Step 1: Resolve the Sticky Anchor (`<Emoji> <AnchorWord>`)

Evaluate in strict priority order—stop at the first match:

1. **Explicit override in the current message:** If the user explicitly asks to
   set or reset the anchor (e.g., `/xi-retitle anchor: 🍳 Cooking` or "change
   the anchor to 🎬 Cinema"), use that exact `<Emoji> <AnchorWord>` as the new
   locked anchor. (If they provide only a word without an emoji, pick one
   fitting emoji; if they ask to reset without specifying one, derive fresh
   from the current topic.)
2. **Previously locked anchor in this conversation:** Scan earlier assistant
   messages in this conversation for an `Anchor: <Emoji> <AnchorWord>` line
   from a previous `/xi-retitle` run. Reuse that exact `<Emoji> <AnchorWord>`
   verbatim—**never change the emoji or the first word**.
3. **Current title supplied by the user:** If this is the first `/xi-retitle`
   in the conversation and the user includes their existing title (e.g.,
   `/xi-retitle current: 🍔 Food Recipes`), extract its leading `<Emoji>` and
   first word as the locked anchor.
4. **First-run derivation from conversation start:** Inspect the user's
   **original opening topic** at the start of the conversation (ignoring slash
   commands like `/plan`, `/goal`, `/grill-me`, `/boost`, file `@mentions`, or
   greetings) and choose:
   - One distinctive emoji representing the root domain.
   - One concrete, single-word `<AnchorWord>` (noun or gerund, e.g., `Food`,
     `Learning`, `Billing`, `Auth`, `Travel`, `Skills`, `Design`).
   - If the conversation was compacted (`/compact`) and no prior `Anchor:` line
     survives, derive from the earliest topic in the checkpoint summary and add
     a brief one-line note that the user can override it with
     `/xi-retitle anchor: <Emoji> <Word>`.

### Edge Case: Empty / Brand-New Conversation

If `/xi-retitle` is invoked as the very first message with no topic or prior
turns, do not invent a random title. Reply in one short sentence asking what
the conversation is about (or offer to run `/xi-retitle` after the first real
exchange).

## Step 2: Synthesize the Dynamic Tail (`1–3 Words`)

1. Focus on the **current active topic**—specifically what the conversation has
   pivoted to most recently, not an abandoned starting subtopic.
2. If the user passed a steering hint after `/xi-retitle` (e.g.,
   `/xi-retitle focus on lighting`), prioritize that hint for the dynamic tail
   while keeping the anchor locked.
3. Combine `<AnchorWord>` + `<DynamicTail>` so the full 2–4 word phrase reads
   naturally and uniquely identifies the thread.

### Pivot Examples

| Stage | Locked Anchor | Resulting Title | Words |
| :--- | :--- | :--- | :---: |
| Start (food recipes) | `🍔 Food` | `🍔 Food Recipes` | 2 |
| Pivot 1 (YouTube videos) | `🍔 Food` | `🍔 Food Videos` | 2 |
| Pivot 2 (camera lighting) | `🍔 Food` | `🍔 Food Video Lighting` | 3 |
| Start (Git basics) | `📕 Learning` | `📕 Learning Git Basics` | 3 |
| Pivot 1 (AGY slash commands) | `📕 Learning` | `📕 Learning Slash Commands` | 3 |
| Pivot 2 (personal skills) | `📕 Learning` | `📕 Learning Personal Agent Skills` | 4 |

## Step 3: Apply or Present the Title

1. **Auto-apply via the official local Conversations API (preferred when available):**
   If `$ANTIGRAVITY_LS_ADDRESS`, `$ANTIGRAVITY_CSRF_TOKEN`, and `$ANTIGRAVITY_CONVERSATION_ID` are set in the shell (standard on Local Mac — see the built-in `conversations` skill):
   - First check `GetConversation` if you need to read the existing live title's anchor.
   - Apply the final title directly via `UpdateConversation`:
     ```bash
     curl -sS -X POST \
       "http://$ANTIGRAVITY_LS_ADDRESS/product.v1.ConversationService/UpdateConversation" \
       -H "Content-Type: application/json" \
       -H "Connect-Protocol-Version: 1" \
       -H "x-antigravity-csrf-token: $ANTIGRAVITY_CSRF_TOKEN" \
       -d '{"conversationId": "'"$ANTIGRAVITY_CONVERSATION_ID"'", "annotations": {"title": "<Final Title>"}}'
     ```
   - Confirm the rename succeeded and include the `Anchor:` line below so later runs preserve it.
2. **Fallback when no rename API is available (e.g., Cloud Remote VM):**
   Do **not** edit internal `.db` files, probe undocumented endpoints, or use GUI/browser automation. Output the copy-ready response below so the user can apply it in one click:

   ```text
   <Emoji> <AnchorWord> <DynamicTail> -- <Local|Cloud>
   ```

   CLI:
   ```text
   /rename <Emoji> <AnchorWord> <DynamicTail> -- <Local|Cloud>
   ```

   Anchor: `<Emoji> <AnchorWord>` *(locked — override with `/xi-retitle anchor: <Emoji> <Word>`)*

3. **Optional choices mode:** Only if the user explicitly asks for options or
   alternatives (e.g., `/xi-retitle options`), list 3 ranked candidates that all
   share the exact same locked `<Emoji> <AnchorWord>`, with the top pick in the
   copy-ready blocks above.
