# Platform Adapter: OpenAI Codex CLI

## Discovery & Installation

Codex scans `.agents/skills/` from the working directory up to the repository root, then `$HOME/.agents/skills/` (Windows: `C:\Users\<USER>\.agents\skills\`).

- **Explicit invocation:** Type `$leetcode-intelligence` or select via `/skills`.
- **Implicit invocation:** Matches `description` automatically when you paste a LeetCode problem, ask for visual/multimodal explanations, language built-ins, hints, or code review.

## Capability Mapping

| Core Feature | Codex Capability | Notes |
|---|---|---|
| Frontmatter compliance | Strict `name`, `description`, `license`, `metadata` | Matches `agentskills.io` & Codex requirements; no unsupported top-level fields or Claude-only tokens. |
| Progressive reference reading | Standard file read | Reads `references/*.md` only when branch demands it. |
| Learner memory & visuals | Sandboxed Python scripts | `scripts/learner_memory.py` (workspace JSON) and `scripts/render_visual.py` (SVG/HTML animations) use stdlib only. |
| Verified YouTube / tests | Web search / sandboxed shell (if enabled) | Never fabricate URLs or test outputs; run `scripts/run_local_test.py` only on user workspace files. |

## Fallback Behavior

Codex executes all modes (`quick`, `coach`, `review`, `explain`, `drill`, `mock`, `integrity`) inline in a single agent loop without requiring multi-agent tooling, degrading to inline ASCII/Mermaid diagrams and `save state` when offline or read-only.
