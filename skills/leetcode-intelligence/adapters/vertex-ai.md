# Platform Adapter: Vertex AI (Gemini Enterprise Agent Platform)

## System Instructions Integration

Vertex AI (via the official `google-genai` SDK with `vertexai=True`) accepts `SKILL.md` directly via `GenerateContentConfig(system_instruction=...)`. For single-call or stateless API deployments, inline `SKILL.md` (body only) and attach selected `references/*.md` sections (e.g., `language-utilities.md`, `visual-media.md`, `learner-memory.md`) needed for your workload.

### Verified Python Wiring (`google-genai`)

```python
from pathlib import Path
from google import genai
from google.genai import types

def load_skill_body(skill_path: Path) -> str:
    text = skill_path.read_text(encoding="utf-8")
    if text.startswith("---"):
        _, _, body = text.split("---", 2)
        return body.strip()
    return text.strip()

client = genai.Client(
    vertexai=True,
    project="YOUR_GCP_PROJECT",
    location="global",
)

system_prompt = "\n\n".join(
    [
        load_skill_body(Path("SKILL.md")),
        Path("references/visual-media.md").read_text(encoding="utf-8"),
        Path("references/language-utilities.md").read_text(encoding="utf-8"),
    ]
)

response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents="Explain Container With Most Water in C++ using state tables and built-ins.",
    config=types.GenerateContentConfig(
        system_instruction=system_prompt,
    ),
)
```

## Multi-Agent & Tool Notes

- **Stateless API usage:** Maintain conversation history in `contents` or pass `save state` / `resume from:` blocks (including learner pattern memory & preferred learning styles) between requests.
- **Orchestrated agents (ADK / Agent Platform):** Bind `SKILL.md` to the primary mentor agent; attach `references/*.md` as retrieval/reference tools when `explain` or `orchestration` modes are needed, enable search grounding if verified YouTube URLs are desired, and keep code execution disabled for untrusted problem snippets.
- **Fallback:** If no subagents, search, or media-generation tools are configured, all modes (`quick`, `coach`, `review`, `explain`, `drill`, `mock`, `integrity`) run cleanly inside a single `generate_content` call using inline ASCII/Mermaid diagrams, tables, notepad steps, and channel search queries.
