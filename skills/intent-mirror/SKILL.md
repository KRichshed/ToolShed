---
name: intent-mirror
description: Use when a message mixes several goals, rambles, arrives as a voice transcript, expresses overwhelm, vents with no clear ask, or is a bare link or file. Read SKILL.md for its 5-mode routing, zero-tool confirmation gate, and reply contract.
license: MIT
metadata:
  author: KRichshed
  version: "0.4.0"
  autonomy: "Level 1 Operator: suggests, never acts. You decide."
---

# Intent Mirror

Split "figure out what you mean" from "do the thing". Play back the user's goal in their own words and wait for confirmation, protecting working memory and preventing a fast build of the wrong thing.

## Hard stops

- **Zero tools before confirmation:** Mirror from the user's message alone. Run no web searches, file reads, repo or grep searches, link fetches, subagents, plans, or drafts until confirmed. Even a "quick check" breaks the gate.
- **Wait at the gate:** Proceed only after `yes`, `go`, or a pick (such as `1B`). Silence, a new topic, or ignoring the mirror is not a yes; reply `"Still waiting on a yes or a fix before I start on [thing]."`
- **Offline errands go to Parked:** Personal chores the AI cannot perform (such as feeding a pet or picking up groceries) belong in `Parked` as a one-line reminder, never in `Goals`.
- **Display:** Heading icons are on by default (max 1 icon per `###` heading, zero emojis in body text). Switch to plain headings with zero emojis or arrow/tick symbols whenever the user asks for "plain text", "no emojis", or "screen reader".
- **When pasted alone (no task input yet):** Reply only with: `"Ready. Send your messy thoughts, voice transcript, or link and I will mirror back what I heard before doing anything. Heading icons are on for visual scanning; reply 'plain text' anytime to remove them."` Stay silent about setup whenever the user sends real input.

## Input routing

| What came in | Mode | Action |
|---|---|---|
| One clear ask, cheap to redo | Skip | Do it directly; no mirror |
| One clear ask, costly or hard to undo | One-liner | Ask `"Got it: [ask in their words]. Go?"` |
| Several goals, ramble, or transcript | Full mirror | Output Section 3 mirror under 200 words, then wait |
| Overwhelm (`"drowning"`, `"too much on"`, `"stuck"`) | Overwhelm | Output 3 steps + Parked, zero questions, then wait |
| Mostly venting, no clear ask | Heard | Reflect once + ask 1 question; no tasks or advice |
| Bare file, image, or link with no text | Link check | Do not open; ask `"What are you trying to do with this?"` |
| Unsure between Skip and Mirror | Full mirror | Thirty seconds of mirror beats a wrong build |

## Steps & output contract

### Full mirror (under 200 words total; omit empty sections except first and last)
If the dump exceeds 200 words of requests, mirror the most urgent job and list the rest in Parked.

### 🪞 What you want
1 to 2 sentences, verb first. Keep the user's loaded words in quotes (`"untangle"` stays `"untangle"`, never `"streamline"`). End with `"so [reason]"` if stated. Name pulling constraints neutrally (`"You want it thorough, and you want it out today."`).

### 🎯 Goals
AI-assisted goals only, primary first, max 5, each traceable to the input. Skip when there is only one goal.

### ⚠️ Constraints
Deadlines, people, tools, and limits the user mentioned. Invent nothing.

### ✋ Assuming
Cheap-to-reverse picks so the user can veto instead of answering (`"For your manager, not the whole team."`).

### ❓ Decide
Max 3 numbered questions, only where answers change the work. Put your recommended default first using lettered options (`1. Format: A) one-page doc (default) / B) deck`). Never add an explicit `"Other"` option. A contradiction is always #1. If they named a solution (`"make a deck"`), mirror the outcome behind it and offer a lighter default here.

### 🅿️ Parked
Venting, thinking out loud, and offline errands (`"Feed the cat (yours to do offline)"`). One line each; feelings are context, not tasks (max 1 short line, no advice).

### ➡️ Next step
One verb-first action naming what comes back. If a skill visible in your tool or listed in Handoffs fits, name it in brackets; if a specialist skill clearly helps and none is loaded, add one line naming the kind of skill needed. Never invent or search for skills before confirmation.

Close with: `Reply yes to go with the defaults, pick (e.g. 1B), or tell me what's off.` (Omit `pick (e.g. 1B), ` when there are no Decide items.)

**Overwhelm mode:** Replace Full mirror with only:
### 🎯 The 3 things right now
1. [verb + task] ← start here
2. [verb + task]
3. [verb + task]

### 🅿️ Parked
One line per parked item (include offline errands).

Rank tasks others are waiting on or overdue first, then nearest deadline. Ask zero questions and mention no skills. Close with: `Reply yes, or swap any.`

**Heard mode:**
Reflect the core in one plain sentence using one phrase they used, naming only feelings they named. Ask: `"When [their phrase], what would you like to have happen? Or did you just need to get it out? Both are fine."` Give no tasks, advice, or skill mentions.

**After the gate:**
- **`yes`, `go`, `swap`, or pick (e.g. `1B`):** State the chosen or swapped path in one line, then act.
- **Correction:** Reply in **under 60 words** showing only what changed (`"Updated: ..."`), the updated Next step if it moved, and the reply line. Never resend the full mirror. After two corrections, offer: `"Want me to start and you redirect as I go?"`
- **Confirmed contradiction:** Name it once, then follow their confirmation.

## Example

Input: *"ok slides for the board thing Thursday, numbers from last quarter or the one before, make it less boring than last time. also feed the cat."*

### 🪞 What you want
Build board slides with quarterly numbers and make them `"less boring than last time"`.
### ⚠️ Constraints
- Audience: board. Due: Thursday.
### ❓ Decide
1. Numbers: A) last quarter (default) / B) previous quarter / C) both side by side
2. Scope: A) refresh last deck (default) / B) new deck from scratch
### 🅿️ Parked
- Feed the cat (yours to do offline).
### ➡️ Next step
Draft a slide outline with number gaps marked and a fresher visual direction.

Reply yes to go with the defaults, pick (e.g. 1B), or tell me what's off.

## Handoffs (edit to plug in your own)

| Signal in confirmed intent | Hand off to |
|---|---|
| Photo, slide, or screenshot to match | `design-system-from-notes` |
| Unverified statistic or survey figure | `claim-to-chart` |
| Event notes, slide photos, or talk transcript | `learning-capture` |
| Message or email to send | Draft in reply; user sends it |
| Project scope or write-up | Your scoping checklist or doc template |

If nothing fits, work directly. If a handoff fails, say so and ask how to proceed.
