#!/usr/bin/env bash
set -euo pipefail

# ToolShed Skills Installer
# Installs standalone skills into Claude Code, universal .agents/skills,
# or specific AI coding tools with safe backup, dry-run, plain-text, and remove support.

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

ALL_SKILLS=()
ALL_SKILL_COUNT=0
for skill_md in "${SCRIPT_DIR}"/*/SKILL.md; do
  [[ -f "$skill_md" ]] || continue
  ALL_SKILLS+=("$(basename "$(dirname "$skill_md")")")
  ALL_SKILL_COUNT=$((ALL_SKILL_COUNT + 1))
done

if [[ "$ALL_SKILL_COUNT" -eq 0 ]]; then
  echo "Error: No skills found under ${SCRIPT_DIR}/*/SKILL.md" >&2
  exit 1
fi

TOOL="claude"
CUSTOM_TARGET=""
GLOBAL=0
DRY_RUN=0
REMOVE=0
PLAIN=0
SELECTED_SKILLS=()
SELECTED_COUNT=0

usage() {
  cat <<EOF
ToolShed Skills Installer

Usage:
  ./skills/install-skills.sh [options]

Options:
  --tool TOOL       Target tool: claude (default), agents, codex, cursor,
                    gemini, antigravity, opencode, or all (.claude + .agents)
  --global          Install into your home directory instead of current folder
  --target DIR      Install directly into a custom folder DIR
  --plain           Install emoji-free versions from dist/plain/ as SKILL.md
  --skill NAME      Install or remove a specific skill (repeatable)
  --dry-run         Preview actions without changing files
  --remove          Remove installed ToolShed skills from target folder(s)
  -h, --help        Show this help text

Available skills: ${ALL_SKILLS[*]}
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --global)
      GLOBAL=1
      shift
      ;;
    --tool)
      if [[ $# -lt 2 ]]; then
        echo "Error: --tool requires a value." >&2
        exit 1
      fi
      TOOL="$2"
      shift 2
      ;;
    --target)
      if [[ $# -lt 2 ]]; then
        echo "Error: --target requires a folder path." >&2
        exit 1
      fi
      CUSTOM_TARGET="$2"
      shift 2
      ;;
    --plain)
      PLAIN=1
      shift
      ;;
    --skill)
      if [[ $# -lt 2 ]]; then
        echo "Error: --skill requires a skill folder name." >&2
        exit 1
      fi
      seen=0
      if [[ "$SELECTED_COUNT" -gt 0 ]]; then
        for existing in "${SELECTED_SKILLS[@]}"; do
          if [[ "$existing" == "$2" ]]; then
            seen=1
            break
          fi
        done
      fi
      if [[ "$seen" -eq 0 ]]; then
        SELECTED_SKILLS+=("$2")
        SELECTED_COUNT=$((SELECTED_COUNT + 1))
      fi
      shift 2
      ;;
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    --remove|--uninstall)
      REMOVE=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown option: $1 (run with --help for usage)" >&2
      exit 1
      ;;
  esac
done

SKILLS=()
if [[ "$SELECTED_COUNT" -gt 0 ]]; then
  for wanted in "${SELECTED_SKILLS[@]}"; do
    found=0
    for avail in "${ALL_SKILLS[@]}"; do
      if [[ "$wanted" == "$avail" ]]; then
        found=1
        break
      fi
    done
    if [[ "$found" -eq 0 ]]; then
      echo "Error: Unknown skill '${wanted}'. Available: ${ALL_SKILLS[*]}" >&2
      exit 1
    fi
    SKILLS+=("$wanted")
  done
else
  SKILLS=("${ALL_SKILLS[@]}")
fi

TARGET_DIRS=()
if [[ -n "$CUSTOM_TARGET" ]]; then
  TARGET_DIRS=("$CUSTOM_TARGET")
else
  case "$TOOL" in
    claude)
      if [[ "$GLOBAL" -eq 1 ]]; then
        TARGET_DIRS=("${HOME}/.claude/skills")
      else
        TARGET_DIRS=("$(pwd)/.claude/skills")
      fi
      ;;
    agents)
      if [[ "$GLOBAL" -eq 1 ]]; then
        TARGET_DIRS=("${HOME}/.agents/skills")
      else
        TARGET_DIRS=("$(pwd)/.agents/skills")
      fi
      ;;
    codex)
      if [[ "$GLOBAL" -eq 1 ]]; then
        TARGET_DIRS=("${HOME}/.codex/skills")
      else
        TARGET_DIRS=("$(pwd)/.codex/skills")
      fi
      ;;
    cursor)
      if [[ "$GLOBAL" -eq 1 ]]; then
        TARGET_DIRS=("${HOME}/.cursor/skills")
      else
        TARGET_DIRS=("$(pwd)/.cursor/skills")
      fi
      ;;
    gemini)
      if [[ "$GLOBAL" -eq 1 ]]; then
        TARGET_DIRS=("${HOME}/.gemini/skills")
      else
        TARGET_DIRS=("$(pwd)/.gemini/skills")
      fi
      ;;
    antigravity)
      if [[ "$GLOBAL" -eq 1 ]]; then
        TARGET_DIRS=("${HOME}/.gemini/antigravity/skills")
      else
        TARGET_DIRS=("$(pwd)/.agent/skills")
      fi
      ;;
    opencode)
      if [[ "$GLOBAL" -eq 1 ]]; then
        TARGET_DIRS=("${HOME}/.config/opencode/skills")
      else
        TARGET_DIRS=("$(pwd)/.opencode/skills")
      fi
      ;;
    all)
      if [[ "$GLOBAL" -eq 1 ]]; then
        TARGET_DIRS=("${HOME}/.claude/skills" "${HOME}/.agents/skills")
      else
        TARGET_DIRS=("$(pwd)/.claude/skills" "$(pwd)/.agents/skills")
      fi
      ;;
    *)
      echo "Error: Unknown --tool '${TOOL}'. Expected: claude, agents, codex, cursor, gemini, antigravity, opencode, or all." >&2
      exit 1
      ;;
  esac
fi

TIMESTAMP="$(date +%Y%m%d-%H%M%S)"

if [[ "$REMOVE" -eq 1 ]]; then
  for TARGET_DIR in "${TARGET_DIRS[@]}"; do
    echo "Removing ToolShed skills from: ${TARGET_DIR}"
    for skill in "${SKILLS[@]}"; do
      dest="${TARGET_DIR}/${skill}"
      if [[ -d "$dest" ]]; then
        if [[ "$DRY_RUN" -eq 1 ]]; then
          echo "  [dry-run] Would remove ${dest}"
        else
          rm -rf "$dest"
          echo "  Removed ${skill}"
        fi
      else
        echo "  Skipped ${skill} (not present)"
      fi
    done
  done
  exit 0
fi

for skill in "${SKILLS[@]}"; do
  src="${SCRIPT_DIR}/${skill}"
  if [[ ! -f "${src}/SKILL.md" ]]; then
    echo "Error: Missing ${src}/SKILL.md" >&2
    exit 1
  fi
  if [[ "$PLAIN" -eq 1 ]]; then
    plain_src="${REPO_ROOT}/dist/plain/${skill}/SKILL.md"
    if [[ ! -f "$plain_src" ]]; then
      echo "Error: Missing ${plain_src}. Run: python3 tools/build_dist.py" >&2
      exit 1
    fi
  fi
done

for TARGET_DIR in "${TARGET_DIRS[@]}"; do
  echo "Installing ToolShed skills into: ${TARGET_DIR}"
  if [[ "$DRY_RUN" -eq 0 ]]; then
    mkdir -p "$TARGET_DIR"
  else
    echo "  [dry-run] Would ensure folder exists: ${TARGET_DIR}"
  fi

  for skill in "${SKILLS[@]}"; do
    src="${SCRIPT_DIR}/${skill}"
    dest="${TARGET_DIR}/${skill}"

    if [[ -d "$dest" ]]; then
      backup="${dest}.backup-${TIMESTAMP}"
      if [[ "$DRY_RUN" -eq 1 ]]; then
        echo "  [dry-run] Found existing ${skill}; would back up to ${backup}"
      else
        mv "$dest" "$backup"
        echo "  Backed up existing ${skill} to $(basename "$backup")"
      fi
    fi

    if [[ "$DRY_RUN" -eq 1 ]]; then
      if [[ "$PLAIN" -eq 1 ]]; then
        echo "  [dry-run] Would copy ${skill} (plain SKILL.md from dist/plain) -> ${dest}"
      else
        echo "  [dry-run] Would copy ${skill} -> ${dest}"
      fi
    else
      mkdir -p "$dest"
      cp -R "${src}/." "$dest/"
      if [[ "$PLAIN" -eq 1 ]]; then
        cp "${REPO_ROOT}/dist/plain/${skill}/SKILL.md" "${dest}/SKILL.md"
        echo "  Installed ${skill} (plain)"
      else
        echo "  Installed ${skill}"
      fi
    fi
  done
done

echo ""
echo "Done. Installed skills: ${SKILLS[*]}"
if [[ "$PLAIN" -eq 1 ]]; then
  echo "Mode: plain (zero emojis, sourced from dist/plain/)"
fi
echo "To remove them later, run: ./skills/install-skills.sh --remove --target \"${TARGET_DIRS[0]}\""
