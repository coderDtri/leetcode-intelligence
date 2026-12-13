# Installation & Invocation

`leetcode-intelligence` follows the open [Agent Skills specification](https://agentskills.io/specification), so the same folder works across CLI coding agents and web/API platforms.

## 1. Universal CLI Path (Antigravity, Codex, Claude, Cursor, Gemini CLI, Copilot)

Place or symlink the folder in your universal skills directory:

- **Windows:** `C:\Users\<USER>\.agents\skills\leetcode-intelligence\`
- **macOS / Linux:** `~/.agents/skills/leetcode-intelligence/`
- **Project-scoped (team git repo):** `<repo-root>/.agents/skills/leetcode-intelligence/`

Clone straight into the skills directory (the folder name must stay `leetcode-intelligence`):

```bash
git clone https://github.com/coderDtri/leetcode-intelligence ~/.agents/skills/leetcode-intelligence
```

Or download `leetcode-intelligence-skill-<version>.zip` from the Releases page and unzip it into the same place.

Once published to a Git repository, anyone can also install via:

```bash
npx skills add coderDtri/leetcode-intelligence --skill leetcode-intelligence -g -y
```

### How to Invoke by Tool

| Platform | Discovery Path | Explicit Invocation | Details |
|---|---|---|---|
| **Antigravity / CLI** | `.agents/skills/leetcode-intelligence/` | `/leetcode-intelligence` or auto-matched | [adapters/antigravity.md](adapters/antigravity.md) |
| **Claude Code** | `~/.claude/skills/leetcode-intelligence/` or `.claude/skills/` | `/leetcode-intelligence` or auto-matched | [adapters/claude-code.md](adapters/claude-code.md) |
| **OpenAI Codex** | `~/.agents/skills/leetcode-intelligence/` or `.agents/` | `$leetcode-intelligence` or `/skills` | [adapters/codex.md](adapters/codex.md) |
| **Cursor IDE** | `~/.cursor/skills/leetcode-intelligence/` or `.cursor/skills/` | Auto-matched or `.cursor/rules/` | [adapters/cursor.md](adapters/cursor.md) |
| **GitHub Copilot** | `~/.copilot/skills/leetcode-intelligence/` or `.agents/skills/` | Auto-matched in Copilot Chat / CLI | Copy or clone the folder there |
| **Gemini CLI** | `~/.agents/skills/leetcode-intelligence/` or `~/.gemini/skills/` | `/skills` or auto-matched | [adapters/gemini.md](adapters/gemini.md) |
| **Gemini Gems** | Gem Instructions (paste compact adapter) | Open your Gem | [adapters/gemini.md](adapters/gemini.md) |
| **ChatGPT** | Skills picker, Custom GPT, or Custom Instructions | Select skill / start chat | [adapters/chatgpt.md](adapters/chatgpt.md) |
| **Vertex AI** | `GenerateContentConfig(system_instruction=...)` | Pass `SKILL.md` + needed `references/*.md` | [adapters/vertex-ai.md](adapters/vertex-ai.md) |

## 2. Verify Installation Locally

Run from the skill directory (use `python3` on macOS/Linux if `python` is not aliased):

```bash
# On a runtime zip install (tests/test_*.py and evals/dev|holdout are omitted from the release zip):
python scripts/validate_skill.py --runtime-only
python scripts/problem_map.py validate

# On a full git clone (runs all budgets, router, eval suite, and unit tests):
python scripts/validate_skill.py
python -m unittest discover -s tests -p "test_*.py" -v
```

This verifies frontmatter compliance, the v4 budgets (120 lines, 1,500 estimated tokens, 600-character description, 150-line references, two files per mode), router and `MODE_FILES` consistency, duplicate-rule detection, data integrity, version sync, links, adapter snippet sizes, and (on a git clone) the full eval suite shape and unit tests.

Optional: `python scripts/eval_runner.py --provider fixtures --no-write` replays authored reference responses through the graders (no model involved).
