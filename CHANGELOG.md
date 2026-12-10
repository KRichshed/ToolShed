# Changelog

All notable changes to ToolShed are documented on this page.
This project uses plain English release notes written for human readers, newest first.

## [v0.4.0]

### Cross-model hardening, spec alignment, and the Open-Door Workbench

- **Codex byte budget & front-loaded safety:** Shortened `intent-mirror/SKILL.md` from 8,781 bytes to ~6,700 bytes so no prompt gets truncated at Codex's 8,000-byte limit. Moved `## Hard stops` into the top 1,500 bytes of all four skills and moved `## Handoffs` to the bottom.
- **Trigger-first discovery:** Rewrote all four YAML `description` fields to focus on user triggers without leaking workflow recipes.
- **Cold-load handshake:** Added a two-line ready reply to every `SKILL.md` so pasting a skill into a blank chat waits calmly instead of dumping an explanation.
- **Fixed spec drift across all four skills:**
  - `claim-to-chart`: Added the `Not found` no-chart stop (Claim card only), offline and paywall fallback, smart pre-chart pause on `Adjusted` or `Disputed` claims, chart limits (max 7 series, no 3D, no dual-axis, no pie over 3 slices), `>= 7:1` contrast, portable visual plus raw-table contract, and updated `notes/claim-to-chart.md` off legacy teal wording.
  - `design-system-from-notes`: Removed hardcoded KRichshed hexes and fonts from `SKILL.md` to eliminate anchoring bias, aligned body contrast to `>= 7:1` (with hue-preserving lightness nudging and honest `*estimated contrast*` labels when code execution is off), added mood-word and multi-slide drift routes, and made `tokens.json` and `:root` CSS opt-in on request.
  - `learning-capture`: Enforced strict 3-voice attribution (`"quote"` vs `[paraphrase]` vs `[My takeaway]`), `[unreadable in photo]` gap markers, theme-first multi-talk conflict tables, accessible Mermaid diagrams, and a 3-action cap with `[Suggested next step]` tags.
  - `intent-mirror`: Banned speculative read-only tool calls before confirmation, routed offline life-admin chores to `Parked`, and switched to native `###` headings for screen readers.
- **Accessible dual-track onboarding:** Standardised a capped 9-icon heading lexicon across skills, compiled zero-emoji mirrors in `dist/plain/`, added `prompts/start-here.md` (three-question setup helper), and built the zero-dependency `site/index.html` Workbench.
- **Multi-harness tooling & CI:** Added `tools/registry.yaml`, `tools/build_dist.py`, dynamic multi-tool support in `skills/install-skills.sh` (`--tool`, `--plain`, `--skill`, preserving `.claude/skills` default), upgraded `tools/check_skills.py`, and added GitHub Actions verification, Pages, and release `.zip` workflows.

## [v0.3.0] — October 2026

### Evergreen skills audit and newcomer front door

- **Newcomer paths:** Added a "New here?" section to the main `README.md` with three clear pathways for copying skills, reading the companion stories, and learning repository basics.
- **Prompts to skills to agents:** Added a plain-English hierarchy diagram showing how prompts ladder into skills and skills ladder into agents.
- **Repository glossary:** Created `GLOSSARY.md` explaining key Git and AI terms using everyday pictures and simple words.
- **Helping out:** Added `CONTRIBUTING.md` and friendly GitHub issue templates so anyone can ask questions or suggest ideas without needing terminal commands.
- **Honest skill cards:** Audited visual previews in `skills/*/assets/` so sample numbers, quotes, and sources are clearly labelled as made-up demo examples with high-contrast dark ink (`15.3:1`).
- **Written checks:** Added testable Given/When/Then checks to each skill in `skills/*/CHECKS.md` covering happy paths, messy inputs, and failure cases.
- **Folder signposts:** Added clear signposts to `agents/` and `prompts/` explaining how prompts ladder into skills and agents.
- **Automated verification:** Added `tools/check_skills.py` to check for honest labels, Australian spelling, front-door guides, readability, and card boundaries.

## [v0.2.0] — October 2026

### KRichshed v2 design tokens and accessible architecture

- **Design tokens:** Aligned all visual cards and diagrams with the KRichshed v2 palette (`#FBF7EC` paper, `#1C1D38` indigo text, `#52CFDE` pool focal accent, and `#D2EE63` lime outcome badge).
- **Accessible diagrams:** Added `accTitle:`, `accDescr:`, and following `**In words:**` text summaries to all Mermaid diagrams. Removed legacy teal colours.
- **Companion stories:** Published companion notes in `notes/` explaining why each skill was built, how it was tested, and lessons learned.
- **Decision table:** Added a "Which skill do I need?" table to `skills/README.md` linking each task to the right tool.
- **Standard frontmatter:** Standardised frontmatter across skills with explicit Level 1 Operator boundaries.

## [v0.1.0] — October 2026

### Initial release of skills

- **Initial skills:** Launched four tools for people getting started with AI: `intent-mirror` (goal clarification), `learning-capture` (event notes organisation), `claim-to-chart` (data verification), and `design-system-from-notes` (style extraction).
- **Setup guide:** Added `skills/how-to-add-a-skill.md` with step-by-step install instructions for Claude, Google Gemini, and ChatGPT.
