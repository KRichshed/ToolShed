# Skills

Plain-English instructions you give your AI tool so it handles one repeatable job well.

A skill is a text file of instructions. You load it into your AI tool once. After that, it follows those instructions whenever you ask it to do that job.

## Skills made for getting started

Every skill in `skills/` is written in plain English for people getting started with AI tools. Each folder holds a `README.md` guide, a `CHECKS.md` test sheet, and a `SKILL.md` file with visual heading icons. Need zero emojis for a screen reader? Grab the matching file in [`dist/plain/`](../dist/plain/) or toggle plain mode on the [ToolShed Workbench](https://krichshed.github.io/ToolShed/).

Not sure where to start? Paste [`prompts/start-here.md`](../prompts/start-here.md) into any AI chat for three quick setup questions.

## Which skill do I need?

Find your situation in the table below to see which tool fits best.

| If you want to… | Use this tool | What you get |
|---|---|---|
| Sort out a messy brain dump before the AI builds anything | [intent-mirror](intent-mirror/) | A short summary of your goal to check and approve |
| Turn conference slides, photos, or recordings into clear notes | [learning-capture](learning-capture/) | A readable report, a concept mind map, and an action list |
| Check where a number came from and make an accessible chart | [claim-to-chart](claim-to-chart/) | An honest source check and a clear chart with safe colours |
| Pull colours and fonts from a slide or photo to reuse | [design-system-from-notes](design-system-from-notes/) | A one-page mini design system with contrast ratings |

## How to get started with a skill

```mermaid
flowchart TD
    accTitle: How to get started with a ToolShed skill
    accDescr: Start with your rough notes, ideas, or numbers. Pick a skill from the shed. Each skill checks its plan with you first, then produces clear, accessible work you control.
    A["1. Start with your rough notes, slides, or numbers"] --> B["2. Pick a skill from the shed"]
    B --> C["intent-mirror: clarify your goal"]
    B --> D["learning-capture: organise event notes"]
    B --> E["claim-to-chart: check source numbers"]
    B --> F["design-system-from-notes: extract colours"]
    C --> G["3. The skill checks with you before acting"]
    D --> G
    E --> G
    F --> G
    G --> H["4. Clear, accessible result you control ✓"]
    classDef step fill:#FBF7EC,stroke:#1C1D38,stroke-width:2px,color:#1C1D38
    classDef ask fill:#FFFFFF,stroke:#1C1D38,stroke-width:2px,color:#1C1D38
    classDef focal fill:#52CFDE,stroke:#1C1D38,stroke-width:2px,color:#1C1D38
    classDef done fill:#D2EE63,stroke:#1C1D38,stroke-width:2px,color:#1C1D38
    linkStyle default stroke:#1C1D38,stroke-width:2px
    class A,C,D,E,F,G step
    class B focal
    class H done
```

**In words:** start with whatever you have, such as raw notes, a slide photo, or a number from a talk. Pick the skill that matches your job and paste its `SKILL.md` file into your AI chat tool. Each skill checks with you before it acts, so every path leads to clear work you control.

## Skills in the shed so far

Each skill has its own folder with `README.md` to explain how it works, `CHECKS.md` to list its test cases, and `SKILL.md` with instructions for your AI tool.

| Skill | What it does | Companion story |
|---|---|---|
| [intent-mirror](intent-mirror/) | Turns a messy brain dump into a short summary you check before the AI does anything | [Notes](../notes/intent-mirror.md) |
| [learning-capture](learning-capture/) | Turns event photos, notes, and recordings into a report, a mind map, and an action list | [Notes](../notes/learning-capture.md) |
| [claim-to-chart](claim-to-chart/) | Checks where a statistic came from, then charts it with colours everyone can read | [Notes](../notes/claim-to-chart.md) |
| [design-system-from-notes](design-system-from-notes/) | Takes the colours and fonts from one picture and reuses them so everything matches | [Notes](../notes/design-system-from-notes.md) |

## How to use a skill

To use any skill, you give its `SKILL.md` file (or the plain version from [`dist/plain/`](../dist/plain/)) to your AI tool.

- **Fastest way:** Open the [ToolShed Workbench](https://krichshed.github.io/ToolShed/) to toggle visual icons or plain text and copy in one click.
- Follow [How to add a skill](how-to-add-a-skill.md) for step-by-step guides in Claude, Google Gemini, ChatGPT, and coding tools.
- In a hurry? Start a new chat, paste the text of `SKILL.md` as your first message, and send it. The AI replies with two short lines saying it is ready and waits for your input.
- **Using a coding tool?** Open the Coding & Agent Tools toggle in [How to add a skill](how-to-add-a-skill.md) for the local installer script.

## Adding a new skill

If you want to write a new skill, follow our [README-template.md](README-template.md). It outlines the writing rules, required sections, and accessibility checks.
