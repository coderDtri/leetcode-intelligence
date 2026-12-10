# Platform Adapter: Cursor IDE

## Discovery & Installation

Cursor discovers Agent Skills in `<workspace>/.cursor/skills/leetcode-intelligence/` and `<workspace>/.agents/skills/leetcode-intelligence/` (plus personal `$HOME/.cursor/skills/leetcode-intelligence/` and `$HOME/.agents/skills/leetcode-intelligence/`).

- On Windows, run `powershell -ExecutionPolicy Bypass -File .\install-leetcode-intelligence.ps1 -Targets cursor` from the export directory.
- Alternatively, attach `SKILL.md` body as a `.cursor/rules/leetcode-intelligence.mdc` rule (`alwaysApply: false`, matching DSA/LeetCode contexts).

## Capability Mapping

| Core Feature | Cursor Capability | Notes |
|---|---|---|
| Progressive file loading | File read tools | Reads `SKILL.md` on trigger and `references/*.md` on demand. |
| Learner pattern memory | Terminal + `scripts/learner_memory.py` | Stores `.leetcode-intelligence/learner-memory.json` in workspace when authorized; falls back to `save state`. |
| Visual diagrams & animations | Terminal + `scripts/render_visual.py` | Generates `.svg` and interactive `.html` step-players via Python 3 stdlib. |
| Verified YouTube / editorial refs | Web search / MCP (if enabled) | Verify URLs/titles first; never invent links when offline. |

## Fallback Behavior

If terminal execution or web search is disabled, operate strictly on pasted problems/code using inline notepad steps, Mermaid/ASCII flowcharts, trace tables, DS diagrams, and `save state` / `resume from:`.
