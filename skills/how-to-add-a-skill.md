# How to add a skill to your AI tool

A skill is a text file of instructions. You give it to your AI tool once, and it follows them. This guide shows how in Claude, Google Gemini, ChatGPT, and coding tools.

AI tools move their menus around often. If a button looks different on your screen, use the Workbench or [Any AI tool](#any-ai-tool) below. Both always work.

## Fastest start (icons or plain text)

Pick the style that suits your eyes or screen reader before you copy:

- **Visual icons (default):** One small icon per heading helps fast scanning. Uses `skills/<skill-name>/SKILL.md`.
- **Plain text (screen-reader friendly):** Zero emojis and zero arrow symbols, with clean headings. Uses `dist/plain/<skill-name>/SKILL.md`.

**Three easy ways to begin:**
1. **One-click Workbench:** Open the [ToolShed Workbench](https://krichshed.github.io/ToolShed/), pick **Visual icons** or **Plain text headings**, and click **Copy skill instructions** or **Download .zip for Claude / ChatGPT**.
2. **Guided setup helper:** Paste [`prompts/start-here.md`](../prompts/start-here.md) into any chat tool. It asks three quick questions and tells you which skill and version to copy.
3. **Copy directly from GitHub:** Open a skill folder under [`skills/`](README.md) (with icons) or [`dist/plain/`](../dist/plain/) (plain text), open `SKILL.md`, then click **Copy raw file** (two overlapping squares) or **Download raw file** (down arrow) at the top right.

## What happens when you paste it

If you paste a skill into a blank chat with no task yet, the AI answers with two short lines saying it is ready and waiting. It will not dump a long lesson or run the skill on its own instructions.

In visual icon mode, you can also type `"plain text"` at any time during a chat to strip icons from replies.

## Claude

### Save it as a skill (Pro, Max, Team, and Enterprise plans)

1. Download the ready-made `<skill-name>-icons.zip` or `<skill-name>-plain.zip` file from [ToolShed Releases](https://github.com/KRichshed/ToolShed/releases/latest) (or via the Workbench).
   *Manual fallback if a release zip is not there:* download `SKILL.md`, put it inside a new folder named `<skill-name>`, right-click the folder, and compress it into a `.zip` file.
2. In Claude, open **Customize**, then **Skills** (or **Settings > Capabilities**).
3. Upload the `.zip` file, then turn the skill on.
4. Start a new chat. Claude loads the skill when your message fits, or you can say `"use intent mirror"`.

If uploading fails, turn on **Code execution and file creation** in the same settings menu.

### Or put it in a project

If your plan has Projects: make a new project, open its instructions, paste the copied skill text, and save. Every chat in that project follows it.

## Google Gemini

Gems work on every Gemini plan, including free.

1. On a computer, go to [gemini.google.com](https://gemini.google.com).
2. In the left panel, click **Explore Gems**, then **New Gem**.
3. Give it a name, like **Intent mirror**.
4. Paste your copied skill text (from `SKILL.md` or `dist/plain/`) into **Instructions**.
5. Click **Save**.
6. Open your Gem from your Gems list whenever you want to use it. It also works in the Gemini phone app.

If a Gem says instructions are too long, add `SKILL.md` under **Knowledge > Add files** instead, and write `"Follow the instructions in SKILL.md for every message."` in **Instructions**.

You can only make or edit Gems on the website, not in the phone app.

## ChatGPT

### Save it as a skill (Business, Enterprise, and Edu plans)

1. In the left sidebar, click **Plugins**, then the **Skills** tab.
2. Click **Create**, then **Upload from your computer**, and choose `<skill-name>-icons.zip`, `<skill-name>-plain.zip`, or `SKILL.md`.
3. ChatGPT checks the skill, then loads it whenever your message fits.

### Or put it in a project

If your plan has Projects:

1. In the left sidebar, click **Projects**, then **New project**.
2. Open the project instructions (the gear icon or **Add instructions**).
3. Paste the copied skill text and save.
4. Start your chats inside that project.

ChatGPT's general **Custom instructions** box is too short for most skills, so use a Project instead.

## Any AI tool

This works everywhere, on any plan:

1. Start a new chat.
2. Paste the copied skill text as your first message and send it. The AI replies with two short lines saying it is ready and waits.
3. Send your real message next.

You will need to do this at the start of each new chat.

<details>
<summary><b>Coding & Agent Tools (Claude Code, Codex, Antigravity, Gemini CLI, Cursor, OpenCode)</b></summary>

If you cloned this repository on your computer, run `./skills/install-skills.sh` in your terminal:

- **Claude Code (default):** `bash ./skills/install-skills.sh` (installs to `./.claude/skills/`, add `--global` for `~/.claude/skills/`)
- **Universal `.agents/skills` (Codex, Antigravity, Gemini CLI, Cursor, OpenCode):** `bash ./skills/install-skills.sh --tool agents`
- **Install into both `.claude` and `.agents`:** `bash ./skills/install-skills.sh --tool all`
- **Plain text (zero emojis) for any tool:** add `--plain` (copies `dist/plain/<skill>/SKILL.md` as `SKILL.md`)
- **Single skill only:** add `--skill intent-mirror`
- **Remove later:** `bash ./skills/install-skills.sh --remove`

All installs back up existing skill folders automatically before replacing them.

</details>

## Using more than one skill

Tools with a skills library (Claude, ChatGPT on business plans, and coding agents) can hold all of them at once and pick the right one for each job.

In Gemini Gems and chat Projects, each Gem or Project holds one set of instructions. Make one for each skill, or pick the one you need most often.
