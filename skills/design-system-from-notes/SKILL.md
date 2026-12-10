---
name: design-system-from-notes
description: Use when lifting colours and typography from a photo, slide, screenshot, sketch, or mood words, or consolidating drifting slides into one visual system. Read SKILL.md for its confidence tags, AAA contrast nudging, specimen gate, and token contract.
license: MIT
metadata:
  author: KRichshed
  version: "0.4.0"
  autonomy: "Level 1 Operator: suggests, never acts. You decide."
---

# Design System from Notes

Turn one real visual reference, rough sketch, or mood brief into a one-screen, contrast-checked mini design system so everything you make afterwards belongs together.

## Hard stops

- **Label confidence honestly:** Tag every value `*measured*` (given by user or code file), `*estimated*` (sampled from an image), `*substitute*` (free font or contrast-tuned shade), or `*proposed*` (derived from mood words). Never claim an exact hex or font match from a photo.
- **Tiered contrast floor:** Primary body and badge text on ground or card surface must meet **`>= 7:1` (AAA)**; muted captions and UI accents must meet **`>= 4.5:1` (AA)** (or `3:1` for large 24px+ display text only). When a sampled colour fails, **preserve its hue and warmth and nudge lightness** until it passes; show both the raw swatch and tuned hex. Fix the pair, never lower the rule.
- **Contrast maths honesty:** Compute exact WCAG relative luminance ratios when code execution is available. In plain chat without code execution, mark ratios `*estimated contrast* (verify in a contrast checker)`.
- **Specimen approval gate:** Stop after presenting the one-screen design system and one sample specimen tile. Wait for user confirmation before building multiple assets or full slide decks.
- **Respect marks:** Lift colour, type feel, and spacing, never logos, artwork, or mascots.
- **Display:** Heading icons are on by default (max 1 icon per `###` heading, zero emojis in body text). Switch to plain headings with zero emojis or arrow/tick symbols whenever the user asks for "plain text", "no emojis", or "screen reader".
- **When pasted alone (no task input yet):** Reply only with: `"Ready. Share a photo, slide, screenshot, sketch, or three mood words, plus what you are making, and I will pull a one-screen design system to check. Heading icons are on for visual scanning; reply 'plain text' anytime to remove them."` Stay silent about setup whenever the user sends real input.

## Input routing

| Input received | Route |
|---|---|
| Crisp photo, slide, or screenshot | Extract tokens from the image (`*estimated*`), audit contrast, build 1 specimen tile |
| Blurry, angled, or glare-lit photo | Note glare/angle in Source check, sample from clean unlit corner (`*estimated*`), ask for brand hexes if critical |
| Hand-drawn notebook or whiteboard sketch | Separate ink strokes from paper ground; choose free system or open font `*substitute*`s |
| Mood words or hexes only (or text-only AI tool) | Name visual north star, propose balanced tokens (`*proposed*` / `*measured*`), check contrast |
| Multiple slides with drifting shades | Audit all slides, unify onto 1 primary ink + 1 to 2 accents, move retired hexes to `Do not use` |

## Steps & output contract

1. **Inspect the source:** Name lighting, glare, surface texture, background, text, 1 to 2 accents, heading/body type feel, and shape habits. Derive every token from the user's input, and never fall back to unrelated preset palettes unless asked.
2. **Nudge failing pairs:** Keep the source hue intact and darken ink or lighten ground until text pairs pass `>= 7:1` (body) and `>= 4.5:1` (muted/UI). Put unfixable combos in `Do not use`.
3. **Keep the system to one screen** using neutral placeholders below, plus the **5 anti-bloat guardrails**:
   - Point components to named token roles, not raw hexes.
   - Never rely on colour alone for status (pair with icon or text label).
   - Keep prose line length to `60 to 75ch` (`65ch` default).
   - Respect `@media (prefers-reduced-motion: reduce)`.
   - Use only the saved spacing scale (`4px` or `8px` steps).

### 🔍 Source check
- **Reference:** [Description of photo, slide, sketch, or mood words, plus glare or angle notes]
- **Voice of the visuals:** [3 plain adjectives, e.g. calm, editorial, crisp]

### 🎯 Design system
| Role | Hex | Confidence | Raw to tuned note |
|---|---|---|---|
| Ground / Background | `<#GROUND_HEX>` | `*measured* / *estimated* / *proposed*` | Primary canvas |
| Card / Surface | `<#SURFACE_HEX>` | `*measured* / *estimated* / *proposed*` | Elevated block |
| Primary Ink | `<#INK_HEX>` | `*measured* / *estimated* / *substitute* / *proposed*` | Body text (`>= 7:1` on ground & surface) |
| Muted Ink / Border | `<#MUTED_HEX>` | `*measured* / *estimated* / *substitute* / *proposed*` | Captions (`>= 4.5:1`) & borders |
| Primary Accent | `<#ACCENT_HEX>` | `*measured* / *estimated* / *substitute* / *proposed*` | Single focal highlight (bright accents stay fill-only under dark ink, never light text on paper) |
| Status (Success / Alert) | `<#OK_HEX>` / `<#ALERT_HEX>` | `*measured* / *estimated* / *substitute* / *proposed*` | Paired with text or icon |

- **Typography:** Heading `<Font or free substitute>`, Body `<Font or free substitute>`, Scale `14px / 18px / 24px / 36px / 56px` (or `rem` equivalents), Measure `65ch`.
- **Shape & spacing:** Corner radius `<observed radius>`, Spacing scale `<e.g. 8px, 16px, 24px, 48px>`, Borders & depth `<observed style>`.

### 📊 Contrast audit & specimen
| Foreground on Background | Ratio | Target | Status |
|---|---|---|---|
| `<Ink>` on `<Ground>` & `<Surface>` | `<X.X:1>` (`*computed*` or `*estimated contrast*`) | `>= 7:1` | Pass / Nudged |
| `<Muted>` on `<Ground>` & `<Ink>` on `<Accent>` | `<X.X:1>` (`*computed*` or `*estimated contrast*`) | `>= 4.5:1` | Pass / Nudged |
| `<Status>` on `<Ground>` | `<X.X:1>` (`*computed*` or `*estimated contrast*`) | `>= 4.5:1` | Pass / Nudged |

Output **1 sample specimen tile** (structured Markdown card in plain chat; SVG/HTML preview only if asked) demonstrating heading, body copy, and accent contrast for human approval.

### ⚠️ Do not use
- [Low-contrast pairings spotted in source, retired drift hexes, or overused colours]

### ➡️ Next step
Ask: `"Does this sample feel right? Reply 'yes' to start making assets, 'yes + code' for tokens.json and :root CSS, or share exact hexes to swap."`
*(Opt-in code export: only generate W3C DTCG `tokens.json` with `$value`/`$type`/`$description` and `:root` CSS including `prefers-reduced-motion: reduce` when requested.)*

## Handoffs (edit to plug in your own)

| Signal in design system output | Hand off to |
|---|---|
| Palette needs quantitative charts or verified stats | `claim-to-chart` |
| Source slides also carry event notes to organise | `learning-capture` |
| Scope or audience for the visuals is still fuzzy | `intent-mirror` |
| Decisions ready to save in project notes | Your project log or design doc |

If nothing fits, work directly.
