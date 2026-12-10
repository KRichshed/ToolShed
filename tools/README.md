# Verification Tools

Automated checks and builders that keep ToolShed's skills, plain-text variants, Workbench, SVG cards, and newcomer guides honest, readable, and accessible.

## Running the checks

Build the plain-text skills (`dist/plain/`) and static Workbench (`site/index.html`):

```bash
python3 tools/build_dist.py
python3 tools/build_dist.py --check
```

Run the main checker from the repository root:

```bash
python3 tools/check_skills.py
```

Run the companion test suites:

```bash
python3 -m unittest discover -s tools -p "test_*.py" -v
```

## What `registry.yaml`, `build_dist.py`, and `check_skills.py` do

1. **Registry & parity (`tools/registry.yaml`):** Holds the canonical version, byte limits, icon lexicon, and drift-prevention rules synced across `SKILL.md`, `README.md`, `CHECKS.md`, and `notes/*.md`.
2. **Generated variants (`tools/build_dist.py`):** Compiles deterministic zero-emoji builds under `dist/plain/` and embeds fresh JSON + SHA-256 manifest data into `site/index.html`.
3. **Frontmatter, portability & boundaries:** Checks every `skills/*/SKILL.md` file has valid frontmatter, Level 1 Operator autonomy boundaries, `## Hard stops` within the first 1,500 bytes, `## Handoffs` last, total size at or below 8,000 bytes, and approved icon rules.
4. **Readability, spelling, privacy & visuals:** Verifies READMEs, `CHECKS.md`, prompts, and companion notes sit at or below Flesch-Kincaid Grade 6.5, use Australian spelling, contain zero banned words or personal local paths/emails, and follow KRichshed v2 contrast (`>= 4.5:1`), `EXAMPLE` labelling, and SVG text bounds.
