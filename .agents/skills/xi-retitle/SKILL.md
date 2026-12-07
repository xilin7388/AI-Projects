---
name: xi-retitle
description: >-
  Generates or updates the current Antigravity conversation title to 2-4 words
  in Title Case with a leading emoji and a locked anchor (emoji + first word)
  that persists across topic pivots. Use ONLY when the user invokes /xi-retitle
  or explicitly asks to rename, retitle, or update this conversation's title.
  Don't trigger proactively during normal pivots, and don't use for renaming
  files, code symbols, git branches, pull requests, or terminal window titles.
---

# Conversation Retitler (`/xi-retitle`)

Keep the current Antigravity conversation title short, scannable, and faithful
to where the conversation has pivoted—while preserving a sticky **Anchor**
(`<Emoji> <AnchorWord>`) so the thread stays immediately recognizable in the
sidebar.

## Title Rules

Every title MUST follow this exact format:

```text
<Emoji> <AnchorWord> <DynamicTail>
```

1. **Single leading emoji + single space:** Exactly one common, widely
   supported Unicode emoji followed by one ASCII space (`📕 Learning Slash Commands`,
   not `📕Learning Slash Commands`). Avoid multi-emoji prefixes.
2. **Word count (2–4 words total):** Count `<AnchorWord>` as Word 1, followed
   by **1 to 3 words** in `<DynamicTail>` (minimum 2 words total, maximum 4
   words total).
3. **Title Case with acronym preservation:** Capitalize each word in Title
   Case, while preserving standard acronyms and proper casing (e.g., `API`,
   `CLI`, `SQL`, `AGY`, `OAuth`, `iOS`, `GitHub`).
4. **High signal, zero fluff:**
   - Omit filler words (`Chat`, `Conversation`, `Discussion`, `Session`,
     `Help`, `Question`, `Misc`, `Update`) and unnecessary articles/prepositions
     (`the`, `a`, `an`, `for`, `about`, `with`) unless essential for clarity.
   - No trailing punctuation, quotes, colons, pipes, or markdown formatting.
   - Never repeat `<AnchorWord>` inside `<DynamicTail>` (e.g., `🍔 Food Videos`,
     never `🍔 Food Food Videos`).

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

1. **Check for an official rename tool:** Inspect your active tool list for a
   built-in or official MCP tool that directly sets the current conversation
   title (such as `set_conversation_title`, `rename_conversation`, or
   `update_conversation_title`).
   - **If available:** Call it directly with the exact final title. Reply
     briefly confirming the rename and include the `Anchor:` line below so
     later runs preserve it.
   - **If unavailable (current Antigravity default):** Do **not** edit internal
     `.db` files, probe undocumented endpoints, or use GUI/browser automation.
     Output the copy-ready response below so the user can apply it in one click.

2. **Default response format (keep it minimal—no extra commentary):**

   If the user did **not** ask for multiple options:

   ```text
   <Emoji> <AnchorWord> <DynamicTail>
   ```

   CLI:
   ```text
   /rename <Emoji> <AnchorWord> <DynamicTail>
   ```

   Anchor: `<Emoji> <AnchorWord>` *(locked — override with `/xi-retitle anchor: <Emoji> <Word>`)*

3. **Optional choices mode:** Only if the user explicitly asks for options or
   alternatives (e.g., `/xi-retitle options`), list 3 ranked candidates that all
   share the exact same locked `<Emoji> <AnchorWord>`, with the top pick in the
   copy-ready blocks above.
