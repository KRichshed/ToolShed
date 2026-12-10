# ToolShed

**Good AI work starts with clear inputs.** ToolShed is a growing kit of plain-English AI skills you can copy into any AI tool today.

Plain English. Honest limits. Your hands stay on the wheel. Built by [Richshed](https://richshed.com).

## New here?

Welcome to ToolShed. Everything here works for people starting out with AI, in any chat app or coding tool. Choose a path:

1. **Try the Workbench:** Open the [ToolShed Workbench](https://krichshed.github.io/ToolShed/) to switch between visual heading icons and plain text headings, then copy a skill in one click. Or open [`prompts/start-here.md`](prompts/start-here.md), click **Copy raw file**, and paste it into any AI chat for three quick questions.
2. **Copy a skill:** Head to [`skills/`](skills/) for skills with visual heading icons, or [`dist/plain/`](dist/plain/) for zero-emoji plain text. Paste one into Claude, ChatGPT, or Google Gemini and start chatting.
3. **Read the stories:** Visit [`notes/`](notes/) to see why each skill was made, how it was tested, and what changed along the way.
4. **Learn how GitHub works:** Read our plain-English [GLOSSARY.md](GLOSSARY.md) to learn GitHub words with everyday pictures. Then see [How to add a skill](skills/how-to-add-a-skill.md) for quick setup steps.

Need help or want to suggest an idea? Read [CONTRIBUTING.md](CONTRIBUTING.md) to ask questions without needing Git commands. Want to see what changed or how the skills scored? Read [CHANGELOG.md](CHANGELOG.md) and the [v0.4.0 evaluation notes](notes/v0.4.0-evaluations.md).

## Why these skills exist

Each skill stays calm and clear. You get plain English, honest gaps, and real examples so you can build steady AI habits without noise.

You stay in control at every turn. Each tool suggests, and you make every final call.

## How prompts, skills, and agents fit together

```mermaid
flowchart TD
    accTitle: How prompts, skills, and agents fit together in ToolShed
    accDescr: A three-step ladder for people starting out with AI. Prompts are single questions. Prompts grow into reusable skills. Skills combine into agents, leading to clear work you control.
    A["1. Prompts (prompts/): one question you ask once"] --> B["2. Skills (skills/): a reusable guide for one job"]
    B --> C["intent-mirror: clarify your goal"]
    B --> D["learning-capture: organise event notes"]
    B --> E["claim-to-chart: check source numbers"]
    B --> F["design-system-from-notes: extract colours"]
    C --> G["3. Agents (agents/): skills working together in steps"]
    D --> G
    E --> G
    F --> G
    G --> Z["Clear, accessible work you control ✓"]
    classDef step fill:#FBF7EC,stroke:#1C1D38,stroke-width:2px,color:#1C1D38
    classDef ask fill:#FFFFFF,stroke:#1C1D38,stroke-width:2px,color:#1C1D38
    classDef focal fill:#52CFDE,stroke:#1C1D38,stroke-width:2px,color:#1C1D38
    classDef done fill:#D2EE63,stroke:#1C1D38,stroke-width:2px,color:#1C1D38
    linkStyle default stroke:#1C1D38,stroke-width:2px
    class A,C,D,E,F,G step
    class B focal
    class Z done
```

**In words:** a **prompt** is a single question you type once. When you want the AI to handle that job the same way every time, a prompt ladders into a **skill**. When several skills work together across a larger workflow, a skill ladders into an **agent**. Every step leads to clear, accessible work you control.

## Skills in the shed so far

Each skill in [`skills/`](skills/) does one focused job well. You can copy one into any AI chat app, like Claude, ChatGPT, or Gemini, with zero special setup:

- **[intent-mirror](skills/intent-mirror/):** Plays back your messy thoughts in under 200 words so you can check your goal before the AI starts building.
- **[learning-capture](skills/learning-capture/):** Turns event photos, slides, and voice notes into a tidy report, a concept map, and an action list.
- **[claim-to-chart](skills/claim-to-chart/):** Checks where a statistic came from and draws a clear bar chart with high-contrast colours.
- **[design-system-from-notes](skills/design-system-from-notes/):** Pulls colours and fonts from a slide or photo into a one-page token sheet you can reuse.

## What's in the shed

| Folder | What's in it |
|---|---|
| [`skills/`](skills/) | Skills: reusable instruction guides you can load into any AI chat app |
| [`notes/`](notes/) | Companion stories: why each skill was built, how it was tested, and lessons learned |
| [`prompts/`](prompts/) | Prompts: single-use questions you can copy and paste into any AI tool |
| [`agents/`](agents/) | Agents: multi-step role setups where skills work together with human checkpoints |

## Using anything here

Everything here is plain markdown. That means it works with any AI chat app that accepts written instructions.

To get started with a skill, read [How to add a skill](skills/how-to-add-a-skill.md) or visit [`skills/`](skills/). If you want to see why each skill was made, check the companion stories in [`notes/`](notes/). You can also check our [GLOSSARY.md](GLOSSARY.md), [CONTRIBUTING.md](CONTRIBUTING.md), and [CHANGELOG.md](CHANGELOG.md).
