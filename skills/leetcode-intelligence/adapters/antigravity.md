# Platform Adapter: Google Antigravity & Antigravity CLI

## Discovery & Installation

- **Workspace:** `<workspace>/.agents/skills/leetcode-intelligence/SKILL.md`
- **Global / Cross-Runtime:** `~/.agents/skills/leetcode-intelligence/SKILL.md` (Windows: `C:\Users\<USER>\.agents\skills\leetcode-intelligence\`)
- **Explicit registration:** Optional `skills.json` entry if stored outside default discovery roots.

Antigravity uses progressive disclosure: only `name` and `description` load initially; `SKILL.md` loads when matched or invoked (`/leetcode-intelligence`), and `references/*.md` load via `read_file` only when a branch needs them.

## Capability Mapping

| Core Feature | Antigravity Capability | Notes |
|---|---|---|
| Progressive file loading | `read_file` | Load only matching `references/*.md` files per turn. |
| Learner pattern memory | `run_command` (`scripts/learner_memory.py`) | Persist `.leetcode-intelligence/learner-memory.json` locally in workspace when authorized; never fabricate memory. |
| Verified YouTube references | `tavily_search` / `search_web` | Search and verify real video titles/URLs before citing; warn before coding timestamps if coaching. |
| Visual diagrams & animations | `scripts/render_visual.py`, `image-generator`, `figma` MCP, `manim-video` | Generate SVG/HTML animations via `render_visual.py` (stdlib); invoke `image-generator`/`figma` (`generate_diagram`)/`manim` only when verified active & authorized. |
| Complex multi-pattern checks | `invoke_subagent` (optional) | Use at most 1–2 subagents on genuinely hard/ambiguous problems; keep `quick`, `coach`, and `review` inline. |
| Local code verification | `run_command` (sandboxed) | Run `scripts/run_local_test.py` ONLY on user-provided local files when requested; never run untrusted problem snippets. |
| Session continuity | `save state` / `resume from:` | Use the stateless state block whenever workspace file persistence isn't used. |

## Fallback Behavior

If web search, image/video tools, subagents, or shell execution are restricted or disabled, run inline in a single pass using ASCII/Mermaid flowcharts, trace tables, notepad steps, and `save state` / `resume from:`, stating clearly that verification was static and searches/media were not rendered externally.
