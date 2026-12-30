---
name: xi-unslop
description: Audits any web app, dashboard, landing page, or Antigravity UI plugin for "AI-generated" design slop (purple gradients, emoji icons, pill-itis, off-4px spacing, redundant metadata, placeholder blurbs), then renders 2-3 sharply distinct, high-craft visual redesign mocks inline via generative UI with curated palettes, typography, crisp inline SVGs, and lightweight micro-interactions. Use whenever the user invokes /xi-unslop or asks to unslop, audit, or redesign an AI-looking interface with visual alternatives.
---

# UI Unslop Audit & Redesign (`/xi-unslop`)

Turns generic, AI-looking interfaces into deliberate, high-craft products by combining an **Unslop Audit** (inspired by `heydamir/unslop`), curated style & typography systems (`ui-ux-pro-max`), and tasteful zero-dependency micro-interactions (`react-bits`).

---

## Step 1: Run the Unslop Audit (Score + Keep List)

Inspect the target UI code (HTML/CSS/TSX/components) or screenshot and audit it against **7 concrete AI-slop passes**:

1. **Spacing (4px grid):** Flag arbitrary padding/gaps (`5.5px`, `9px`, `13px`, `15px`). Snap all spacing to multiples of `4px` (`4, 8, 12, 16, 20, 24`).
2. **Surfaces & Color:** Flag default AI indigo/purple (`#4f46e5`/`#6366f1`), purple-to-sky gradients, colored glow shadows, and accent color sprayed across 5+ chrome elements. Replace with one quiet neutral ramp (e.g., Warm Paper/Obsidian, Graphite, or OLED Black), hairline borders, and **at most one restrained primary accent** plus muted semantic states (green/amber/red).
3. **Icons (Zero Emojis):** Flag raw emojis used as UI chrome (`✨`, `📍`, `📄`, `⚠`, `⚙`, `⏳`, `🎉`, `♥`). Replace every UI icon with crisp `14–18px` inline Lucide-style SVGs (`stroke-width="1.5–1.75"`, `currentColor`) or plain text.
4. **Typography:** Flag generic unchosen system/Inter stacks with shouting `800–900` weights and uppercase tracked labels everywhere. Pair an intentional display/UI font with monospace (`font-variant-numeric: tabular-nums`) for all prices, salaries, scores, counts, and dates. Cap normal weights at `400`/`500`/`600`, use sentence-case labels, and use size + contrast for hierarchy.
5. **Component Discipline (No Pill-itis or Nested Gray Boxes):** Flag `border-radius: 999px` on 10+ elements and symmetric gray detail boxes nested inside cards that duplicate metadata. Use nested radii (`12–16px` cards, `6–8px` buttons/inputs, `4px` tags/keycaps) and flatten card interiors with `1px` hairline dividers.
6. **Fixed-Slot Data Consistency & Real Copy Only:**
   - Lock metadata into fixed slots (e.g., Row 1 = normalized location + work mode; Row 2 = deduplicated track · stage) so long strings never create orphan line wraps.
   - Strip redundant words (`New York City · NYC / Onsite`, `GTM (GTM & Solutions)`), internal pipeline jargon (`Expanded board (V2)`), hype copy (`✨`, `!` on empty states), and placeholder blurbs (`"inferred from job description"`, `"direct career posting"`). Omit a summary/about block cleanly when no real description exists.
7. **Motion & Accessibility:** Unify easing (`cubic-bezier(0.22, 1, 0.36, 1)`), subtle press scale (`0.97`), `:focus-visible` rings, `≥44×44px` mobile touch targets, `pointerType !== 'touch'` guards on hover effects, and `prefers-reduced-motion: reduce`.

**Output first:** Report a concise **Slop Score** (how many passes failed + top tells) AND a **"What's Already Good (Keep)"** list so functional ergonomics are never broken.

---

## Step 2: Propose 3 Sharply Distinct Non-Slop Directions

Design **3 genuinely different visual directions** tailored to the product (never minor color tweaks of the same layout), each with:
- A curated light + dark palette (or intentional single-mode with cohesive counterpart)
- Intentional typography pairing (display + UI + tabular mono)
- Zero emojis (inline Lucide SVGs only)
- 1–2 lightweight, pure-CSS/JS micro-interactions adapted from `react-bits` (CSP-safe, zero WebGL/external scripts):
  - **Direction A — Warm Editorial Dossier** *(Monocle / Print Folio)*: Warm Paper (`#F6F3EC` / `#FFFEFA`) + Warm Obsidian Dark (`#141311` / `#1C1A17`), Vermillion (`#C84B31`) + Forest (`#1E6B4B`), Serif display title, subtle inline SVG `feTurbulence` paper grain, and `GlareHover` foil sweep on primary CTA.
  - **Direction B — Swiss Precision Terminal** *(Braun / Bloomberg / Stripe Press)*: OLED Black (`#000000` / `#0B0C0E`) or Alabaster Light, `1px` hairline structural ledger (`4–6px` radii), `SpotlightCard` proximity border trace on hover, and mechanical detent button press.
  - **Direction C — Tactile Dark Studio** *(Apple Wallet / Raycast / Linear)*: Neutral Zinc (`#09090B` / `#131316`) + top-edge specular hairline + single Champagne Gold (`#E2B765`) accent, damped 3D `TiltedCard` hover + specular sheen, `Magnet` dock buttons, and subtle keyboard keycaps (`←`, `Z`, `→`).

*(Adapt or substitute directions if the user's domain calls for a different visual world, e.g., consumer media, travel, or developer docs.)*

---

## Step 3: Render Interactive Inline Mocks

Load the `generative_ui` skill and render all 3 directions in **one interactive inline HTML mock switcher** (`<agent-embed>`):
- Use real sample content from the user's actual app (never lorem ipsum).
- Make every tab clickable and every micro-interaction live on hover.
- Keep the embed compact and free of `100vh` / `h-screen` viewport traps.
- Wait for the user to pick a direction (or hybrid) before rewriting production code.

---

## Step 4: Ship With Cohesive Light/Dark Toggle & Verification

Once the user picks a direction:
1. Implement the chosen direction cleanly across all target surfaces (web app, Antigravity plugin, etc.).
2. Include a **clean Sun/Moon Light/Dark theme toggle in the top header** (persisted via `localStorage` on web; overriding host theme cleanly on click in Antigravity MCP Apps).
3. Verify zero syntax/type errors, zero wrapped button arrows (`white-space: nowrap`), single-doctype CSP-safe bundles (for MCP Apps), and crisp mobile + desktop proportions.
