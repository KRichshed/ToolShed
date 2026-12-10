#!/usr/bin/env python3
"""Check standalone skills against KRichshed v2 standards, accessibility, portability, and readability.

Usage:
  python3 tools/check_skills.py             # verify all standalone skills and READMEs
  python3 tools/check_skills.py <skill>     # verify single skill (e.g. claim-to-chart)
  python3 tools/check_skills.py --verbose   # print detailed readability metrics and byte budgets

Exit code 0 means all checks passed. Exit code 1 means one or more checks failed.
"""

from __future__ import annotations

import argparse
import html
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
NOTES_DIR = REPO / "notes"
REGISTRY_PATH = REPO / "tools" / "registry.yaml"
DIST_PLAIN_DIR = REPO / "dist" / "plain"
SITE_INDEX = REPO / "site" / "index.html"

EMOJI_OR_SYMBOL_RE = re.compile(r"[\U0001F100-\U0001FAFF\u2600-\u27BF\uFE0F←→✓]")
EMOJI_TOKEN_RE = re.compile(r"[\U0001F100-\U0001FAFF\u2600-\u27BF]\uFE0F?|\uFE0F|[←→✓]")

LEGACY_TEAL_CODES = ["#d5f7f2", "#1aa898", "#0a7068"]
KRICHSHED_V2_REGISTER = [
    "#FBF7EC", "#1C1D38", "#52CFDE", "#D2EE63", "#848499", "#FF8F5E", "#9E0147",
    "#31AE7C", "#091831", "#171B16",
]

BANNED_WORDS_PATTERN = re.compile(
    r"\b(compliant|guaranteed|on track|synthesized|standalone skill|standalone skills|four standalone|Co-Authored-By|Generated with|kind-team|kind team|kind workforce|kind-chief-of-staff|kind-product-manager|kind-content-designer|kind-qa-tester|kind-accessibility-specialist|kind-delivery-manager|kind-red-team|kind-security-specialist|kind-ux-designer|kind-ui-designer|kind-motion-designer|kind-marketing-comms|kind-learning-log)\b"
    r"|plugins/kind-team|\.claude-plugin"
    r"|(?<![A-Za-z0-9._-])/(?:Users|home)/[A-Za-z0-9._-]+"
    r"|[A-Za-z]:\\Users\\[A-Za-z0-9._-]+"
    r"|\b[A-Za-z0-9._%+-]+@(?:gmail|yahoo|hotmail|outlook)\.com\b",
    re.IGNORECASE,
)

AMERICAN_TO_AUS = {
    r"\bcolor\b": "colour",
    r"\bcolors\b": "colours",
    r"\bsummarize\b": "summarise",
    r"\bsummarizes\b": "summarises",
    r"\bsummarizer\b": "summariser",
    r"\bsummarizers\b": "summarisers",
    r"\bsummarized\b": "summarised",
    r"\bsummarizing\b": "summarising",
    r"\bprioritize\b": "prioritise",
    r"\bprioritizes\b": "prioritises",
    r"\bprioritized\b": "prioritised",
    r"\bprioritizing\b": "prioritising",
    r"\borganize\b": "organise",
    r"\borganizes\b": "organises",
    r"\borganized\b": "organised",
    r"\borganizing\b": "organising",
    r"\bbehavior\b": "behaviour",
    r"\bbehaviors\b": "behaviours",
    r"\banalyze\b": "analyse",
    r"\banalyzes\b": "analyses",
    r"\banalyzed\b": "analysed",
    r"\banalyzing\b": "analysing",
}


def load_registry() -> Dict:
    """Load tools/registry.yaml if present."""
    reg_path = REPO / "tools" / "registry.yaml"
    if not reg_path.is_file():
        return {}
    return yaml.safe_load(reg_path.read_text(encoding="utf-8")) or {}


def discover_skills(skills_dir: Path | None = None) -> List[str]:
    """Discover standalone skill slugs dynamically from skills/*/SKILL.md."""
    root = skills_dir or SKILLS_DIR
    if not root.is_dir():
        return []
    return sorted(p.parent.name for p in root.glob("*/SKILL.md") if p.is_file())


STANDALONE_SKILLS = discover_skills()


def _load_expected_svg_assets() -> Dict[str, str]:
    reg = load_registry()
    assets: Dict[str, str] = {}
    for slug, cfg in (reg.get("skills") or {}).items():
        if isinstance(cfg, dict) and cfg.get("svg_asset"):
            assets[slug] = str(cfg["svg_asset"])
    if assets:
        return assets
    return {
        "claim-to-chart": "assets/example-chart.svg",
        "design-system-from-notes": "assets/example-specimen.svg",
        "intent-mirror": "assets/example-mirror.svg",
        "learning-capture": "assets/example-map.svg",
    }


EXPECTED_SVG_ASSETS = _load_expected_svg_assets()


def count_syllables(word: str) -> int:
    """Estimate syllable count for a word using vowel-group heuristics."""
    word = word.lower().strip()
    if not word:
        return 0
    clean = re.sub(r"[^a-z]", "", word)
    if not clean:
        return 0
    if len(clean) <= 3:
        return 1
    vowels = "aeiouy"
    count = 0
    prev_vowel = False
    for char in clean:
        is_vowel = char in vowels
        if is_vowel and not prev_vowel:
            count += 1
        prev_vowel = is_vowel
    if clean.endswith("e") and not clean.endswith("le") and count > 1:
        count -= 1
    if clean.endswith("ed") and not clean.endswith("ted") and not clean.endswith("ded") and count > 1:
        count -= 1
    return max(1, count)


def extract_prose(text: str) -> str:
    """Extract readable prose from markdown, stripping code, tables, and markup."""
    text = re.sub(r"```[\s\S]*?```", "", text)
    text = re.sub(r"`[^`]+`", "", text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"!\[[^\]]*\]\([^\)]+\)", "", text)
    text = re.sub(r"\[([^\]]+)\]\([^\)]+\)", r"\1", text)
    lines = []
    for line in text.splitlines():
        trimmed = line.strip()
        if trimmed.startswith("|") and trimmed.endswith("|"):
            continue
        lines.append(line)
    return "\n".join(lines)


def calculate_readability(text: str) -> Tuple[float, float, int, int]:
    """Calculate Flesch-Kincaid Grade Level (FKGL) and Average Sentence Length (ASL)."""
    prose = extract_prose(text)
    cleaned = re.sub(r"\b(e\.g\.|i\.e\.|vs\.|v2\.)", lambda m: m.group(0).replace(".", "@"), prose)
    raw_sentences = [s.strip() for s in re.split(r"[.!?]+(?:\s+|\n+|$)", cleaned) if s.strip()]

    total_words = 0
    total_syllables = 0
    valid_sentences = 0

    for s in raw_sentences:
        s = s.replace("@", ".")
        words = [w for w in re.findall(r"\b[a-zA-Z]+\b", s) if w]
        if not words:
            continue
        valid_sentences += 1
        total_words += len(words)
        for w in words:
            total_syllables += count_syllables(w)

    if valid_sentences == 0 or total_words == 0:
        return 0.0, 0.0, 0, 0

    asl = total_words / valid_sentences
    asw = total_syllables / total_words
    fkgl = 0.39 * asl + 11.8 * asw - 15.59
    return fkgl, asl, total_words, valid_sentences


def check_skill_frontmatter(skill_name: str) -> List[str]:
    """Verify 6-field YAML frontmatter, SDO description, and Handoffs section in SKILL.md."""
    errors = []
    skill_file = SKILLS_DIR / skill_name / "SKILL.md"
    if not skill_file.is_file():
        return [f"missing SKILL.md in skills/{skill_name}"]

    text = skill_file.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return ["SKILL.md frontmatter must start with --- on line 1"]
    parts = text.split("---", 2)
    if len(parts) < 3:
        return ["SKILL.md frontmatter block not properly closed with ---"]

    try:
        fm = yaml.safe_load(parts[1]) or {}
    except yaml.YAMLError as exc:
        return [f"SKILL.md frontmatter YAML error: {exc}"]

    name_val = fm.get("name")
    if name_val != skill_name:
        errors.append(f"frontmatter 'name' is {name_val!r}, expected {skill_name!r}")
    if not re.match(r"^[a-z0-9]+(?:-[a-z0-9]+)*$", str(name_val or "")) or len(str(name_val or "")) > 64:
        errors.append(f"frontmatter 'name' must be lowercase hyphenated <= 64 chars, got {name_val!r}")

    desc = str(fm.get("description", "")).strip()
    if not desc:
        errors.append("frontmatter 'description' is empty")
    else:
        if len(desc) > 1024:
            errors.append(f"frontmatter 'description' length ({len(desc)}) exceeds 1024 chars")
        if not (desc.startswith("Use when") or desc.startswith("Triggers")):
            errors.append("frontmatter 'description' should begin with 'Use when' or 'Triggers'")
        if "SKILL.md" not in desc:
            errors.append("frontmatter 'description' must point to SKILL.md contract")
        if re.search(r"\b(I|we)\b", desc, re.IGNORECASE) or "you will" in desc.lower():
            errors.append("frontmatter 'description' must avoid first-person or workflow summary phrasing")

    if fm.get("license") != "MIT":
        errors.append(f"frontmatter 'license' must be 'MIT', got {fm.get('license')!r}")

    meta = fm.get("metadata")
    if not isinstance(meta, dict):
        errors.append("frontmatter 'metadata' must be a dictionary")
    else:
        if meta.get("author") != "KRichshed":
            errors.append(f"metadata 'author' must be 'KRichshed', got {meta.get('author')!r}")
        version = str(meta.get("version", ""))
        if not re.match(r"^\d+\.\d+\.\d+$", version):
            errors.append(f"metadata 'version' must be valid semver (e.g. 0.4.0), got {version!r}")
        reg = load_registry()
        reg_version = ((reg.get("skills") or {}).get(skill_name) or {}).get("version")
        if reg_version and version != str(reg_version):
            errors.append(f"metadata 'version' ({version}) disagrees with tools/registry.yaml ({reg_version})")
        autonomy = str(meta.get("autonomy", ""))
        if "Level 1 Operator" not in autonomy:
            errors.append(f"metadata 'autonomy' must state Level 1 Operator boundaries, got {autonomy!r}")

    body = parts[2]
    if not re.search(r"#+\s*Handoffs", body) and "Handoffs" not in body:
        errors.append("SKILL.md missing 'Handoffs' section or table")

    return errors


def check_skill_portability(skill_name: str) -> Tuple[List[str], List[str]]:
    """Verify byte limits, Hard stops placement, Handoffs placement, icon lexicon, and registry parity."""
    errors: List[str] = []
    warnings: List[str] = []

    skill_file = SKILLS_DIR / skill_name / "SKILL.md"
    if not skill_file.is_file():
        return [f"missing SKILL.md in skills/{skill_name}"], warnings

    text = skill_file.read_text(encoding="utf-8")
    raw_bytes = len(text.encode("utf-8"))
    reg = load_registry()
    reg_skill = (reg.get("skills") or {}).get(skill_name) or {}

    max_warn = int(reg_skill.get("max_skill_bytes", 7200))
    if raw_bytes > 8000:
        errors.append(f"SKILL.md exceeds 8000-byte Codex tail truncation limit ({raw_bytes} bytes)")
    elif raw_bytes > max_warn:
        warnings.append(f"skills/{skill_name}/SKILL.md is {raw_bytes} bytes (target <= {max_warn} bytes)")

    hard_stops_limit = int(reg_skill.get("hard_stops_max_offset", 1500))
    hs_match = re.search(r"^##\s+Hard stops\b", text, re.MULTILINE)
    if not hs_match:
        errors.append("SKILL.md missing '## Hard stops' heading")
    else:
        hs_offset = len(text[: hs_match.start()].encode("utf-8"))
        if hs_offset > hard_stops_limit:
            errors.append(f"'## Hard stops' starts at byte {hs_offset}, exceeds limit {hard_stops_limit}")

    h2_headings = re.findall(r"^##\s+(.+)$", text, re.MULTILINE)
    if not h2_headings or not h2_headings[-1].startswith("Handoffs"):
        errors.append(f"'## Handoffs' must be the final H2 section in SKILL.md (found tail: {h2_headings[-1] if h2_headings else 'none'!r})")

    if "\u2014" in text:
        errors.append("SKILL.md contains an em dash (\\u2014); use punctuation or colons instead")
    if "../" in text:
        errors.append("SKILL.md contains relative '../' link (must be self-contained)")
    if re.search(r"\$\{?CLAUDE_", text):
        errors.append("SKILL.md contains tool-specific CLAUDE env variable")
    if re.search(r"[A-Za-z0-9_]+\\[A-Za-z0-9_]+", text):
        errors.append("SKILL.md contains Windows backslash path")

    for req in reg_skill.get("must_contain_in_skill", []) or []:
        if req not in text:
            errors.append(f"SKILL.md missing required registry token/phrase: {req!r}")

    text_lower = text.lower()
    for banned in reg_skill.get("must_not_contain_in_skill", []) or []:
        if banned.lower() in text_lower:
            errors.append(f"SKILL.md contains forbidden anchored value: {banned!r}")

    approved_icons = [e["icon"] for e in (reg.get("icon_lexicon") or []) if "icon" in e]
    allowed_symbols = set(approved_icons) | {"←", "→", "✓"}

    for line_no, line in enumerate(text.splitlines(), 1):
        found = EMOJI_TOKEN_RE.findall(line)
        if not found:
            continue
        is_h3 = line.startswith("### ")
        for sym in found:
            if sym not in allowed_symbols:
                errors.append(f"SKILL.md:{line_no} uses unapproved emoji/symbol {sym!r}")
        line_icons = [ic for ic in found if ic in approved_icons]
        if is_h3 and len(line_icons) > 1:
            errors.append(f"SKILL.md:{line_no} has {len(line_icons)} heading icons (max 1)")
        if not is_h3 and line_icons:
            errors.append(f"SKILL.md:{line_no} uses heading icon {line_icons[0]!r} outside a ### heading")

    return errors, warnings


def check_skill_readme(skill_name: str) -> List[str]:
    """Verify README.md structure, worked example, details, assets, and notes link."""
    errors = []
    readme_path = SKILLS_DIR / skill_name / "README.md"
    if not readme_path.is_file():
        return [f"missing README.md in skills/{skill_name}"]

    text = readme_path.read_text(encoding="utf-8")

    required_sections = [
        "## What it does",
        "## How it works",
        "## How to use it",
        "## More examples",
        "## Tips",
        "## How I tested it",
        "## What's next",
        "## Questions",
        "## Similar skills",
        "## What's in this folder",
    ]
    for sec in required_sections:
        if sec not in text:
            errors.append(f"README.md missing section: {sec!r}")

    worked_headers = [
        "## What you'll get back",
        "## What the mirror looks like",
        "## What the verdict and chart look like",
        "## What the mini design system looks like",
    ]
    if not any(h in text for h in worked_headers):
        errors.append("README.md missing worked example section (e.g. '## What you'll get back')")
    else:
        worked_found = False
        for h in worked_headers:
            if h in text:
                m = re.search(rf"{re.escape(h)}([\s\S]*?)(?:\n##\s+|$)", text)
                if m and "|" in m.group(1):
                    worked_found = True
                    break
        if not worked_found:
            errors.append("README.md worked example section must include an explanation table")

    more_examples_match = re.search(r"## More examples([\s\S]*?)## Tips", text)
    if more_examples_match:
        examples_block = more_examples_match.group(1)
        details_count = examples_block.count("<details>")
        if details_count < 3:
            errors.append(f"README.md 'More examples' has {details_count} <details> examples, requires at least 3")
    else:
        errors.append("could not parse 'More examples' section between '## More examples' and '## Tips'")

    similar_match = re.search(r"## Similar skills([\s\S]*?)## What's in this folder", text)
    if similar_match:
        similar_block = similar_match.group(1)
        if "|" not in similar_block:
            errors.append("README.md 'Similar skills' section must include a comparison table")
    else:
        errors.append("could not parse 'Similar skills' section")

    expected_svg = EXPECTED_SVG_ASSETS.get(skill_name)
    if expected_svg:
        svg_path = SKILLS_DIR / skill_name / expected_svg
        if not svg_path.is_file():
            errors.append(f"missing visual asset: skills/{skill_name}/{expected_svg}")
        else:
            svg_content = svg_path.read_text(encoding="utf-8")
            if "<svg" not in svg_content or "</svg>" not in svg_content:
                errors.append(f"visual asset {expected_svg} is not valid SVG XML")
            has_numbers = bool(re.search(r"\d", svg_content))
            has_quotes = bool(re.search(r'["“”\'‘’]|&quot;|&apos;', svg_content))
            if (has_numbers or has_quotes) and "EXAMPLE" not in svg_content:
                errors.append(f"visual asset {expected_svg} contains numbers or quotes but is missing required 'EXAMPLE' label")
        svg_filename = Path(expected_svg).name
        embed_match = re.search(rf"!\[([^\]]*)\]\([^)]*{re.escape(svg_filename)}[^)]*\)", text)
        if not embed_match:
            img_match = re.search(rf'<img[^>]+src="[^"]*{re.escape(svg_filename)}"[^>]*alt="([^"]+)"', text)
            if not img_match:
                errors.append(f"README.md does not embed visual asset {expected_svg}")
            else:
                alt_text = img_match.group(1).strip()
                if len(alt_text) <= 10:
                    errors.append(f"README.md SVG embed has insufficient alt text (<= 10 chars): {alt_text!r}")
        else:
            alt_text = embed_match.group(1).strip()
            if len(alt_text) <= 10:
                errors.append(f"README.md SVG embed has insufficient alt text (<= 10 chars): {alt_text!r}")

    note_link_pattern = rf"\[.*?\]\((?:\.\./\.\./)?notes/{re.escape(skill_name)}\.md(?:#[^\)]*)?\)"
    if not re.search(note_link_pattern, text):
        errors.append(f"README.md does not link to companion note 'notes/{skill_name}.md'")

    return errors


def check_mermaid(file_path: Path) -> List[str]:
    """Verify Mermaid diagrams satisfy accessibility and KRichshed v2 styling rules."""
    errors = []
    text = file_path.read_text(encoding="utf-8")
    matches = list(re.finditer(r"```mermaid([\s\S]*?)```", text))
    if not matches:
        return []

    for i, match in enumerate(matches, 1):
        b = match.group(1)
        end_pos = match.end()

        if "accTitle:" not in b:
            errors.append(f"Mermaid diagram #{i} in {file_path.name} missing 'accTitle:'")
        if "accDescr:" not in b:
            errors.append(f"Mermaid diagram #{i} in {file_path.name} missing 'accDescr:'")

        following_text = text[end_pos : end_pos + 400]
        if "**In words:**" not in following_text:
            errors.append(f"Mermaid diagram #{i} in {file_path.name} missing following '**In words:**' summary")

        b_upper = b.upper()
        pool_count = b_upper.count("#52CFDE")
        if pool_count != 1:
            errors.append(f"Mermaid diagram #{i} in {file_path.name} must have exactly 1 focal node with pool #52CFDE (found {pool_count})")
        if "#D2EE63" not in b_upper:
            errors.append(f"Mermaid diagram #{i} in {file_path.name} missing outcome node with lime #D2EE63")
        if "✓" not in b:
            errors.append(f"Mermaid diagram #{i} in {file_path.name} missing outcome tick mark '✓'")

        if "#1C1D38" not in b_upper:
            errors.append(f"Mermaid diagram #{i} in {file_path.name} missing text/stroke colour #1C1D38 (required for >= 7:1 contrast)")
        if "COLOR:#FFFFFF" in b_upper.replace(" ", "") or "COLOR:#FFF" in b_upper.replace(" ", ""):
            errors.append(f"Mermaid diagram #{i} in {file_path.name} contains white text (must use #1C1D38 for >= 7:1 contrast)")

    return errors


def check_no_legacy_teal() -> List[str]:
    """Scan all markdown files in skills/ for banned legacy teal hex codes."""
    errors = []
    for md in sorted(SKILLS_DIR.rglob("*.md")):
        text = md.read_text(encoding="utf-8")
        for line_no, line in enumerate(text.splitlines(), 1):
            line_lower = line.lower()
            for code in LEGACY_TEAL_CODES:
                if code in line_lower:
                    errors.append(f"legacy teal code {code} found in {md.relative_to(REPO)}:{line_no}")
    return errors


def check_doc_drift(skill_name: str) -> List[str]:
    """Verify skill README, CHECKS, and companion note stay free of stale retired doc strings."""
    errors: List[str] = []
    reg = load_registry()
    reg_skill = (reg.get("skills") or {}).get(skill_name) or {}
    stale_phrases = reg_skill.get("must_not_contain_in_docs", []) or []

    doc_paths = [
        SKILLS_DIR / skill_name / "README.md",
        SKILLS_DIR / skill_name / "CHECKS.md",
        NOTES_DIR / f"{skill_name}.md",
    ]
    for dp in doc_paths:
        if not dp.is_file():
            continue
        lower = dp.read_text(encoding="utf-8").lower()
        for phrase in stale_phrases:
            if phrase.lower() in lower:
                errors.append(f"stale phrase {phrase!r} found in {dp.relative_to(REPO)}")

    reg_ver = reg_skill.get("version")
    note_file = NOTES_DIR / f"{skill_name}.md"
    if reg_ver and note_file.is_file():
        note_text = note_file.read_text(encoding="utf-8")
        if f"**Status:** v{reg_ver}" not in note_text:
            errors.append(f"{note_file.relative_to(REPO)} missing synced status '**Status:** v{reg_ver}'")
    return errors


def check_notes() -> List[str]:
    """Verify companion notes existence, bidirectional link integrity, and stale phrasing."""
    errors = []
    skills = discover_skills() or STANDALONE_SKILLS
    readme = NOTES_DIR / "README.md"
    if not readme.is_file():
        errors.append("missing notes/README.md")
    else:
        text = readme.read_text(encoding="utf-8")
        for s in skills:
            if f"{s}.md" not in text:
                errors.append(f"notes/README.md missing link to {s}.md")

    for s in skills:
        note_file = NOTES_DIR / f"{s}.md"
        if not note_file.is_file():
            errors.append(f"missing companion note: notes/{s}.md")
        else:
            c = note_file.read_text(encoding="utf-8")
            if f"skills/{s}/SKILL.md" not in c and f"skills/{s}" not in c:
                errors.append(f"notes/{s}.md does not link to its skill: skills/{s}/SKILL.md")
            if "teal palette" in c.lower():
                errors.append(f"notes/{s}.md references retired 'teal palette'")
    return errors


def check_banned_terms(skill_name: str | None = None) -> List[str]:
    """Scan markdown prose, SVG text, prompts, registry, and site HTML for banned terms."""
    errors = []
    targets: List[Path] = []
    if skill_name:
        targets.extend(SKILLS_DIR.glob(f"{skill_name}/**/*.md"))
        targets.extend(SKILLS_DIR.glob(f"{skill_name}/**/*.svg"))
        plain_md = REPO / "dist" / "plain" / skill_name / "SKILL.md"
        if plain_md.is_file():
            targets.append(plain_md)
    else:
        for r_file in ["README.md", "CONTRIBUTING.md", "GLOSSARY.md", "CHANGELOG.md"]:
            p = REPO / r_file
            if p.is_file():
                targets.append(p)
        targets.extend(SKILLS_DIR.glob("**/*.md"))
        targets.extend(SKILLS_DIR.glob("**/*.svg"))
        targets.extend(NOTES_DIR.glob("*.md"))
        docs_dir = REPO / "docs"
        if docs_dir.is_dir():
            targets.extend(docs_dir.glob("**/*.md"))
        for extra_dir in ["agents", "prompts", "dist/plain"]:
            ed = REPO / extra_dir
            if ed.is_dir():
                targets.extend(ed.glob("**/*.md"))
        assets_dir = REPO / "assets"
        if assets_dir.is_dir():
            targets.extend(assets_dir.glob("**/*.svg"))
        reg_file = REPO / "tools" / "registry.yaml"
        if reg_file.is_file():
            targets.append(reg_file)
        site_html = REPO / "site" / "index.html"
        if site_html.is_file():
            targets.append(site_html)

    for target in targets:
        if not target.is_file():
            continue
        text = target.read_text(encoding="utf-8")
        for line_no, line in enumerate(text.splitlines(), 1):
            m = BANNED_WORDS_PATTERN.search(line)
            if m:
                errors.append(f"banned word {m.group(0)!r} found in {target.relative_to(REPO)}:{line_no}")
    return errors


def check_australian_spelling(file_path: Path) -> List[str]:
    """Scan prose in markdown file for American spellings."""
    errors = []
    if not file_path.is_file():
        return []
    text = file_path.read_text(encoding="utf-8")
    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) == 3:
            text = parts[2]
    prose = re.sub(r"```[\s\S]*?```", "", text)
    prose = re.sub(r"`[^`]+`", "", prose)
    prose = re.sub(r"!\[[^\]]*\]\([^)]+\)", "", prose)
    prose = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", prose)
    prose = re.sub(r"<[^>]+>", " ", prose)

    for pattern, aus in AMERICAN_TO_AUS.items():
        for m in re.finditer(pattern, prose, re.IGNORECASE):
            errors.append(f"American spelling {m.group(0)!r} found in {file_path.relative_to(REPO)} (expected {aus!r})")
    return errors


def check_prompts() -> List[str]:
    """Verify onboarding prompt exists and satisfies formatting constraints."""
    errors: List[str] = []
    prompts_dir = REPO / "prompts"
    start_here = prompts_dir / "start-here.md"
    if not start_here.is_file():
        return ["missing prompts/start-here.md onboarding concierge"]
    text = start_here.read_text(encoding="utf-8")
    if "\u2014" in text:
        errors.append("prompts/start-here.md contains an em dash (\\u2014)")
    for marker in ("1.", "2.", "3."):
        if marker not in text:
            errors.append(f"prompts/start-here.md missing numbered step {marker!r}")
    return errors


def check_workbench_and_plain_dist() -> List[str]:
    """Verify dist/plain/ has zero emojis/symbols and matches site/index.html via build_dist."""
    errors: List[str] = []
    build_script = REPO / "tools" / "build_dist.py"
    if not build_script.is_file():
        return ["missing tools/build_dist.py"]

    sys_path_added = False
    tools_dir = str(build_script.parent)
    if tools_dir not in sys.path:
        sys.path.insert(0, tools_dir)
        sys_path_added = True
    try:
        import build_dist
        outputs, _manifest_hash = build_dist.build_targets()
    finally:
        if sys_path_added and tools_dir in sys.path:
            sys.path.remove(tools_dir)

    for out_path, expected in outputs.items():
        rel = out_path.relative_to(REPO)
        if not out_path.is_file():
            errors.append(f"missing generated file: {rel} (run: python3 tools/build_dist.py)")
            continue
        actual = out_path.read_text(encoding="utf-8")
        if actual != expected:
            errors.append(f"stale generated file: {rel} (run: python3 tools/build_dist.py)")
        if out_path.suffix == ".md":
            leftover = EMOJI_OR_SYMBOL_RE.findall(actual)
            if leftover:
                errors.append(f"{rel} contains emojis or unstripped symbols: {sorted(set(leftover))}")
        if out_path.name == "index.html":
            if "<!DOCTYPE html>" not in actual or "toolshed-manifest-sha256:" not in actual:
                errors.append(f"{rel} missing DOCTYPE or manifest SHA-256 stamp")

    return errors


def relative_luminance(hex_code: str) -> float:
    """Calculate WCAG relative luminance for a 3-digit or 6-digit hex color."""
    hex_code = hex_code.lstrip("#")
    if len(hex_code) == 3:
        hex_code = "".join(c * 2 for c in hex_code)
    r_val = int(hex_code[0:2], 16) / 255.0
    g_val = int(hex_code[2:4], 16) / 255.0
    b_val = int(hex_code[4:6], 16) / 255.0

    def adjust(c: float) -> float:
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    return 0.2126 * adjust(r_val) + 0.7152 * adjust(g_val) + 0.0722 * adjust(b_val)


def contrast_ratio(hex1: str, hex2: str) -> float:
    """Calculate WCAG contrast ratio between two hex colors."""
    l1 = relative_luminance(hex1)
    l2 = relative_luminance(hex2)
    lighter = max(l1, l2)
    darker = min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


def check_social_preview() -> List[str]:
    """Verify assets/social-preview.svg dimensions, KRichshed v2 colours, contrast >= 4.5:1, text boundaries [40, 1240], and a11y tags."""
    errors = []
    svg_path = REPO / "assets" / "social-preview.svg"
    if not svg_path.is_file():
        return ["missing assets/social-preview.svg"]

    content = svg_path.read_text(encoding="utf-8")

    if 'width="1280"' not in content or 'height="640"' not in content or 'viewBox="0 0 1280 640"' not in content:
        errors.append("assets/social-preview.svg missing required dimensions (width=1280, height=640, viewBox='0 0 1280 640')")

    if 'role="img"' not in content:
        errors.append("assets/social-preview.svg missing role='img'")
    if 'aria-labelledby=' not in content:
        errors.append("assets/social-preview.svg missing aria-labelledby attribute")
    if not re.search(r'<title\s+id=["\']title["\']>[^<]+</title>', content):
        errors.append("assets/social-preview.svg missing <title id='title'> tag with content")
    if not re.search(r'<desc\s+id=["\']desc["\']>[^<]+</desc>', content):
        errors.append("assets/social-preview.svg missing <desc id='desc'> tag with content")

    krichshed_v2_upper = [c.upper() for c in KRICHSHED_V2_REGISTER]
    hex_colors = re.findall(r'#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b', content)
    for h in hex_colors:
        full_hex = f"#{h.upper()}"
        if full_hex.lower() in [tc.lower() for tc in LEGACY_TEAL_CODES]:
            errors.append(f"assets/social-preview.svg contains legacy teal colour: {full_hex}")
        if full_hex not in krichshed_v2_upper and full_hex != "#FFFFFF":
            errors.append(f"assets/social-preview.svg colour {full_hex} is outside KRichshed v2 register")

    for m in re.finditer(r"<text\s+([^>]*?)>(.*?)</text>", content, re.DOTALL):
        attrs, text = m.group(1), m.group(2).strip()
        text_clean = html.unescape(re.sub(r"<[^>]+>", "", text))
        xm = re.search(r'x=["\']([\d\.]+)["\']', attrs)
        fsm = re.search(r'font-size=["\']([\d\.]+)["\']', attrs)
        anchor_m = re.search(r'text-anchor=["\'](\w+)["\']', attrs)
        letter_spacing_m = re.search(r'letter-spacing=["\']([\d\.]+)["\']', attrs)
        ls = float(letter_spacing_m.group(1)) if letter_spacing_m else 0.0

        if xm and fsm:
            x = float(xm.group(1))
            fs = float(fsm.group(1))
            anchor = anchor_m.group(1) if anchor_m else "start"
            est_w = len(text_clean) * (fs * 0.55 + ls)
            if anchor == "middle":
                left_x = x - est_w / 2
                right_x = x + est_w / 2
            elif anchor == "end":
                left_x = x - est_w
                right_x = x
            else:
                left_x = x
                right_x = x + est_w
            if left_x < 40 or right_x > 1240:
                errors.append(f"assets/social-preview.svg: text {text_clean[:30]!r}... overflows bounds [40, 1240] (left={left_x:.1f}, right={right_x:.1f})")

    rects = []
    for m in re.finditer(r"<rect\s+([^>]*?)/?>", content):
        attrs = m.group(1)
        fill_m = re.search(r'fill=["\'](#?[A-Za-z0-9]+)["\']', attrs)
        fill = fill_m.group(1) if fill_m else "#000000"
        if fill.lower() in ("none", "transparent"):
            continue
        rx = float(re.search(r'x=["\']([\d\.]+)["\']', attrs).group(1)) if "x=" in attrs else 0.0
        ry = float(re.search(r'y=["\']([\d\.]+)["\']', attrs).group(1)) if "y=" in attrs else 0.0
        rw = float(re.search(r'width=["\']([\d\.]+)["\']', attrs).group(1)) if "width=" in attrs else 1280.0
        rh = float(re.search(r'height=["\']([\d\.]+)["\']', attrs).group(1)) if "height=" in attrs else 640.0
        rects.append((rx, ry, rw, rh, fill))

    for m in re.finditer(r"<text\s+([^>]*?)>(.*?)</text>", content, re.DOTALL):
        attrs, text = m.group(1), m.group(2).strip()
        text_clean = html.unescape(re.sub(r"<[^>]+>", "", text)).strip()
        xm = re.search(r'x=["\']([\d\.]+)["\']', attrs)
        ym = re.search(r'y=["\']([\d\.]+)["\']', attrs)
        fill_m = re.search(r'fill=["\'](#?[A-Za-z0-9]+)["\']', attrs)
        if not xm or not ym or not fill_m:
            continue
        tx = float(xm.group(1))
        ty = float(ym.group(1))
        tfill = fill_m.group(1)

        if 'class="hand"' in attrs and tfill.upper() == "#FF8F5E":
            continue
        enclosing_fill = None
        min_area = float("inf")
        for rx, ry, rw, rh, rfill in rects:
            if rx <= tx <= rx + rw and ry <= ty <= ry + rh:
                area = rw * rh
                if area <= min_area:
                    min_area = area
                    enclosing_fill = rfill
        bg_fill = enclosing_fill if enclosing_fill else "#FBF7EC"
        ratio = contrast_ratio(tfill, bg_fill)
        if ratio < 4.5:
            errors.append(f"assets/social-preview.svg: text {text_clean[:25]!r} (fill {tfill}) on background {bg_fill} has contrast ratio {ratio:.2f}:1 (< 4.5:1)")

    return errors


def check_svg_boundaries() -> Tuple[List[str], str]:
    """Report status of rendering check and flag heuristic coordinate overflow."""
    errors = []
    status_msg = "SVG text boundaries (pixel rendering): not run by tool (headless rendering engine not installed)"

    for skill, svg_rel in EXPECTED_SVG_ASSETS.items():
        svg_file = SKILLS_DIR / skill / svg_rel
        if not svg_file.is_file():
            continue
        content = svg_file.read_text(encoding="utf-8")
        for m in re.finditer(r"<text\s+([^>]*?)>(.*?)</text>", content, re.DOTALL):
            attrs, text = m.group(1), m.group(2).strip()
            text_clean = html.unescape(re.sub(r"<[^>]+>", "", text))
            xm = re.search(r'x=["\']([\d\.]+)["\']', attrs)
            fsm = re.search(r'font-size=["\']([\d\.]+)["\']', attrs)
            anchor_m = re.search(r'text-anchor=["\'](\w+)["\']', attrs)
            if xm and fsm:
                x = float(xm.group(1))
                fs = float(fsm.group(1))
                anchor = anchor_m.group(1) if anchor_m else "start"
                est_w = len(text_clean) * fs * 0.55
                if anchor == "middle":
                    right_x = x + est_w / 2
                elif anchor == "end":
                    right_x = x
                else:
                    right_x = x + est_w
                if right_x > 780:
                    errors.append(f"{svg_file.relative_to(REPO)}: text {text_clean[:30]!r}... likely clips outside card boundary (x={x}, est_end={right_x:.0f} > 780)")

    return errors, status_msg


def check_front_door(require: bool = False) -> Tuple[List[str], str]:
    """Verify repository front-door files and newcomer sections (R4)."""
    errors = []
    front_door_files = ["CONTRIBUTING.md", "GLOSSARY.md", "CHANGELOG.md"]
    existing_files = [f for f in front_door_files if (REPO / f).is_file()]

    root_readme = REPO / "README.md"
    readme_text = root_readme.read_text(encoding="utf-8") if root_readme.is_file() else ""
    has_new_here = "New here?" in readme_text

    should_enforce = require or bool(existing_files) or has_new_here

    if not should_enforce:
        status_msg = "Front door: pending M2 implementation (CONTRIBUTING.md, GLOSSARY.md, CHANGELOG.md, and 'New here?' not yet present)"
        return [], status_msg

    status_msg = "Front door: checking newcomer sections and repository help files"

    if not has_new_here:
        errors.append("README.md missing 'New here?' newcomer section")
    else:
        readme_lower = readme_text.lower()
        if not ("copy a skill" in readme_lower or "standalone" in readme_lower):
            errors.append("README.md missing newcomer path: copy a skill")
        if not ("read the stories" in readme_lower or "notes/" in readme_lower):
            errors.append("README.md missing newcomer path: read the stories (notes/)")
        if not ("how a repo works" in readme_lower or "glossary" in readme_lower):
            errors.append("README.md missing newcomer path: learn how a repo works / glossary")

    for req_file in front_door_files:
        p = REPO / req_file
        if not p.is_file():
            errors.append(f"missing required repository front door file: {req_file}")

    return errors, status_msg


def check_all_readability(verbose: bool) -> Tuple[List[str], Dict[str, Tuple[float, float, int, int]]]:
    """Verify readability metrics across READMEs, CHECKS, prompts, notes, and front door."""
    errors = []
    metrics = {}
    skills = discover_skills() or STANDALONE_SKILLS
    target_files = [
        REPO / "README.md",
        SKILLS_DIR / "README.md",
        SKILLS_DIR / "how-to-add-a-skill.md",
        *[SKILLS_DIR / s / "README.md" for s in skills],
        *[SKILLS_DIR / s / "CHECKS.md" for s in skills],
    ]
    for extra in ["GLOSSARY.md", "CONTRIBUTING.md", "CHANGELOG.md"]:
        p = REPO / extra
        if p.is_file():
            target_files.append(p)

    prompts_dir = REPO / "prompts"
    if prompts_dir.is_dir():
        for pf in sorted(prompts_dir.glob("*.md")):
            target_files.append(pf)

    plain_readme = REPO / "dist" / "plain" / "README.md"
    if plain_readme.is_file():
        target_files.append(plain_readme)

    notes_dir = REPO / "notes"
    if notes_dir.is_dir():
        for note in sorted(notes_dir.glob("*.md")):
            target_files.append(note)

    docs_dir = REPO / "docs"
    if docs_dir.is_dir():
        for doc in ["LAUNCH-CHECKLIST.md", "SPECIALIST-AUDIT-REPORT.md", "NEXT-ROUND-SCOPE.md"]:
            dp = docs_dir / doc
            if dp.is_file():
                target_files.append(dp)

    for f in target_files:
        if not f.is_file():
            errors.append(f"readability target file missing: {f.relative_to(REPO)}")
            continue
        text = f.read_text(encoding="utf-8")
        fkgl, asl, words, sents = calculate_readability(text)
        metrics[str(f.relative_to(REPO))] = (fkgl, asl, words, sents)
        if fkgl > 6.5:
            errors.append(f"{f.relative_to(REPO)} FKGL={fkgl:.2f} exceeds limit of 6.5")
        if asl > 18.0:
            errors.append(f"{f.relative_to(REPO)} ASL={asl:.2f} exceeds limit of 18.0 words")
    return errors, metrics


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("skill", nargs="?", help="Optional single standalone skill to check")
    parser.add_argument("--verbose", "-v", action="store_true", help="Print detailed metrics")
    parser.add_argument("--require-front-door", action="store_true", help="Enforce presence of all R4 front-door files and sections")
    args = parser.parse_args()

    skills = discover_skills() or STANDALONE_SKILLS
    skills_to_check = [args.skill] if args.skill else skills
    all_errors: List[str] = []
    all_warnings: List[str] = []

    print("Checking standalone skills...")

    for skill in skills_to_check:
        if skill not in skills:
            sys.exit(f"Unknown standalone skill: {skill!r}. Must be one of {skills}")
        fm_errs = check_skill_frontmatter(skill)
        port_errs, port_warns = check_skill_portability(skill)
        all_warnings.extend(port_warns)
        rm_errs = check_skill_readme(skill)
        drift_errs = check_doc_drift(skill)
        readme_file = SKILLS_DIR / skill / "README.md"
        skill_file = SKILLS_DIR / skill / "SKILL.md"
        checks_file = SKILLS_DIR / skill / "CHECKS.md"
        mm_errs = check_mermaid(readme_file) if readme_file.is_file() else []
        sp_errs: List[str] = []
        for sf in [skill_file, readme_file, checks_file]:
            if sf.is_file():
                sp_errs.extend(check_australian_spelling(sf))
        bt_errs = check_banned_terms(skill) if args.skill else []

        skill_errs = fm_errs + port_errs + rm_errs + drift_errs + mm_errs + sp_errs + bt_errs
        status = "FAIL" if skill_errs else "ok"
        if args.verbose and skill_file.is_file():
            sz = len(skill_file.read_bytes())
            print(f"skills/{skill}: {status} (SKILL.md: {sz} bytes)")
        else:
            print(f"skills/{skill}: {status}")
        for w in port_warns:
            print(f"   warning: {w}")
        for e in skill_errs:
            print(f"   error: {e}")
        all_errors.extend(skill_errs)

    if args.skill:
        skill_readme = SKILLS_DIR / args.skill / "README.md"
        if skill_readme.is_file():
            fkgl, asl, words, sents = calculate_readability(skill_readme.read_text(encoding="utf-8"))
            if args.verbose:
                print("\nReadability Metrics:")
                print(f"  {str(skill_readme.relative_to(REPO)):35}: FKGL={fkgl:5.2f} (<=6.5), ASL={asl:5.2f} (<=18.0), Words={words:4d}, Sents={sents:3d}")
            if fkgl > 6.5:
                e = f"{skill_readme.relative_to(REPO)} FKGL={fkgl:.2f} exceeds limit of 6.5"
                print(f"   error: {e}")
                all_errors.append(e)
            if asl > 18.0:
                e = f"{skill_readme.relative_to(REPO)} ASL={asl:.2f} exceeds limit of 18.0 words"
                print(f"   error: {e}")
                all_errors.append(e)

    if not args.skill:
        for r in [REPO / "README.md", SKILLS_DIR / "README.md"]:
            if r.is_file():
                rmm_errs = check_mermaid(r)
                if rmm_errs:
                    for e in rmm_errs:
                        print(f"   error ({r.name}): {e}")
                    all_errors.extend(rmm_errs)

        teal_errs = check_no_legacy_teal()
        if teal_errs:
            for e in teal_errs:
                print(f"   error: {e}")
            all_errors.extend(teal_errs)

        banned_errs = check_banned_terms()
        if banned_errs:
            for e in banned_errs:
                print(f"   error: {e}")
            all_errors.extend(banned_errs)

        spelling_targets = [
            REPO / "README.md",
            REPO / "CHANGELOG.md",
            SKILLS_DIR / "README.md",
            SKILLS_DIR / "how-to-add-a-skill.md",
            SKILLS_DIR / "README-template.md",
        ]
        if (REPO / "prompts").is_dir():
            spelling_targets.extend(sorted((REPO / "prompts").glob("*.md")))
        if NOTES_DIR.is_dir():
            spelling_targets.extend(sorted(NOTES_DIR.glob("*.md")))
        if (REPO / "dist" / "plain").is_dir():
            spelling_targets.extend(sorted((REPO / "dist" / "plain").glob("*/SKILL.md")))
        docs_dir = REPO / "docs"
        if docs_dir.is_dir():
            for doc in ["LAUNCH-CHECKLIST.md", "SPECIALIST-AUDIT-REPORT.md", "NEXT-ROUND-SCOPE.md"]:
                dp = docs_dir / doc
                if dp.is_file():
                    spelling_targets.append(dp)
        for sp_target in spelling_targets:
            if sp_target.is_file():
                sp_errs = check_australian_spelling(sp_target)
                if sp_errs:
                    for e in sp_errs:
                        print(f"   error ({sp_target.name}): {e}")
                    all_errors.extend(sp_errs)

        prompt_errs = check_prompts()
        if prompt_errs:
            for e in prompt_errs:
                print(f"   error: {e}")
            all_errors.extend(prompt_errs)

        dist_errs = check_workbench_and_plain_dist()
        if dist_errs:
            for e in dist_errs:
                print(f"   error: {e}")
            all_errors.extend(dist_errs)

        social_errs = check_social_preview()
        if social_errs:
            for e in social_errs:
                print(f"   error (social-preview): {e}")
            all_errors.extend(social_errs)

        svg_bound_errs, svg_status_msg = check_svg_boundaries()
        print(f"{svg_status_msg}")
        if svg_bound_errs:
            for e in svg_bound_errs:
                print(f"   error: {e}")
            all_errors.extend(svg_bound_errs)

        fd_errs, fd_status_msg = check_front_door(require=args.require_front_door)
        print(f"{fd_status_msg}")
        if fd_errs:
            for e in fd_errs:
                print(f"   error: {e}")
            all_errors.extend(fd_errs)

        note_errs = check_notes()
        if note_errs:
            for e in note_errs:
                print(f"   error: {e}")
            all_errors.extend(note_errs)

        read_errs, metrics = check_all_readability(args.verbose)
        if args.verbose or read_errs:
            print("\nReadability Metrics:")
            for p, (fkgl, asl, words, sents) in metrics.items():
                print(f"  {p:35}: FKGL={fkgl:5.2f} (<=6.5), ASL={asl:5.2f} (<=18.0), Words={words:4d}, Sents={sents:3d}")
        if read_errs:
            for e in read_errs:
                print(f"   error: {e}")
            all_errors.extend(read_errs)

    if all_errors:
        print(f"\nCompleted with {len(all_errors)} error(s).")
        sys.exit(1)
    else:
        print("\nAll standalone skills and documentation checks passed with 0 errors.")
        sys.exit(0)


if __name__ == "__main__":
    main()
