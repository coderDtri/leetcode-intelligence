<p align="center">
  <img src="assets/logo.jpg" alt="LeetCode Intelligence Logo" width="240" />
</p>

# LeetCode Intelligence (v4.0.0)

An open [Agent Skill](https://agentskills.io/specification) and multi-host plugin package that turns your AI assistant into a **Think-First DSA and LeetCode coach**. It asks, hints, and verifies so *you* solve the problem—never handing over solution code.

Works across **Claude Code**, **OpenAI Codex**, **Cursor**, **Gemini CLI**, **GitHub Copilot**, **Antigravity**, **ChatGPT**, **Gemini Gems**, and **Vertex AI**.

## Repository Layout

- [skills/leetcode-intelligence/SKILL.md](skills/leetcode-intelligence/SKILL.md) — Core skill definition, router, and non-negotiable policy (`references/`, `scripts/`, `data/`, `adapters/`)
- [skills/leetcode-intelligence/README.md](skills/leetcode-intelligence/README.md) — Skill architecture, commands, and evidence summary
- [skills/leetcode-intelligence/INSTALLATION.md](skills/leetcode-intelligence/INSTALLATION.md) — Universal install paths and local verification
- [LEETCODE_INTELLIGENCE_STANDALONE.md](LEETCODE_INTELLIGENCE_STANDALONE.md) — v4.0.0 standalone copy-paste prompts (Full, ChatGPT 1,500-char, Gemini Gems 2,500-char)
- [install-leetcode-intelligence.ps1](install-leetcode-intelligence.ps1) — Windows PowerShell installer for `.agents`, `.claude`, `.codex`, `.gemini`, `.cursor`, and `.copilot`
- `.claude-plugin/`, `.codex-plugin/`, `.antigravity-plugin/`, `.agent-plugin/` — Multi-host plugin manifests (`v4.0.0`)
- [skills/leetcode-intelligence/RESULTS.md](skills/leetcode-intelligence/RESULTS.md) & [skills/leetcode-intelligence/PROOF.md](skills/leetcode-intelligence/PROOF.md) — Executed checks and honest proof ledger

## Quick Install & Verify

```powershell
# Windows (installs into .agents, .claude, .codex, .gemini, .cursor, .copilot)
powershell -ExecutionPolicy Bypass -File .\install-leetcode-intelligence.ps1
```

```bash
# Validate budgets, router, data, eval suite, versions, standalone prompts, and plugin manifests
python skills/leetcode-intelligence/scripts/validate_skill.py
python -m unittest discover -s skills/leetcode-intelligence/tests -p "test_*.py" -v
```

See [SECURITY.md](SECURITY.md) and [LICENSE](LICENSE) for security and license details.
