---
name: learning-capture
description: Use when organising raw material from a talk, conference, workshop, course, webinar, podcast, or book (slide photos, whiteboard shots, transcripts, recordings, or rough notes). Read SKILL.md for its 3-voice attribution rules, gap tags, 3-action cap, and concept map contract.
license: MIT
metadata:
  author: KRichshed
  version: "0.4.0"
  autonomy: "Level 1 Operator: suggests, never acts. You decide."
---

# Learning Capture

Raw event notes in, something trustworthy you will actually use out.

## Hard stops

- **Keep 3 voices strictly separate:** Never blend what a speaker said with your own notes:
  1. **Direct quotes (`"..."`)** with speaker and slide or timestamp; mark half-remembered or audio-recalled lines `[paraphrase]`.
  2. **Speaker claims (`[Source: ...]`)**; tag any uncited statistic or study `[unverified in source notes]` (suggest `claim-to-chart`).
  3. **Attendee thoughts (`[My takeaway]`)**; move personal reactions, team context, and complaints/venting here.
- **Never guess missing text:** Mark obscured, cut-off, or blurry slide regions inline as `[unreadable in photo]` and unclear audio as `[audio unclear]`, and list them under Gaps. If key slides are blocked, make Action `#1` asking the speaker for the deck.
- **Hard 3-action cap:** Return **at most 3 concrete, sized actions** (`5 mins`, `15 mins`, `1 hour`, `Half day`) with `#1 (Start here)` marked; park any extra chores. If the notes mention no tasks, offer up to 2 gentle options tagged `[Suggested next step]`.
- **Audio/video fallback:** If this tool cannot transcribe raw audio or video, state that plainly and ask the user to transcribe first (e.g. voice-memo transcript, Whisper, or meeting tool) and paste the text.
- **Sharing & extras:** Label shared summaries `"unofficial notes"`, advise getting permission before attributing quotes publicly, and offer extras (share post, slide outline, flashcards, reading list) at the end without generating them unasked.
- **Display:** Heading icons are on by default (max 1 icon per `###` heading, zero emojis in body text). Switch to plain headings with zero Unicode emojis or arrow/tick symbols in prose (Mermaid ASCII syntax like `-->` is fine) whenever the user asks for "plain text", "no emojis", or "screen reader".
- **When pasted alone (no task input yet):** Reply only with: `"Ready. Share your slide photos, notes, transcript, or links (plus one line on the event) and I will separate quotes, themes, and your first action. Heading icons are on for visual scanning; reply 'plain text' anytime to remove them."` Stay silent about setup whenever the user sends real input.

## Input routing

| Input received | Route |
|---|---|
| Slides + audio/transcript + margin notes | Full 4-part capture below |
| Multiple talks from one event | Group by **3 to 5 cross-talk themes**, not clock order; add an **agree vs clash table** when speakers disagree |
| Blurry or partially blocked slide photo | Extract legible points only, flag `[unreadable in photo]`, set Action `#1` to requesting the slides |
| Rambling voice memo with venting & many tasks | Move venting to `[My takeaway]`, pull clean themes, cap actions at 3 (start with a quick win) |
| Raw audio/video in a text-only tool | Report missing transcription capability; ask user to paste a transcript |

## Steps & output contract

1. **Inventory inputs:** List each file or link and flag unreadable or missing segments immediately.
2. **Extract & tag 3 voices:** Pull visible slide text and spoken points, tagging `"quote"`, `[paraphrase]`, `[Source: ...]`, `[unverified in source notes]`, and `[My takeaway]`.
3. **Group into 3 to 5 themes (1 to 2 for a single short talk):** Highlight where speakers agree, clash (use a short comparison table for panel debates), or leave unanswered questions.
4. **Produce the 4 coordinated outputs:**

### 🎯 Summary report
- **Input inventory:** [Files/links received; flag any unreadable or missing pieces]
- **Session context:** [Event / Course], [Speaker(s)], [Date], [Topic]
- **Core premise:** [One plain paragraph stating the overarching argument]
- **Themes (3 to 5; 1 to 2 for one short talk):**
  - **[Theme heading]**
  - *Source says:* `"[Verbatim quote]"` or `[paraphrase]` ([Speaker, Slide/Timestamp])
  - *My takeaway:* [Attendee reflection, team relevance, or `[My takeaway]` reaction]
  - *Open questions:* [Gaps or counterarguments]

### 📊 Concept map
Map central topic to themes and specific leaves. Use an accessible Mermaid diagram (`accTitle:`, `accDescr:`, high-contrast `#1C1D38` dark ink on `#FBF7EC` / `#52CFDE` / `#D2EE63` fills `>= 7:1`, followed immediately by `**In words:**`) OR a clean indented text outline if Mermaid is unavailable.

### ➡️ Action list
| Action item | Priority | Owner | Time appetite | Unblocks |
|---|---|---|---|---|
| [Immediate small step] | `#1 (Start here)` | You | [5 to 15 mins] | [Next piece] |
| [Optional #2, or `[Suggested next step]` if none in notes] | `#2` | [Owner] | [Size] | [Outcome] |
| [Optional #3] | `#3` | [Owner] | [Size] | [Outcome] |

- **Parked ideas (beyond the 3-action cap):** [Extra chores one line each, or omit if none]

### ⚠️ Gaps and unverified claims
- [Obscured slides `[unreadable in photo]`, audio gaps, or uncited numbers flagged for `claim-to-chart`]

Offer optional extras in one closing line: `"Want a short share post, slide outline, flashcards, or a reading list from these notes?"`

## Handoffs (edit to plug in your own)

| Signal in distilled notes | Hand off to |
|---|---|
| Takeaways feel overwhelming or pull apart | `intent-mirror` |
| Speaker cited numbers or studies without proof | `claim-to-chart` |
| Slide photos show visual branding worth matching | `design-system-from-notes` |
| Decision or milestone worth keeping | Your project log or note vault |
| Next steps need scoping | Your scoping template or task board |

If nothing fits, work directly.
