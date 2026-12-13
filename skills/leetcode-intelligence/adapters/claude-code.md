# Platform Adapter: Claude Code & Claude Skills

## Discovery & Installation

- **Personal skill (all projects):** `~/.claude/skills/leetcode-intelligence/`
- **Project skill (git-shared):** `<project-root>/.claude/skills/leetcode-intelligence/`
- **Cross-agent path:** `~/.agents/skills/leetcode-intelligence/` (when installed via `npx skills`)

Claude Code loads `name` + `description` at startup, reads `SKILL.md` on trigger (automatic or `/leetcode-intelligence`), and reads `references/*.md` on demand.

## Capability Mapping

| Core Feature | Claude Code Capability | Notes |
|---|---|---|
| Progressive file loading | `Read` | Load `references/*.md` only for the active branch. |
| Learner pattern memory | `Bash` (`scripts/learner_memory.py`) | Store `.leetcode-intelligence/learner-memory.json` in workspace when authorized; fall back to `save state` otherwise. |
| Visual diagrams & animations | `Bash` (`scripts/render_visual.py`) | Render offline `.svg` diagrams and interactive `.html` step-players; use `manim`/`ffmpeg` only if installed. |
| Verified YouTube references | Web search / MCP (if enabled) | Verify URLs before citing; otherwise give canonical channel search queries marked unverified offline. |
| Complex problem specialists | Subagents (when enabled) | Run only for hard/multi-pattern problems; avoid spawning subagents for `quick` or routine `coach` turns. |
| Local testing | `Bash` (permission-gated) | Run `scripts/run_local_test.py` only on user's local solution file with permission; never fabricate test results. |
| Claude.ai / Projects | Project Instructions + Knowledge | Paste `SKILL.md` body (omit YAML frontmatter) into Project Instructions; attach `references/*.md` as Project Knowledge. |

## Host Compatibility Notes

This skill intentionally avoids Claude-only shell substitutions (`${CLAUDE_SKILL_DIR}`, `${CLAUDE_PLUGIN_ROOT}`, `$ARGUMENTS`) so the exact same directory works across Claude Code, Codex, Gemini CLI, and Antigravity.

## Fallback Behavior

On Claude.ai chat without tool access, deliver inline notepad steps, Mermaid/ASCII flowcharts, trace tables, DS diagrams, language built-ins, and unverified channel search queries, using `save state` / `resume from:` for continuity.
