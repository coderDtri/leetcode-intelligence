# Installation & Invocation

`leetcode-intelligence` follows the open [Agent Skills specification](https://agentskills.io/specification), so the same folder works across CLI coding agents and web/API platforms.

## 1. Universal CLI Path (Antigravity, Codex, Claude, Cursor, Gemini CLI, Copilot)

Place or symlink the folder in your universal skills directory:

- **Windows:** `C:\Users\<USER>\.agents\skills\leetcode-intelligence\`
- **macOS / Linux:** `~/.agents/skills/leetcode-intelligence/`
- **Project-scoped (team git repo):** `<repo-root>/.agents/skills/leetcode-intelligence/`

On Windows from the export directory, run:

```powershell
powershell -ExecutionPolicy Bypass -File .\install-leetcode-intelligence.ps1 -Targets agents,claude,codex,gemini,cursor,copilot
```

Once published to a Git repository, anyone can also install via:

```bash
npx skills add <owner/repo> --skill leetcode-intelligence -g -y
```

### How to Invoke by Tool

| Platform | Discovery Path | Explicit Invocation | Details |
|---|---|---|---|
| **Antigravity / CLI** | `.agents/skills/leetcode-intelligence/` | `/leetcode-intelligence` or auto-matched | [adapters/antigravity.md](adapters/antigravity.md) |
| **Claude Code** | `~/.claude/skills/leetcode-intelligence/` or `.claude/skills/` | `/leetcode-intelligence` or auto-matched | [adapters/claude-code.md](adapters/claude-code.md) |
| **OpenAI Codex** | `~/.agents/skills/leetcode-intelligence/` or `.agents/` | `$leetcode-intelligence` or `/skills` | [adapters/codex.md](adapters/codex.md) |
| **Cursor IDE** | `~/.cursor/skills/leetcode-intelligence/` or `.cursor/skills/` | Auto-matched or `.cursor/rules/` | [adapters/cursor.md](adapters/cursor.md) |
| **GitHub Copilot** | `~/.copilot/skills/leetcode-intelligence/` or `.agents/skills/` | Auto-matched in Copilot Chat / CLI | Copy folder via installer (`-Targets copilot`) |
| **Gemini CLI** | `~/.agents/skills/leetcode-intelligence/` or `~/.gemini/skills/` | `/skills` or auto-matched | [adapters/gemini.md](adapters/gemini.md) |
| **Gemini Gems** | Gem Instructions (paste compact adapter) | Open your Gem | [adapters/gemini.md](adapters/gemini.md) |
| **ChatGPT** | Skills picker, Custom GPT, or Custom Instructions | Select skill / start chat | [adapters/chatgpt.md](adapters/chatgpt.md) |
| **Vertex AI** | `GenerateContentConfig(system_instruction=...)` | Pass `SKILL.md` + needed `references/*.md` | [adapters/vertex-ai.md](adapters/vertex-ai.md) |

## 2. Verify Installation Locally

Run the bundled validator and test suite from the skill directory (use `python3` on macOS/Linux if `python` is not aliased):

```bash
python scripts/validate_skill.py
python -m unittest discover -s tests -p "test_*.py" -v
```

This verifies `SKILL.md` YAML frontmatter compliance, `name` vs. directory match, line/character budgets, zero Claude-only shell variable leaks, intact internal links, `tests/evals.json` structure, script syntax, compact adapter character budgets, and deterministic behavior of `learner_memory.py`, `render_visual.py`, and `run_local_test.py`.
