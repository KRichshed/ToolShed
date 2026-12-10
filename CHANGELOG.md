# Changelog

Every big change in ToolShed sits here in plain English, newest first.

Want test results for this release? Read the [v0.4.0 test notes](notes/v0.4.0-evaluations.md).

## [v0.4.0] - December 2026

Small-model fixes, zero-emoji files, and the Richshed Workbench page.

- **Fits smaller AI tools.** Cut `intent-mirror` from `8,781` bytes down to `6,801` bytes. All four skills stay under `7,000` bytes so strict tools read every line.
- **Safety rules up front.** Moved key safety rules (`Hard stops`) to the top of each skill. Moved tool handoffs to the bottom.
- **Calm start in blank chats.** Pasting a skill by itself now gives a short `"Ready."` line and waits for you.
- **Sharper rules across all four skills:**
  - `claim-to-chart`: Stops on `Not found` with a Claim card and zero charts. Adds offline rules, pauses on mixed claims, and drops old teal text.
  - `design-system-from-notes`: Drops fixed Richshed colours so the AI reads your own photo or mood words first. Aims for `7:1` body contrast and marks guesses `*estimated contrast*`. Makes CSS and `tokens.json` opt-in.
  - `learning-capture`: Keeps direct quotes, speaker claims, and your own notes apart. Flags hidden slide text (`[unreadable in photo]`) and caps next steps at three items.
  - `intent-mirror`: Stops tool searches before you say yes. Puts offline chores in `Parked`, numbers options `A)` and `B)`, and keeps fixes under `60` words.
- **Icons or plain text.** Keeps `9` clean heading icons (`1` per `###` heading). Adds zero-emoji files in [`dist/plain/`](dist/plain/README.md) and a three-step starter prompt in [`prompts/start-here.md`](prompts/start-here.md).
- **Richshed style page.** Built [`site/index.html`](site/index.html) to match `richshed.com` (`Oatmeal` light and `Indigo` dark modes, ruled rows, self-hosted `Bitter` and `Bricolage` fonts, and a dark-mode switch).
- **Installer and test tools.** Added multi-tool flags in [`install-skills.sh`](skills/install-skills.sh), added [`registry.yaml`](tools/registry.yaml) and [`build_dist.py`](tools/build_dist.py), and grew tests to `82` checks.

## [v0.3.0] - October 2026

Newcomer guides, honest labels, and written checks.

- **Newcomer paths.** Added a `"New here?"` section to `README.md` with clear paths for skills, stories, and Git basics.
- **Simple ladder diagram.** Added a chart showing how prompts grow into skills, and skills join in agents.
- **Plain glossary.** Added [`GLOSSARY.md`](GLOSSARY.md) to explain Git and AI terms with clear everyday examples.
- **Easy feedback.** Added [`CONTRIBUTING.md`](CONTRIBUTING.md) and simple forms so anyone can ask questions without terminal tools.
- **Honest demo cards.** Marked sample quotes and numbers on preview cards as `EXAMPLE` data with high contrast.
- **Written test cases.** Added Given/When/Then tests in `CHECKS.md` for happy runs, messy notes, and safe stops.
- **Readability checks.** Added [`check_skills.py`](tools/check_skills.py) to check spelling, reading grade, contrast, and clean labels.

## [v0.2.0] - October 2026

Shared colours, safer diagrams, and build notes.

- **Updated colours.** Moved cards and diagrams to warm cream paper `#FBF7EC`, dark indigo ink `#1C1D38`, pool `#52CFDE`, and lime `#D2EE63`.
- **Screen-reader diagrams.** Added titles, descriptions, and `**In words:**` notes under every diagram. Removed old teal hex codes.
- **Build stories.** Added plain-English stories in [`notes/`](notes/README.md) showing why each skill exists and how I tested it.
- **Skill table.** Added the `"Which skill do I need?"` table in `skills/README.md`.
- **Clear bounds.** Marked every skill Level 1 so the AI only suggests steps and waits on your say.

## [v0.1.0] - October 2026

First public release.

- **Four skills.** Launched `intent-mirror`, `learning-capture`, `claim-to-chart`, and `design-system-from-notes`.
- **Setup guide.** Added [`skills/how-to-add-a-skill.md`](skills/how-to-add-a-skill.md) with copy-paste steps for Claude, Gemini, and ChatGPT.
