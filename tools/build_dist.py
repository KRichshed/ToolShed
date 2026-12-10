#!/usr/bin/env python3
"""Build ToolShed plain-text skill variants (dist/plain/) and the static Workbench (site/index.html).

Usage:
  python3 tools/build_dist.py          # compile dist/plain/ and site/index.html
  python3 tools/build_dist.py --check  # exit 1 if generated outputs are missing or stale
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
from pathlib import Path
import re
import sys
from typing import Dict, List, Tuple

try:
    import yaml
except ImportError:
    sys.exit("PyYAML is needed: pip install pyyaml")

REPO = Path(__file__).resolve().parents[1]
SKILLS_DIR = REPO / "skills"
DIST_PLAIN_DIR = REPO / "dist" / "plain"
SITE_INDEX = REPO / "site" / "index.html"
REGISTRY_PATH = REPO / "tools" / "registry.yaml"
START_HERE_PATH = REPO / "prompts" / "start-here.md"

EMOJI_OR_SYMBOL_RE = re.compile(r"[\U0001F100-\U0001FAFF\u2600-\u27BF\uFE0F←→✓]")

SAMPLE_INPUTS = {
    "intent-mirror": (
        "okay so I need the onboarding guide updated before new starters arrive on the 3rd, "
        "half the links are dead, and honestly nobody owns the intranet anymore. maybe I should "
        "make a short video instead? also feed the cat tonight."
    ),
    "learning-capture": (
        "Talk: Design Tokens in Production (Maya Lin).\n"
        "Slide 4: Designers own semantics. Engineers own platforms. Teams saw a 40% drop in review time.\n"
        "My thought: We spend two days a month updating wiki pages nobody reads.\n"
        "Tasks: check token repo with Sam, tidy old wiki, ask Maya for slide 7 (blurry photo)."
    ),
    "claim-to-chart": (
        "A speaker on a panel said: '84% of website redesigns fail within six months.' "
        "Can you check where that number came from and make a chart if it holds up?"
    ),
    "design-system-from-notes": (
        "Here are three mood words for my community newsletter: warm paper, dark forest ink, "
        "bright marigold highlight. Keep text easy to read and show a sample card first."
    ),
    "start-here": "Hi, help me set up my first ToolShed skill.",
}

SKILL_LABELS = {
    "intent-mirror": {
        "title": "Intent mirror",
        "tag": "Sort a brain dump",
        "when": "You ramble. It has a go at what you meant, then waits.",
        "preview_icon": "🪞 What you want",
        "preview_plain": "What you want",
        "preview_sr_icon": "Heading level 3: mirror What you want",
        "preview_sr_plain": "Heading level 3: What you want",
    },
    "learning-capture": {
        "title": "Learning capture",
        "tag": "Organise event notes",
        "when": "When you have slide photos, notes, or a talk recording",
        "preview_icon": "🎯 Summary report",
        "preview_plain": "Summary report",
        "preview_sr_icon": "Heading level 3: bullseye Summary report",
        "preview_sr_plain": "Heading level 3: Summary report",
    },
    "claim-to-chart": {
        "title": "Claim to chart",
        "tag": "Check a stat first",
        "when": "When you heard a statistic and want proof before charting",
        "preview_icon": "🔍 Claim card",
        "preview_plain": "Claim card",
        "preview_sr_icon": "Heading level 3: magnifying glass Claim card",
        "preview_sr_plain": "Heading level 3: Claim card",
    },
    "design-system-from-notes": {
        "title": "Design system from notes",
        "tag": "Match colours and fonts",
        "when": "When you want new visuals to match one slide, photo, or mood",
        "preview_icon": "🎯 Design system",
        "preview_plain": "Design system",
        "preview_sr_icon": "Heading level 3: bullseye Design system",
        "preview_sr_plain": "Heading level 3: Design system",
    },
}


def load_registry() -> Dict:
    return yaml.safe_load(REGISTRY_PATH.read_text(encoding="utf-8")) or {}


def discover_skills() -> List[str]:
    return sorted(
        p.parent.name
        for p in SKILLS_DIR.glob("*/SKILL.md")
        if p.is_file()
    )


def compile_plain(skill_text: str, registry: Dict) -> str:
    """Compile a zero-emoji, plain-heading variant of SKILL.md."""
    out = skill_text

    for entry in registry.get("icon_lexicon", []):
        icon = entry["icon"]
        out = out.replace(f"{icon} ", "").replace(icon, "")

    for sym, rep in registry.get("plain_symbol_replacements", {}).items():
        out = out.replace(sym, rep)

    out = re.sub(
        r"^- \*\*Display:\*\* [^\n]+$",
        "- **Display:** Plain text headings only. Use zero emojis and zero Unicode arrow or tick symbols in prose (Mermaid ASCII syntax like --> is fine).",
        out,
        flags=re.MULTILINE,
    )

    out = re.sub(
        r" Heading icons are on for visual scanning; reply 'plain text' anytime to remove them\.",
        "",
        out,
    )

    leftover = EMOJI_OR_SYMBOL_RE.findall(out)
    if leftover:
        raise ValueError(f"Unstripped symbols remained in plain build: {sorted(set(leftover))}")
    return out


def build_manifest_hash(registry_bytes: bytes, payloads: Dict[str, dict], template_sig: str) -> str:
    h = hashlib.sha256()
    h.update(registry_bytes)
    h.update(template_sig.encode("utf-8"))
    for key in sorted(payloads):
        h.update(key.encode("utf-8"))
        h.update(json.dumps(payloads[key], sort_keys=True).encode("utf-8"))
    return h.hexdigest()[:16]


def render_workbench_html(payloads: Dict[str, dict], order: List[str], manifest_hash: str) -> str:
    data_json = json.dumps(payloads, ensure_ascii=False).replace("</", "<\\/")
    order_json = json.dumps(order, ensure_ascii=False)
    return f"""<!DOCTYPE html>
<html lang="en-AU">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light dark">
  <script>
    try {{
      var saved = localStorage.getItem("rs-color-scheme");
      if (saved === "light" || saved === "dark") {{
        document.querySelector('meta[name="color-scheme"]').content = saved;
      }}
    }} catch (e) {{}}
  </script>
  <meta name="theme-color" content="#f2ecde" media="(prefers-color-scheme: light)">
  <meta name="theme-color" content="#1c1d38" media="(prefers-color-scheme: dark)">
  <link rel="icon" href="./favicon.svg" type="image/svg+xml">
  <link rel="preload" href="./fonts/BricolageGrotesque-latin.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="./fonts/Bitter-latin.woff2" as="font" type="font/woff2" fetchpriority="low" crossorigin>
  <title>Skills · ToolShed · Kimberly Richards Evershed</title>
  <!-- toolshed-manifest-sha256: {manifest_hash} -->
  <style>
    @font-face {{
      font-family: "Bitter";
      src: url("./fonts/Bitter-latin.woff2") format("woff2");
      font-weight: 100 900;
      font-style: normal;
      font-display: swap;
    }}
    @font-face {{
      font-family: "Bitter";
      src: url("./fonts/Bitter-Italic-latin.woff2") format("woff2");
      font-weight: 100 900;
      font-style: italic;
      font-display: swap;
    }}
    @font-face {{
      font-family: "Bitter Fallback";
      src: local("Georgia");
      font-weight: 100 500;
      font-style: normal;
      size-adjust: 103%;
      ascent-override: 90.3%;
      descent-override: 25.3%;
      line-gap-override: 0%;
    }}
    @font-face {{
      font-family: "Bitter Fallback";
      src: local("Georgia Bold"), local("Georgia");
      font-weight: 600 900;
      font-style: normal;
      size-adjust: 90.1%;
      ascent-override: 103.2%;
      descent-override: 28.8%;
      line-gap-override: 0%;
    }}
    @font-face {{
      font-family: "Bricolage Grotesque";
      src: url("./fonts/BricolageGrotesque-latin.woff2") format("woff2");
      font-weight: 400 800;
      font-style: normal;
      font-display: swap;
    }}
    @font-face {{
      font-family: "Cedarville Cursive";
      src: url("./fonts/CedarvilleCursive-latin.woff2") format("woff2");
      font-weight: 400;
      font-style: normal;
      font-display: swap;
    }}
    @font-face {{
      font-family: "JetBrains Mono";
      src: url("./fonts/JetBrainsMono-latin.woff2") format("woff2");
      font-weight: 400;
      font-style: normal;
      font-display: swap;
    }}

    :root {{
      color-scheme: light dark;
      --oatmeal: #f2ecde;
      --paper: #fbf7ec;
      --indigo: #1c1d38;
      --pool: #52cfde;
      --lime: #d2ee63;
      --persimmon: #ff8f5e;
      --fog: #848499;
      --hand-light: #b83800;
      --quiet-light: #66667d;
      --quiet-dark: #9a9aae;
      --cmd-dark: #121329;

      --ground: var(--oatmeal);
      --ink: var(--indigo);
      --handwriting: var(--hand-light);
      --site-quiet-text: var(--quiet-light);
      --cmd-bg: var(--indigo);

      --font-sans: "Bricolage Grotesque", system-ui, -apple-system, sans-serif;
      --font-serif: "Bitter", "Bitter Fallback", Georgia, serif;
      --font-hand: "Cedarville Cursive", cursive;
      --font-mono: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;

      --space-1: 8px;
      --space-2: 16px;
      --space-3: 24px;
      --space-4: 48px;
      --site-ease: cubic-bezier(0.16, 1, 0.3, 1);
      --site-hover: 0.3s;

      --site-statement: 600 clamp(40px, 5.4vw, 76px) / 1.06 var(--font-serif);
      --site-statement-tracking: -0.02em;
      --site-title: 700 clamp(26px, 2.8vw, 38px) / 1.1 var(--font-serif);
      --site-title-tracking: -0.015em;
      --site-aside: italic 400 clamp(22px, 2.2vw, 30px) / 1.2 var(--font-serif);
      --site-dek: 400 clamp(18px, 1.45vw, 21px) / 1.5 var(--font-sans);
      --site-body: 400 clamp(17px, 1.35vw, 19px) / 1.5 var(--font-sans);
      --site-label: 600 14px / 1.2 var(--font-sans);
      --site-hand: 400 clamp(26px, 2.4vw, 34px) / 1 var(--font-hand);
      --site-machine: 400 14px / 1.55 var(--font-mono);
      --site-footer: 400 12px / 1.5 var(--font-sans);
    }}

    :root:has(> head > meta[name="color-scheme"][content="dark"]) {{
      color-scheme: dark;
    }}
    :root:has(> head > meta[name="color-scheme"][content="light"]) {{
      color-scheme: light;
    }}

    @media (prefers-color-scheme: dark) {{
      :root {{
        --ground: var(--indigo);
        --ink: var(--paper);
        --handwriting: var(--persimmon);
        --site-quiet-text: var(--quiet-dark);
        --cmd-bg: var(--cmd-dark);
      }}
    }}

    :root:has(> head > meta[name="color-scheme"][content="dark"]) {{
      --ground: var(--indigo);
      --ink: var(--paper);
      --handwriting: var(--persimmon);
      --site-quiet-text: var(--quiet-dark);
      --cmd-bg: var(--cmd-dark);
    }}
    :root:has(> head > meta[name="color-scheme"][content="light"]) {{
      --ground: var(--oatmeal);
      --ink: var(--indigo);
      --handwriting: var(--hand-light);
      --site-quiet-text: var(--quiet-light);
      --cmd-bg: var(--indigo);
    }}

    @supports (color: light-dark(white, black)) {{
      :root {{
        --ground: light-dark(var(--oatmeal), var(--indigo));
        --ink: light-dark(var(--indigo), var(--paper));
        --handwriting: light-dark(var(--hand-light), var(--persimmon));
        --site-quiet-text: light-dark(var(--quiet-light), var(--quiet-dark));
        --cmd-bg: light-dark(var(--indigo), var(--cmd-dark));
      }}
    }}

    *, *::before, *::after {{ box-sizing: border-box; }}

    html {{
      min-height: 100%;
      accent-color: var(--ink);
    }}

    body {{
      margin: 0;
      min-height: 100%;
      background: var(--ground);
      color: var(--ink);
      font: var(--site-body);
    }}

    .sr {{
      position: absolute;
      width: 1px;
      height: 1px;
      overflow: hidden;
      clip: rect(0 0 0 0);
      white-space: nowrap;
    }}

    .skip {{
      position: absolute;
      left: 16px;
      top: 0;
      z-index: 60;
      padding: 12px 16px;
      background: var(--ink);
      color: var(--ground);
      font-weight: 700;
      text-decoration: none;
      transform: translateY(-120%);
    }}
    .skip:focus {{ transform: none; }}

    :focus-visible {{
      outline: 3px solid var(--ink);
      outline-offset: 2px;
    }}

    .ev {{
      min-height: calc(100dvh - 98px);
      display: flex;
      flex-direction: column;
      padding: 20px clamp(16px, 5vw, 80px) 0;
    }}

    /* Masthead */
    .ev-head {{
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 4px 24px;
    }}
    .who {{
      display: flex;
      flex-direction: column;
    }}
    .kicker {{
      margin: 0;
      font: var(--site-label);
      letter-spacing: 0.12em;
      text-transform: uppercase;
    }}
    .who .kicker {{
      display: inline-flex;
      align-items: center;
      min-height: 44px;
      color: inherit;
      text-decoration: none;
    }}
    .who .kicker:hover {{
      text-decoration: underline;
      text-underline-offset: 0.25em;
    }}
    .role {{
      margin: -8px 0 0;
      font-size: 14px;
      line-height: 1.4;
    }}
    .ev-nav {{
      display: flex;
      flex-wrap: wrap;
      gap: 4px 12px;
      margin: 0 -8px;
    }}
    .ev-nav a {{
      display: inline-flex;
      align-items: center;
      min-height: 44px;
      padding: 0 8px;
      color: inherit;
      font-weight: 700;
      font-size: 16px;
      text-underline-offset: 0.25em;
    }}
    .ev-nav a:hover {{
      background: var(--lime);
      color: var(--indigo);
    }}
    .ev-nav a[aria-current="page"] {{
      background: var(--ink);
      color: var(--ground);
      text-decoration: none;
    }}

    /* Main container */
    .pg {{
      display: flex;
      flex-direction: column;
      width: 100%;
      max-width: 1080px;
      margin: 0 auto;
      outline: none;
    }}

    /* Hero */
    .hero {{
      display: grid;
      grid-template-columns: minmax(0, 1.25fr) minmax(0, 1fr);
      align-items: center;
      gap: 24px 56px;
      padding: clamp(32px, 6.5vh, 80px) 0 clamp(32px, 5.5vh, 64px);
    }}
    .hero-t {{
      display: flex;
      flex-direction: column;
      gap: 18px;
    }}
    .label {{
      margin: 0;
      font: var(--site-label);
      letter-spacing: 0.12em;
      text-transform: uppercase;
    }}
    .stmt {{
      margin: 0;
      max-width: 17ch;
      font: var(--site-statement);
      letter-spacing: var(--site-statement-tracking);
      text-wrap: balance;
    }}
    .dek {{
      margin: 0;
      max-width: 44ch;
      font: var(--site-dek);
      text-wrap: pretty;
    }}
    .hand-note {{
      margin: -4px 0 0;
      font: var(--site-hand);
      letter-spacing: -0.035em;
      color: var(--handwriting);
      transform: rotate(-3deg);
      transform-origin: 0 50%;
      width: fit-content;
    }}

    /* Venn nod (ME + AI circles) */
    .nod {{
      width: 100%;
      max-width: 420px;
      justify-self: end;
      user-select: none;
    }}
    .nod svg {{
      display: block;
      width: 100%;
      height: auto;
      overflow: visible;
    }}
    .nod .c-me, .nod .c-ai {{
      transition: transform var(--site-hover) var(--site-ease);
    }}
    .nod.is-leaning .c-me {{
      transform: translateX(18px);
    }}
    .nod.is-leaning .c-ai {{
      transform: translateX(-18px);
    }}

    /* Shelves separated by 1px ink rules */
    .shelf {{
      padding: clamp(28px, 4vw, 44px) 0;
      border-top: 1px solid var(--ink);
    }}
    .shelf-head {{
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 12px 24px;
      margin-bottom: 20px;
    }}

    /* Quiet underlined link/button (.tuck) */
    .tuck {{
      display: inline-flex;
      align-items: center;
      min-height: 44px;
      padding: 4px 2px;
      border: 0;
      background: none;
      color: var(--ink);
      font: 500 16px / 1.3 var(--font-sans);
      text-decoration: underline;
      text-decoration-thickness: 1.5px;
      text-underline-offset: 4px;
      cursor: pointer;
    }}
    .tuck:hover {{
      background: var(--pool);
      color: var(--indigo);
    }}
    .tuck:focus-visible {{
      outline: 3px solid var(--ink);
      outline-offset: 4px;
    }}

    /* E13 Reading style choice pills (ink on ground when chosen, never pool alone) */
    .choice-group {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(min(100%, 260px), 1fr));
      gap: 12px;
      margin-bottom: 20px;
    }}
    .choice-pill {{
      display: flex;
      flex-direction: column;
      align-items: flex-start;
      gap: 4px;
      min-height: 44px;
      padding: 14px 18px;
      border: 2px solid var(--ink);
      border-radius: 0;
      background: var(--ground);
      color: var(--ink);
      font-family: var(--font-sans);
      text-align: left;
      cursor: pointer;
      transition: background-color 0.15s var(--site-ease), color 0.15s var(--site-ease);
    }}
    .choice-pill:hover {{
      background: var(--lime);
      color: var(--indigo);
    }}
    .choice-pill[aria-pressed="true"] {{
      background: var(--ink);
      color: var(--ground);
    }}
    .choice-pill strong {{
      font-size: 18px;
      font-weight: 700;
      line-height: 1.2;
    }}
    .choice-pill span {{
      font-size: 15px;
      line-height: 1.4;
    }}

    /* Ruled preview strip */
    .preview-strip {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(min(100%, 240px), 1fr));
      gap: 16px 32px;
      padding: 16px 0 4px;
      border-top: 1px solid color-mix(in srgb, var(--ink) 30%, transparent);
    }}
    .preview-label {{
      font: var(--site-label);
      font-size: 12px;
      letter-spacing: 0.12em;
      text-transform: uppercase;
      margin-bottom: 6px;
    }}
    .preview-sample {{
      margin: 0;
      font-family: var(--font-serif);
      font-weight: 700;
      font-size: 20px;
      line-height: 1.25;
    }}
    .preview-spoken {{
      margin: 0;
      font-size: 17px;
      line-height: 1.4;
    }}

    /* Ruled index rows (no cards, no dots, no box shadows) */
    .index {{
      list-style: none;
      margin: 20px 0 0;
      padding: 0;
      border-top: 1px solid var(--ink);
    }}
    .index > li {{
      border-bottom: 1px solid var(--ink);
    }}
    .index > li:last-child {{
      border-bottom: 0;
    }}
    .row-pick {{
      display: grid;
      grid-template-columns: minmax(0, 1fr) minmax(0, 1.15fr);
      gap: 10px 48px;
      align-items: baseline;
      width: 100%;
      padding: 24px 0 26px;
      border: 0;
      background: transparent;
      color: inherit;
      font: inherit;
      text-align: left;
      cursor: pointer;
    }}
    .row-title {{
      display: inline;
      font: var(--site-title);
      letter-spacing: var(--site-title-tracking);
      background: linear-gradient(currentColor, currentColor) 0 100% / 0 2px no-repeat;
      transition: background-size var(--site-hover) var(--site-ease);
    }}
    .row-pick:hover .row-title,
    .row-pick:focus-visible .row-title,
    .row-pick[aria-pressed="true"] .row-title {{
      background-size: 100% 2px;
    }}
    .row-arrow {{
      display: inline-block;
      margin-left: 0.25em;
      font-family: var(--font-sans);
      font-size: 0.65em;
      font-weight: 700;
      vertical-align: 0.12em;
      transition: translate var(--site-hover) var(--site-ease);
    }}
    .row-pick:hover .row-arrow,
    .row-pick:focus-visible .row-arrow {{
      translate: 4px 0;
    }}
    .row-meta {{
      display: flex;
      flex-direction: column;
      gap: 6px;
    }}
    .row-kicker {{
      display: inline-flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 10px;
      font: var(--site-label);
      font-size: 12px;
      letter-spacing: 0.1em;
      text-transform: uppercase;
    }}
    .row-chosen {{
      display: none;
      padding: 2px 7px;
      background: var(--ink);
      color: var(--ground);
      font-weight: 700;
    }}
    .row-pick[aria-pressed="true"] .row-chosen {{
      display: inline-block;
    }}
    .row-desc {{
      font: var(--site-body);
      text-wrap: pretty;
    }}

    /* Output section */
    .selected-title {{
      margin: 14px 0 8px;
      font: var(--site-title);
      letter-spacing: var(--site-title-tracking);
    }}
    .selected-summary {{
      margin: 0 0 22px;
      max-width: 58ch;
      font: var(--site-dek);
      text-wrap: pretty;
    }}

    /* KRichshed v2 buttons: pool offset shadow belongs to primary buttons only */
    .btns {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 16px 20px;
      margin: 0 0 12px;
      padding-right: 8px;
    }}
    .kr-btn {{
      display: inline-flex;
      align-items: center;
      gap: 8px;
      min-height: 48px;
      max-width: calc(100% - 8px);
      padding: 12px 20px;
      border: 2px solid var(--ink);
      border-radius: 0;
      background: var(--ground);
      color: var(--ink);
      font: 700 17px / 1.2 var(--font-sans);
      letter-spacing: 0.02em;
      text-decoration: none;
      cursor: pointer;
      box-shadow: 8px 8px 0 var(--pool);
      transition: transform 0.12s ease-out, box-shadow 0.12s ease-out;
    }}
    .kr-btn:hover {{
      transform: translate(2px, 2px);
      box-shadow: 6px 6px 0 var(--pool);
    }}
    .kr-btn:active {{
      transform: translate(8px, 8px);
      box-shadow: 0 0 0 var(--pool);
    }}
    .kr-btn--quiet {{
      box-shadow: 8px 8px 0 var(--fog);
    }}
    .kr-btn--quiet:hover {{
      box-shadow: 6px 6px 0 var(--fog);
    }}
    .kr-btn--quiet:active {{
      box-shadow: 0 0 0 var(--fog);
    }}
    .kr-btn:focus-visible {{
      outline: 3px solid var(--ink);
      outline-offset: 4px;
    }}

    .status-note {{
      min-height: 28px;
      margin: 8px 0 14px;
      font: 700 15px / 1.4 var(--font-sans);
    }}
    .status-note.is-err {{
      display: inline-block;
      padding: 6px 10px;
      background: var(--persimmon);
      color: var(--indigo);
    }}

    .field-label {{
      display: block;
      margin-bottom: 8px;
      font-weight: 700;
      font-size: 16px;
    }}
    .machine-box {{
      width: 100%;
      max-width: 100%;
      min-height: 220px;
      padding: 14px 16px;
      border: 2px solid var(--ink);
      border-radius: 0;
      background: var(--ground);
      color: var(--ink);
      font: var(--site-machine);
      resize: vertical;
    }}

    .cli-box {{
      margin-top: 24px;
      padding-top: 16px;
      border-top: 1px solid color-mix(in srgb, var(--ink) 30%, transparent);
    }}
    .cli-box summary {{
      cursor: pointer;
      font-weight: 700;
      font-size: 17px;
      padding: 8px 0;
    }}
    .cli-row {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 12px 16px;
      margin: 14px 0;
    }}
    .cli-row label {{
      font-weight: 700;
    }}
    .cli-row select {{
      min-height: 48px;
      max-width: 100%;
      padding: 10px 12px;
      border: 2px solid var(--ink);
      border-radius: 0;
      background: var(--ground);
      color: var(--ink);
      font: 400 16px / 1.3 var(--font-sans);
    }}
    code.cmd {{
      display: block;
      max-width: 100%;
      padding: 14px 16px;
      border: 2px solid var(--ink);
      background: var(--cmd-bg);
      color: var(--paper);
      font: var(--site-machine);
      overflow-x: auto;
      white-space: pre-wrap;
      word-break: normal;
      overflow-wrap: break-word;
    }}
    code.cmd .tok {{
      display: inline-block;
      white-space: nowrap;
      max-width: 100%;
      overflow-wrap: break-word;
    }}

    /* Closing aside */
    .aside {{
      margin: 44px 0 0;
      max-width: 32ch;
      font: var(--site-aside);
      text-wrap: pretty;
    }}

    /* Elsewhere row */
    .else {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 4px 24px;
      width: 100%;
      max-width: 1080px;
      margin: 72px auto 0;
      padding-top: 16px;
      border-top: 1px solid currentColor;
    }}
    .else .kicker {{
      margin: 0;
    }}
    .else ul {{
      display: flex;
      flex-wrap: wrap;
      gap: 0 24px;
      margin: 0;
      padding: 0;
      list-style: none;
    }}
    .else a {{
      display: inline-flex;
      align-items: center;
      min-height: 44px;
      color: inherit;
      font-weight: 700;
      font-size: 16px;
      text-underline-offset: 0.25em;
    }}
    .else a:hover {{
      background: var(--lime);
      color: var(--indigo);
    }}
    .go-out {{
      display: inline-block;
      margin-left: 0.2em;
      font-size: 0.7em;
      vertical-align: 0.35em;
    }}

    /* Acknowledgement of Country footer */
    .ack {{
      display: flex;
      flex-wrap: wrap;
      justify-content: center;
      align-items: baseline;
      gap: 2px 12px;
      margin: 40px 0 0;
      padding: 40px 16px 20px;
      text-align: center;
    }}
    .ack .kicker {{
      color: var(--site-quiet-text);
      font-size: 12px;
    }}
    .ack-t {{
      margin: 0;
      font: var(--site-footer);
      color: var(--site-quiet-text);
      text-wrap: balance;
    }}

    @media (max-width: 760px) {{
      .hero {{
        grid-template-columns: 1fr;
        gap: 20px;
      }}
      .nod {{
        order: -1;
        max-width: 240px;
        justify-self: start;
      }}
    }}

    @media (max-width: 700px) {{
      .row-pick {{
        grid-template-columns: 1fr;
        gap: 8px;
      }}
    }}

    @media (prefers-reduced-motion: reduce) {{
      .nod .c-me, .nod .c-ai, .choice-pill, .row-title, .row-arrow, .kr-btn {{
        transition: none;
      }}
      .nod.is-leaning .c-me, .nod.is-leaning .c-ai, .row-pick:hover .row-arrow, .row-pick:focus-visible .row-arrow {{
        transform: none;
        translate: none;
      }}
    }}
  </style>
</head>
<body>
  <a class="skip" href="#content">Skip to the page</a>
  <div class="ev">
    <header class="ev-head">
      <div class="who">
        <a class="kicker" href="https://richshed.com/?done">Kimberly Richards Evershed</a>
        <p class="role">Operations and ways of working. Getting things done.</p>
      </div>
      <nav class="ev-nav" aria-label="Main">
        <a href="https://richshed.com/stuff/" aria-current="page">Making</a>
        <a href="https://richshed.com/work/">Work</a>
        <a href="https://richshed.com/about/">About</a>
        <a href="https://richshed.com/contact/">Say hello</a>
      </nav>
    </header>

    <main class="pg" id="content" tabindex="-1">
      <section class="hero">
        <div class="hero-t">
          <h1 class="label">Skills</h1>
          <p class="stmt">Plain-English skills for any AI tool.</p>
          <p class="dek">You ramble. It has a go at what you meant, then waits for your OK. Copy one straight into Claude, ChatGPT, Google Gemini, or a coding tool.</p>
          <p class="hand-note" aria-hidden="true">no account needed</p>
        </div>
        <div class="nod" id="nod" aria-hidden="true">
          <svg viewBox="0 0 440 240" width="440" height="240" aria-hidden="true">
            <g class="c-me">
              <circle cx="152" cy="120" r="96" fill="#52cfde" fill-opacity="0.92" stroke="var(--ink)" stroke-width="2.5" />
              <text x="128" y="127" text-anchor="middle" font-family="Bricolage Grotesque, system-ui, sans-serif" font-size="22" font-weight="800" fill="#1c1d38">ME</text>
            </g>
            <g class="c-ai">
              <circle cx="288" cy="120" r="96" fill="#ff8f5e" fill-opacity="0.86" stroke="var(--ink)" stroke-width="2.5" />
              <text x="312" y="127" text-anchor="middle" font-family="Bricolage Grotesque, system-ui, sans-serif" font-size="22" font-weight="800" fill="#1c1d38">AI</text>
            </g>
          </svg>
        </div>
      </section>

      <section class="shelf" aria-labelledby="style-h">
        <div class="shelf-head">
          <h2 class="label" id="style-h">Reading style</h2>
          <button type="button" class="tuck" id="theme-toggle">Show dark</button>
        </div>
        <div class="choice-group">
          <button type="button" class="choice-pill" id="mode-icons" aria-pressed="true">
            <strong>Visual icons</strong>
            <span>One small icon per heading helps some brains scan fast.</span>
          </button>
          <button type="button" class="choice-pill" id="mode-plain" aria-pressed="false">
            <strong>Plain text headings</strong>
            <span>Zero emojis and zero arrow symbols. Built for screen readers.</span>
          </button>
        </div>
        <div class="preview-strip" aria-live="polite">
          <div>
            <div class="preview-label">On screen</div>
            <p class="preview-sample" id="preview-visual"></p>
          </div>
          <div>
            <div class="preview-label">Screen reader reads</div>
            <p class="preview-spoken" id="preview-spoken"></p>
          </div>
        </div>
      </section>

      <section class="shelf" aria-labelledby="pick-h">
        <h2 class="label" id="pick-h">Pick one</h2>
        <ul class="index" id="skill-grid" role="list"></ul>
      </section>

      <section class="shelf" aria-labelledby="copy-h">
        <h2 class="label" id="copy-h">Copy or download</h2>
        <h3 class="selected-title" id="selected-name">Intent mirror</h3>
        <p class="selected-summary" id="selected-summary"></p>
        <div class="btns">
          <button type="button" class="kr-btn" id="copy-skill-btn">Copy skill instructions</button>
          <a class="kr-btn kr-btn--quiet" id="download-zip-link" href="#">Download .zip for Claude / ChatGPT</a>
        </div>
        <p><button type="button" class="tuck" id="copy-sample-btn">Copy a sample messy input to test with</button></p>
        <p class="status-note" id="copy-status" role="status" aria-live="polite"></p>

        <label class="field-label" for="skill-source">Ready to paste</label>
        <textarea id="skill-source" class="machine-box" readonly spellcheck="false"></textarea>

        <details class="cli-box">
          <summary>Using a coding tool? (Claude Code, Codex, Antigravity, Gemini CLI, Cursor, OpenCode)</summary>
          <div class="cli-row">
            <label for="cli-tool">Tool</label>
            <select id="cli-tool">
              <option value="claude">Claude Code (.claude/skills)</option>
              <option value="agents">Universal / Codex / Antigravity (.agents/skills)</option>
              <option value="gemini">Gemini CLI (.gemini/skills)</option>
              <option value="cursor">Cursor (.cursor/skills)</option>
              <option value="opencode">OpenCode (.opencode/skills)</option>
              <option value="all">All common folders (.claude + .agents)</option>
            </select>
            <button type="button" class="kr-btn kr-btn--quiet" id="copy-cli-btn">Copy command</button>
          </div>
          <code class="cmd" id="cli-cmd"></code>
        </details>
      </section>

      <p class="aside">Plain English. Honest limits. Your hands stay on the wheel.</p>
    </main>

    <nav class="else" aria-labelledby="else-h">
      <h2 class="kicker" id="else-h">Elsewhere</h2>
      <ul role="list">
        <li>
          <a href="https://www.linkedin.com/in/krichshed" target="_blank" rel="noopener noreferrer">LinkedIn<span class="go-out" aria-hidden="true">↗</span><span class="sr"> (opens in a new tab)</span></a>
        </li>
        <li>
          <a href="https://github.com/KRichshed/ToolShed" target="_blank" rel="noopener noreferrer">ToolShed on GitHub<span class="go-out" aria-hidden="true">↗</span><span class="sr"> (opens in a new tab)</span></a>
        </li>
        <li>
          <a href="https://krichshed.substack.com/" target="_blank" rel="noopener noreferrer">The Log on Substack<span class="go-out" aria-hidden="true">↗</span><span class="sr"> (opens in a new tab)</span></a>
        </li>
        <li>
          <a href="https://www.instagram.com/krichshed/" target="_blank" rel="noopener noreferrer">Instagram<span class="go-out" aria-hidden="true">↗</span><span class="sr"> (opens in a new tab)</span></a>
        </li>
      </ul>
    </nav>
  </div>

  <footer class="ack" aria-labelledby="ack-h">
    <h2 class="kicker" id="ack-h">Acknowledgement of Country</h2>
    <p class="ack-t">
      I make this site on Gadigal Country, of the Eora Nation. I pay my respects to Elders past
      and present, and to all Aboriginal and Torres Strait Islander people who visit.
    </p>
  </footer>

  <script>
    (function () {{
      var PAYLOADS = {data_json};
      var order = {order_json};
      var state = {{ mode: "icons", slug: "intent-mirror", tool: "claude" }};

      var grid = document.getElementById("skill-grid");
      var nod = document.getElementById("nod");
      var btnIcons = document.getElementById("mode-icons");
      var btnPlain = document.getElementById("mode-plain");
      var themeToggle = document.getElementById("theme-toggle");
      var colorMeta = document.querySelector('meta[name="color-scheme"]');
      var schemeQuery = window.matchMedia ? window.matchMedia("(prefers-color-scheme: dark)") : null;
      var previewVisual = document.getElementById("preview-visual");
      var previewSpoken = document.getElementById("preview-spoken");
      var selectedName = document.getElementById("selected-name");
      var selectedSummary = document.getElementById("selected-summary");
      var sourceBox = document.getElementById("skill-source");
      var zipLink = document.getElementById("download-zip-link");
      var copyStatus = document.getElementById("copy-status");
      var cliSelect = document.getElementById("cli-tool");
      var cliCmd = document.getElementById("cli-cmd");

      function getStoredScheme() {{
        try {{
          var v = localStorage.getItem("rs-color-scheme");
          return v === "light" || v === "dark" ? v : null;
        }} catch (e) {{
          return null;
        }}
      }}

      function isRenderedDark() {{
        var stored = getStoredScheme();
        if (stored) return stored === "dark";
        return Boolean(schemeQuery && schemeQuery.matches);
      }}

      function syncThemeUI() {{
        var stored = getStoredScheme();
        colorMeta.content = stored || "light dark";
        themeToggle.textContent = isRenderedDark() ? "Show light" : "Show dark";
      }}

      themeToggle.addEventListener("click", function () {{
        var target = isRenderedDark() ? "light" : "dark";
        var sysDark = Boolean(schemeQuery && schemeQuery.matches);
        var sysScheme = sysDark ? "dark" : "light";
        try {{
          if (target === sysScheme) {{
            localStorage.removeItem("rs-color-scheme");
          }} else {{
            localStorage.setItem("rs-color-scheme", target);
          }}
        }} catch (e) {{}}
        colorMeta.content = target === sysScheme ? "light dark" : target;
        themeToggle.textContent = isRenderedDark() ? "Show light" : "Show dark";
      }});

      if (schemeQuery && schemeQuery.addEventListener) {{
        schemeQuery.addEventListener("change", syncThemeUI);
      }}
      window.addEventListener("storage", function (ev) {{
        if (ev.key === "rs-color-scheme") syncThemeUI();
      }});

      function setLeaning(active) {{
        if (!nod) return;
        nod.classList.toggle("is-leaning", active);
      }}

      function renderRows() {{
        grid.innerHTML = "";
        order.forEach(function (slug) {{
          var item = PAYLOADS[slug];
          var li = document.createElement("li");
          var btn = document.createElement("button");
          btn.type = "button";
          btn.className = "row-pick";
          btn.setAttribute("aria-pressed", String(state.slug === slug));

          var left = document.createElement("span");
          var titleSpan = document.createElement("span");
          titleSpan.className = "row-title";
          titleSpan.textContent = item.title;
          left.appendChild(titleSpan);
          var arrowSpan = document.createElement("span");
          arrowSpan.className = "row-arrow";
          arrowSpan.setAttribute("aria-hidden", "true");
          arrowSpan.textContent = "→";
          left.appendChild(arrowSpan);

          var right = document.createElement("span");
          right.className = "row-meta";
          var kicker = document.createElement("span");
          kicker.className = "row-kicker";
          var tagText = document.createElement("span");
          tagText.textContent = item.tag;
          kicker.appendChild(tagText);
          var chosen = document.createElement("span");
          chosen.className = "row-chosen";
          chosen.textContent = "Selected";
          kicker.appendChild(chosen);

          var desc = document.createElement("span");
          desc.className = "row-desc";
          desc.textContent = item.when;
          right.appendChild(kicker);
          right.appendChild(desc);

          btn.appendChild(left);
          btn.appendChild(right);

          btn.addEventListener("click", function () {{
            state.slug = slug;
            copyStatus.classList.remove("is-err");
            copyStatus.textContent = "";
            render();
          }});
          btn.addEventListener("pointerenter", function () {{ setLeaning(true); }});
          btn.addEventListener("pointerleave", function () {{ setLeaning(false); }});
          btn.addEventListener("focus", function () {{ setLeaning(true); }});
          btn.addEventListener("blur", function () {{ setLeaning(false); }});

          li.appendChild(btn);
          grid.appendChild(li);
        }});
      }}

      function copyText(text, label) {{
        copyStatus.classList.remove("is-err");
        if (navigator.clipboard && window.isSecureContext) {{
          navigator.clipboard.writeText(text).then(function () {{
            copyStatus.textContent = "Copied " + label + ".";
          }}, function () {{
            fallbackCopy(text, label);
          }});
        }} else {{
          fallbackCopy(text, label);
        }}
      }}

      function fallbackCopy(text, label) {{
        var prev = sourceBox.value;
        sourceBox.value = text;
        sourceBox.focus();
        sourceBox.select();
        try {{
          document.execCommand("copy");
          copyStatus.textContent = "Copied " + label + ".";
        }} catch (e) {{
          copyStatus.classList.add("is-err");
          copyStatus.textContent = "Select the text in the box below and press Ctrl+C or Cmd+C.";
        }}
        if (prev !== text) {{
          setTimeout(function () {{
            render();
          }}, 1200);
        }}
      }}

      function render() {{
        btnIcons.setAttribute("aria-pressed", String(state.mode === "icons"));
        btnPlain.setAttribute("aria-pressed", String(state.mode === "plain"));
        renderRows();

        var item = PAYLOADS[state.slug];
        var isPlain = state.mode === "plain";
        var sampleKey = state.slug === "start-here" ? "intent-mirror" : state.slug;
        var sampleMeta = PAYLOADS[sampleKey];

        previewVisual.textContent = isPlain ? sampleMeta.preview_plain : sampleMeta.preview_icon;
        previewSpoken.textContent = isPlain ? sampleMeta.preview_sr_plain : sampleMeta.preview_sr_icon;

        selectedName.textContent = item.title;
        selectedSummary.textContent = item.summary;
        sourceBox.value = isPlain ? item.plain : item.icons;

        if (item.is_prompt) {{
          zipLink.style.display = "none";
        }} else {{
          zipLink.style.display = "inline-flex";
          var suffix = isPlain ? "-plain.zip" : "-icons.zip";
          zipLink.href = "https://github.com/KRichshed/ToolShed/releases/latest/download/" + state.slug + suffix;
          zipLink.textContent = isPlain ? "Download plain .zip for Claude / ChatGPT" : "Download .zip for Claude / ChatGPT";
        }}

        var parts = ["bash", "./skills/install-skills.sh"];
        if (state.tool !== "claude") parts.push("--tool " + state.tool);
        if (isPlain) parts.push("--plain");
        if (!item.is_prompt) parts.push("--skill " + state.slug);
        cliCmd.textContent = "";
        parts.forEach(function (part, idx) {{
          if (idx > 0) cliCmd.appendChild(document.createTextNode(" "));
          var span = document.createElement("span");
          span.className = "tok";
          span.textContent = part;
          cliCmd.appendChild(span);
        }});
      }}

      btnIcons.addEventListener("click", function () {{
        state.mode = "icons";
        copyStatus.classList.remove("is-err");
        copyStatus.textContent = "";
        render();
      }});
      btnPlain.addEventListener("click", function () {{
        state.mode = "plain";
        copyStatus.classList.remove("is-err");
        copyStatus.textContent = "";
        render();
      }});
      cliSelect.addEventListener("change", function () {{
        state.tool = cliSelect.value;
        render();
      }});
      document.getElementById("copy-skill-btn").addEventListener("click", function () {{
        var item = PAYLOADS[state.slug];
        copyText(state.mode === "plain" ? item.plain : item.icons, item.title + " (" + state.mode + ")");
      }});
      document.getElementById("copy-sample-btn").addEventListener("click", function () {{
        var item = PAYLOADS[state.slug];
        copyText(item.sample, "sample input for " + item.title);
      }});
      document.getElementById("copy-cli-btn").addEventListener("click", function () {{
        copyText(cliCmd.textContent, "terminal install command");
      }});

      syncThemeUI();
      render();
    }})();
  </script>
</body>
</html>
"""


def build_targets() -> Tuple[Dict[Path, str], str]:
    """Compute all generated file contents in memory without mutating disk."""
    registry_bytes = REGISTRY_PATH.read_bytes()
    registry = yaml.safe_load(registry_bytes.decode("utf-8")) or {}
    skills = discover_skills()
    reg_skills = registry.get("skills", {})

    outputs: Dict[Path, str] = {}
    payloads: Dict[str, dict] = {}

    for slug in skills:
        skill_path = SKILLS_DIR / slug / "SKILL.md"
        raw_text = skill_path.read_text(encoding="utf-8")
        plain_text = compile_plain(raw_text, registry)
        outputs[DIST_PLAIN_DIR / slug / "SKILL.md"] = plain_text

        meta = SKILL_LABELS.get(slug, {
            "title": slug.replace("-", " ").title(),
            "tag": "Skill",
            "when": reg_skills.get(slug, {}).get("summary", ""),
            "preview_icon": "Heading",
            "preview_plain": "Heading",
            "preview_sr_icon": "Heading level 3",
            "preview_sr_plain": "Heading level 3",
        })
        payloads[slug] = {
            "title": meta["title"],
            "tag": meta["tag"],
            "when": meta["when"],
            "summary": reg_skills.get(slug, {}).get("summary", ""),
            "preview_icon": meta["preview_icon"],
            "preview_plain": meta["preview_plain"],
            "preview_sr_icon": meta["preview_sr_icon"],
            "preview_sr_plain": meta["preview_sr_plain"],
            "icons": raw_text,
            "plain": plain_text,
            "sample": SAMPLE_INPUTS.get(slug, ""),
            "is_prompt": False,
        }

    start_here_text = START_HERE_PATH.read_text(encoding="utf-8") if START_HERE_PATH.is_file() else ""
    payloads["start-here"] = {
        "title": "Not sure? Setup helper",
        "tag": "Start here prompt",
        "when": "Answers 3 quick questions and points you to your first skill",
        "summary": "Paste this prompt into any AI chat tool if you want help choosing icons vs plain text and your best first skill.",
        "preview_icon": "Question 1 of 3",
        "preview_plain": "Question 1 of 3",
        "preview_sr_icon": "Question 1 of 3",
        "preview_sr_plain": "Question 1 of 3",
        "icons": start_here_text,
        "plain": start_here_text,
        "sample": SAMPLE_INPUTS["start-here"],
        "is_prompt": True,
    }

    preferred_order = ["intent-mirror", "learning-capture", "claim-to-chart", "design-system-from-notes"]
    order = [s for s in preferred_order if s in payloads] + [s for s in skills if s not in preferred_order] + ["start-here"]

    plain_lines = [
        "# Plain-text skills.",
        "",
        "Zero emojis and zero arrow symbols. Built for screen readers and plain-text tools.",
        "",
        "Open a skill folder below and pick `SKILL.md`. Click **Copy raw file**, or copy from the [ToolShed Workbench](https://krichshed.github.io/ToolShed/).",
        "",
        "| Skill | File | What it does |",
        "|---|---|---|",
    ]
    for slug in [s for s in order if s != "start-here"]:
        summary = reg_skills.get(slug, {}).get("summary", "")
        plain_lines.append(f"| {slug} | [`SKILL.md`]({slug}/SKILL.md) | {summary} |")
    plain_lines.append("")
    outputs[DIST_PLAIN_DIR / "README.md"] = "\n".join(plain_lines)

    template_sig = Path(__file__).read_text(encoding="utf-8")
    manifest_hash = build_manifest_hash(registry_bytes, payloads, template_sig)
    outputs[SITE_INDEX] = render_workbench_html(payloads, order, manifest_hash)
    return outputs, manifest_hash


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify dist/plain/ and site/index.html are up to date")
    args = parser.parse_args()

    outputs, manifest_hash = build_targets()
    stale: List[str] = []

    for path, expected in outputs.items():
        if args.check:
            if not path.is_file():
                stale.append(f"missing generated file: {path.relative_to(REPO)}")
            elif path.read_text(encoding="utf-8") != expected:
                stale.append(f"stale generated file: {path.relative_to(REPO)}")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(expected, encoding="utf-8")

    if args.check:
        if stale:
            for item in stale:
                print(f"error: {item}", file=sys.stderr)
            print("Run: python3 tools/build_dist.py", file=sys.stderr)
            sys.exit(1)
        print(f"dist/plain/ and site/index.html up to date (manifest {manifest_hash}).")
    else:
        print(f"Built {len(outputs)} files (manifest {manifest_hash}).")


if __name__ == "__main__":
    main()
