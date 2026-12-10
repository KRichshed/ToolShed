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
        "when": "When your thoughts are messy or you feel stuck",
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
  <title>ToolShed Workbench | Plain-English AI Skills</title>
  <!-- toolshed-manifest-sha256: {manifest_hash} -->
  <style>
    :root {{
      --paper: #FBF7EC;
      --surface: #FFFFFF;
      --ink: #1C1D38;
      --pool: #52CFDE;
      --lime: #D2EE63;
      --berry: #9E0147;
      --persimmon: #FF8F5E;
      --border: #1C1D38;
      --shadow: #848499;
      --font-sans: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      --font-mono: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background: var(--paper);
      color: var(--ink);
      font-family: var(--font-sans);
      font-size: 18px;
      line-height: 1.55;
    }}
    .skip-link {{
      position: absolute;
      left: -9999px;
      top: 0;
      background: var(--ink);
      color: var(--paper);
      padding: 12px 16px;
      font-weight: 700;
      z-index: 100;
    }}
    .skip-link:focus {{ left: 12px; top: 12px; }}
    .wrap {{
      max-width: 960px;
      margin: 0 auto;
      padding: 32px 20px 64px;
    }}
    header {{
      border-bottom: 3px solid var(--border);
      padding-bottom: 24px;
      margin-bottom: 32px;
    }}
    .eyebrow {{
      display: inline-block;
      background: var(--lime);
      color: var(--ink);
      border: 2px solid var(--border);
      padding: 4px 10px;
      font-family: var(--font-mono);
      font-size: 14px;
      font-weight: 700;
      margin-bottom: 12px;
    }}
    h1 {{
      font-size: clamp(2rem, 5vw, 3rem);
      line-height: 1.1;
      margin: 0 0 12px;
      letter-spacing: -0.02em;
    }}
    h2 {{
      font-size: 1.45rem;
      margin: 0 0 14px;
    }}
    h3 {{
      font-size: 1.15rem;
      margin: 0 0 8px;
    }}
    p {{ max-width: 65ch; margin: 0 0 16px; }}
    a {{ color: var(--ink); font-weight: 700; text-underline-offset: 3px; }}
    a:focus-visible, button:focus-visible, select:focus-visible, textarea:focus-visible {{
      outline: 3px solid var(--berry);
      outline-offset: 3px;
    }}
    .step-box {{
      background: var(--surface);
      border: 2px solid var(--border);
      box-shadow: 8px 8px 0 var(--shadow);
      padding: 24px;
      margin-bottom: 28px;
    }}
    .mode-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
      gap: 14px;
      margin-bottom: 18px;
    }}
    .choice-btn {{
      text-align: left;
      background: var(--paper);
      color: var(--ink);
      border: 2px solid var(--border);
      padding: 16px;
      font-family: inherit;
      font-size: 16px;
      cursor: pointer;
    }}
    .choice-btn[aria-pressed="true"] {{
      background: var(--pool);
      box-shadow: 4px 4px 0 var(--ink);
      font-weight: 600;
    }}
    .choice-btn strong {{ display: block; font-size: 18px; margin-bottom: 4px; }}
    .preview-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
      gap: 14px;
      background: var(--paper);
      border: 2px solid var(--border);
      padding: 14px;
    }}
    .preview-label {{
      font-family: var(--font-mono);
      font-size: 13px;
      font-weight: 700;
      text-transform: uppercase;
      margin-bottom: 6px;
    }}
    .preview-sample {{
      font-size: 19px;
      font-weight: 700;
      margin: 0;
    }}
    .skill-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
      gap: 14px;
    }}
    .skill-card {{
      text-align: left;
      background: var(--paper);
      color: var(--ink);
      border: 2px solid var(--border);
      padding: 16px;
      font-family: inherit;
      font-size: 15px;
      cursor: pointer;
    }}
    .skill-card[aria-pressed="true"] {{
      background: var(--lime);
      box-shadow: 5px 5px 0 var(--ink);
    }}
    .skill-tag {{
      display: inline-block;
      font-family: var(--font-mono);
      font-size: 12px;
      font-weight: 700;
      border: 1.5px solid var(--border);
      background: var(--surface);
      padding: 2px 7px;
      margin-bottom: 8px;
    }}
    .skill-card strong {{ display: block; font-size: 18px; margin-bottom: 6px; }}
    .actions {{
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      margin: 18px 0 12px;
    }}
    .btn {{
      display: inline-flex;
      align-items: center;
      gap: 8px;
      background: var(--surface);
      color: var(--ink);
      border: 2px solid var(--border);
      padding: 12px 18px;
      font-family: inherit;
      font-size: 16px;
      font-weight: 700;
      text-decoration: none;
      cursor: pointer;
    }}
    .btn-primary {{
      background: var(--lime);
      box-shadow: 4px 4px 0 var(--ink);
    }}
    .btn-secondary {{
      background: var(--pool);
      box-shadow: 4px 4px 0 var(--ink);
    }}
    .status-note {{
      min-height: 28px;
      font-family: var(--font-mono);
      font-size: 14px;
      font-weight: 700;
      color: var(--ink);
      margin-bottom: 12px;
    }}
    .alert-note {{
      background: var(--berry);
      color: var(--paper);
      padding: 8px 12px;
      font-size: 15px;
      font-weight: 600;
      display: inline-block;
      margin-bottom: 12px;
    }}
    textarea {{
      width: 100%;
      min-height: 210px;
      font-family: var(--font-mono);
      font-size: 13px;
      line-height: 1.45;
      background: var(--paper);
      color: var(--ink);
      border: 2px solid var(--border);
      padding: 12px;
    }}
    details {{
      margin-top: 16px;
      border-top: 2px solid var(--border);
      padding-top: 14px;
    }}
    summary {{ cursor: pointer; font-weight: 700; }}
    .cli-row {{
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      align-items: center;
      margin: 12px 0;
    }}
    select {{
      font-family: inherit;
      font-size: 15px;
      padding: 8px 10px;
      border: 2px solid var(--border);
      background: var(--paper);
      color: var(--ink);
    }}
    code.cmd {{
      display: block;
      background: var(--ink);
      color: var(--paper);
      font-family: var(--font-mono);
      font-size: 14px;
      padding: 12px;
      overflow-x: auto;
    }}
    footer {{
      border-top: 2px solid var(--border);
      padding-top: 20px;
      font-size: 15px;
    }}
    @media (prefers-reduced-motion: reduce) {{
      *, *::before, *::after {{ transition: none !important; animation: none !important; }}
    }}
  </style>
</head>
<body>
  <a class="skip-link" href="#main">Skip to main content</a>
  <div class="wrap">
    <header>
      <div class="eyebrow">ToolShed v0.4.0 · Open-Door Workbench</div>
      <h1>Put AI to work with clearer inputs.</h1>
      <p>Pick your reading style, choose one tool, and copy it straight into Claude, ChatGPT, Google Gemini, or a coding tool. No account or Git setup needed.</p>
      <p><a href="https://github.com/KRichshed/ToolShed">View repository on GitHub</a> · <a href="https://richshed.com">richshed.com</a></p>
    </header>

    <main id="main">
      <section class="step-box" aria-labelledby="step1-title">
        <h2 id="step1-title">1. Pick your reading style</h2>
        <div class="mode-grid">
          <button type="button" class="choice-btn" id="mode-icons" aria-pressed="true">
            <strong>Visual icons (default)</strong>
            <span>One small icon per heading helps some brains scan fast.</span>
          </button>
          <button type="button" class="choice-btn" id="mode-plain" aria-pressed="false">
            <strong>Plain text headings</strong>
            <span>Zero emojis and zero arrow symbols. Built for screen readers.</span>
          </button>
        </div>
        <div class="preview-grid" aria-live="polite">
          <div>
            <div class="preview-label">On screen</div>
            <p class="preview-sample" id="preview-visual"></p>
          </div>
          <div>
            <div class="preview-label">Screen reader reads</div>
            <p class="preview-sample" id="preview-spoken"></p>
          </div>
        </div>
      </section>

      <section class="step-box" aria-labelledby="step2-title">
        <h2 id="step2-title">2. Pick what you need today</h2>
        <div class="skill-grid" id="skill-grid"></div>
      </section>

      <section class="step-box" aria-labelledby="step3-title">
        <h2 id="step3-title">3. Copy or download <span id="selected-name">Intent mirror</span></h2>
        <p id="selected-summary"></p>
        <div class="actions">
          <button type="button" class="btn btn-primary" id="copy-skill-btn">Copy skill instructions</button>
          <a class="btn btn-secondary" id="download-zip-link" href="#">Download .zip for Claude / ChatGPT</a>
          <button type="button" class="btn" id="copy-sample-btn">Copy sample messy input</button>
        </div>
        <div class="status-note" id="copy-status" role="status" aria-live="polite"></div>
        <label for="skill-source"><strong>Preview text (ready to copy):</strong></label>
        <textarea id="skill-source" readonly spellcheck="false"></textarea>

        <details>
          <summary>Using a coding tool? (Claude Code, Codex, Antigravity, Gemini CLI, Cursor, OpenCode)</summary>
          <div class="cli-row">
            <label for="cli-tool">Tool:</label>
            <select id="cli-tool">
              <option value="claude">Claude Code (.claude/skills)</option>
              <option value="agents">Universal / Codex / Antigravity (.agents/skills)</option>
              <option value="gemini">Gemini CLI (.gemini/skills)</option>
              <option value="cursor">Cursor (.cursor/skills)</option>
              <option value="opencode">OpenCode (.opencode/skills)</option>
              <option value="all">All common folders (.claude + .agents)</option>
            </select>
            <button type="button" class="btn" id="copy-cli-btn">Copy command</button>
          </div>
          <code class="cmd" id="cli-cmd"></code>
        </details>
      </section>
    </main>

    <footer>
      <p><strong>Your hands stay on the wheel.</strong> Every ToolShed skill is MIT licensed plain text that suggests next steps and waits for your OK.</p>
    </footer>
  </div>

  <script>
    (function () {{
      var PAYLOADS = {data_json};
      var order = {order_json};
      var state = {{ mode: "icons", slug: "intent-mirror", tool: "claude" }};

      var grid = document.getElementById("skill-grid");
      var btnIcons = document.getElementById("mode-icons");
      var btnPlain = document.getElementById("mode-plain");
      var previewVisual = document.getElementById("preview-visual");
      var previewSpoken = document.getElementById("preview-spoken");
      var selectedName = document.getElementById("selected-name");
      var selectedSummary = document.getElementById("selected-summary");
      var sourceBox = document.getElementById("skill-source");
      var zipLink = document.getElementById("download-zip-link");
      var copyStatus = document.getElementById("copy-status");
      var cliSelect = document.getElementById("cli-tool");
      var cliCmd = document.getElementById("cli-cmd");

      function renderCards() {{
        grid.innerHTML = "";
        order.forEach(function (slug) {{
          var item = PAYLOADS[slug];
          var btn = document.createElement("button");
          btn.type = "button";
          btn.className = "skill-card";
          btn.setAttribute("aria-pressed", String(state.slug === slug));
          btn.innerHTML =
            '<span class="skill-tag">' + escapeHtml(item.tag) + "</span>" +
            "<strong>" + escapeHtml(item.title) + "</strong>" +
            "<span>" + escapeHtml(item.when) + "</span>";
          btn.addEventListener("click", function () {{
            state.slug = slug;
            copyStatus.textContent = "";
            render();
          }});
          grid.appendChild(btn);
        }});
      }}

      function escapeHtml(text) {{
        return String(text)
          .replace(/&/g, "&amp;")
          .replace(/</g, "&lt;")
          .replace(/>/g, "&gt;")
          .replace(/"/g, "&quot;");
      }}

      function copyText(text, label) {{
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
        renderCards();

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

        var plainFlag = isPlain ? " --plain" : "";
        var toolFlag = state.tool === "claude" ? "" : " --tool " + state.tool;
        var skillFlag = item.is_prompt ? "" : " --skill " + state.slug;
        cliCmd.textContent = "bash ./skills/install-skills.sh" + toolFlag + plainFlag + skillFlag;
      }}

      btnIcons.addEventListener("click", function () {{
        state.mode = "icons";
        copyStatus.textContent = "";
        render();
      }});
      btnPlain.addEventListener("click", function () {{
        state.mode = "plain";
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
