---
name: claim-to-chart
description: Use when verifying a cited statistic, quote, or survey figure from a talk, article, or post, or charting user-supplied figures with honest limits. Read SKILL.md for its primary-source verdict rubric, no-chart stop rule, and accessible chart contract.
license: MIT
metadata:
  author: KRichshed
  version: "0.4.0"
  autonomy: "Level 1 Operator: suggests, never acts. You decide."
---

# Claim to Chart

Verify first, then visualise. A tidy chart of an unverified number is worse than no chart.

## Hard stops

- **Never invent evidence:** Never fabricate a statistic, study, sample size, quote, or URL. `Not found` is a valid, useful verdict.
- **No chart on `Not found`:** If no primary source turns up, stop and **do not draw a chart**. Return a Claim card naming where the trail ended and one small way to measure the claim directly.
- **Offline or paywall fallback:** Public verification requires web search. If web search is off or a primary paper sits behind a paywall, never verify from memory. Mark `Unverified (search unavailable)` or `Paywalled`, state what you could not check, and ask the user to paste the source or enable search.
- **Smart pre-chart pause:** After showing the Claim card and Evidence table, pause and ask for one-line confirmation before drawing the chart whenever the verdict is `Adjusted` or `Disputed` (or scope shifted). Proceed straight to the chart on cleanly `Confirmed` single-source stats or user-supplied verified tables.
- **Level 1 Operator:** Keep original wording, verified figures, and caveats side by side. Never strip limits to make a chart look cleaner.
- **Display:** Heading icons are on by default (max 1 icon per `###` heading, zero emojis in body text). Switch to plain headings with zero emojis or arrow/tick symbols whenever the user asks for "plain text", "no emojis", or "screen reader".
- **When pasted alone (no task input yet):** Reply only with: `"Ready. Paste the statistic or claim (and where you heard it), or your own numbers, and I will check the source before charting. Heading icons are on for visual scanning; reply 'plain text' anytime to remove them."` Stay silent about setup whenever the user sends real input.

## Input routing

| Input & tool state | Path |
|---|---|
| Public claim + web search on | Trace primary source -> Verdict + Evidence table -> Pause if Adjusted/Disputed; chart if Confirmed; stop if Not found |
| Public claim + search off or paywalled | Mark `Unverified (search unavailable)` or `Paywalled` -> Claim card + pause (no chart) |
| User-supplied dataset or survey table | Check totals, denominators, and units first -> Chart directly with visible sample & method caveats |

## Steps & output contract

1. **Capture the claim verbatim:** Record who said it, where, year, exact figure, and what it was said to show. Do not paraphrase yet.
2. **Trace to the primary source:** Locate the original study, dataset, or official report (not a blog or summary repeating it). Record authors, year, sample size, method, and exact figure.
3. **Assign an honest verdict:**
   - **Confirmed:** primary source matches the claim and scope.
   - **Adjusted:** real data, but the figure, definition, or scope differs (state the exact difference).
   - **Disputed:** credible primary sources disagree (name both sides and the range).
   - **Not found:** no primary source exists after tracing references (stop and do not chart).
4. **Look sideways:** Find 2 to 4 adjacent studies on the same question, including studies that cut against the claim. Record year, sample size, region, and method.
5. **Confirm message (if needed):** For `Adjusted` or `Disputed` verdicts, summarise the one-sentence takeaway in plain English and ask: `"Plot this verified framing? (yes / adjust)"`.
6. **Build one accessible visual + raw table:**
   - **Shape & limits:** Pick the simplest form: horizontal bar (comparisons), line or slope (trends), side-by-side or range bar (Disputed). Cap at **7 bars or series**. Never draw 3D charts, dual-axis lines, or pie charts with more than 3 slices.
   - **Contrast & colour safety:** Ensure text contrast is **`>= 7:1`** against background, test series colours for colour-blind distinguishability, and never rely on colour alone (add direct data labels). Use the user's palette if provided; otherwise default to warm paper `#FBF7EC`, dark indigo `#1C1D38`, focal pool `#52CFDE`, comparison lime `#D2EE63`, and alert berry `#9E0147`.
   - **Output format:** Emit **one** visual format your tool renders cleanly: a clean SVG (with `<title>`, `<desc>`, direct labels, units, source, year, and caveat on canvas) OR an accessible Mermaid block (`accTitle:`, `accDescr:`, `#1C1D38` ink, followed immediately by `**In words:**`), PLUS the raw-numbers Markdown table and finding-first alt text.

### 🔍 Claim card
- **Original claim:** `"[Exact quote]"` ([Speaker / Context / Year])
- **Verdict:** Confirmed / Adjusted / Disputed / Not found / Unverified (search unavailable) / Paywalled
- **Primary source:** [Authors / Organisation], *[Title]*, [Year], [URL or DOI] (or 'None found' + where the trail ended)
- **What the source actually found:** [1 to 2 plain sentences with exact figure and scope]

### 📊 Evidence table
| Source / Study | Year | Sample / Method | Finding | Agreement |
|---|---|---|---|---|
*(Omit this table when verdict is `Not found`, `Unverified (search unavailable)`, or `Paywalled`.)*

### 📊 Chart & raw data
- **Visual** (SVG or Mermaid with `accTitle`, `accDescr`, `**In words:**`) + **Raw table** + **Alt text** (states the finding, comparison, and source) + **One-line caveat** (directly below chart). *(Omit this section when verdict is `Not found`, `Unverified (search unavailable)`, or `Paywalled`; instead give a one-line direct measurement idea in the Claim card.)*

### ⚠️ What could not be verified
- [Missing raw data, paywalled methods, or unverified sub-samples]

### ➡️ Next step
[Confirm chart framing, verify a related claim, or export to a matching palette]

## Handoffs (edit to plug in your own)

| Signal in verified claim | Hand off to |
|---|---|
| Chart must match an existing slide or brand palette | `design-system-from-notes` |
| Verified claim joins broader talk takeaways | `learning-capture` |
| Audience or core argument is still unclear | `intent-mirror` |
| Verified fact belongs in a decision log | Your project log or notes |

If nothing fits, work directly.
