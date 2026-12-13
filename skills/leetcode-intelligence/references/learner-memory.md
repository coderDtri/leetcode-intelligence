# Learner Cognitive & Pattern Memory

Load this guide when capturing or applying what patterns the user understands easily/deeply, how they learn fastest, or when running `scripts/learner_memory.py` / `save state` / `resume from:`.

## 1. What Learner Memory Tracks

Track **both** pattern mastery and **how** the learner comprehends ideas deeply:

| Field | Values / Meaning | Purpose |
|---|---|---|
| `preferred_language` | `python`, `cpp`, `java`, `javascript`, `typescript`, `go`, `rust`, `csharp` | Tailor built-in utilities, memory/speed advice, and overflow guards. |
| `learning_modalities` | Ordered list: `state_tables`, `dry_run_tables`, `flowcharts`, `notepad_steps`, `ds_diagrams`, `animations`, `youtube_walkthroughs`, `analogy_first`, `formal_proof` | Lead every explanation with the formats that make concepts click fastest for this learner. |
| `patterns.<name>.level` | `0–5` mastery (`0` unfamiliar → `5` invariant & modified-constraint mastery) | Calibrate hint depth and drill difficulty. |
| `patterns.<name>.depth` | `surface`, `procedural`, `deep`, `intuitive` | Distinguish memorized syntax (`surface`) from genuine structural transfer (`deep`/`intuitive`). |
| `patterns.<name>.ease` | `easy`, `moderate`, `hard` | Identify patterns that come naturally vs. ones needing extra scaffolding. |
| `patterns.<name>.anchors` | Concrete mental anchors (e.g., `"DP clicks via 2D state tables"`, `"Two Sum frequency map"`) | Bridge unfamiliar patterns directly from what already makes sense. |
| `patterns.<name>.pitfalls` | Specific recurring bugs (`"forgets {0: 1} empty prefix"`, `"list.pop(0) in BFS"`, `"mid * mid overflow"`) | Pre-empt known failure modes early without lecturing. |

## 2. Adaptation Rules (How Memory Changes Mentoring)

1. **Bridge from `intuitive` / `deep` patterns first:** Never explain a hard pattern in isolation when the user already owns a cousin pattern (`references/problem-analysis.md` §6). Show *"Same core idea as `<strong pattern>`, except `<single invariant shift>`."*
2. **Match explanation shape to `learning_modalities`:**
   - Learner understands DP only via state tables? Start immediately with the **DP state-transition table** and dependency arrows (`↖ ↑ ←`), not prose paragraphs.
   - Learner prefers visual flow + scratchpad? Lead with **Notepad Steps + Flowchart + DS Diagram**.
   - Learner asks for video intuition? Pair the diagram with a **verified YouTube walkthrough** (`references/visual-media.md`).
3. **Avoid re-explaining mastered basics (with explicit-request tie-breaker):** Skip verbose brute-force walkthroughs on patterns rated `level >= 4` and `depth == intuitive`—jump straight to the key elimination invariant, constraint trap, or language edge. *Tie-breaker:* if the learner explicitly asks to compare approaches or start from basic, keep the basic intuition concise and compress Brute Force into 1 row of the comparison table rather than omitting it.
4. **Update memory on real signals only:** Update when the user explicitly states preferences/strengths, solves or breaks down a pattern in `debrief` / `teach me`, or reveals a recurring pitfall. Never raise `depth` on `"got it"` alone without a quick prediction check.

## 3. Persistence Modes & Honest Boundaries

### Mode A — Local CLI Persistence (`scripts/learner_memory.py`)

In CLIs with local filesystem and Python (`python` / `python3`) access (Antigravity, Claude Code, Codex, Cursor, Gemini CLI), store learner memory locally in `.leetcode-intelligence/learner-memory.json` (workspace-local by default) ONLY when local persistence is enabled/requested or workspace-scoped. Never transmit memory externally or claim persistence when no file was written.

```bash
# Show current learner profile & bridges
python scripts/learner_memory.py show --file .leetcode-intelligence/learner-memory.json

# Set language and preferred learning styles
python scripts/learner_memory.py set-prefs --file .leetcode-intelligence/learner-memory.json \
  --language cpp --styles state_tables notepad_steps flowcharts ds_diagrams

# Record pattern ease, depth, anchor, and pitfall
python scripts/learner_memory.py record-pattern --file .leetcode-intelligence/learner-memory.json \
  --pattern two-pointers --level 5 --ease easy --depth intuitive \
  --anchor "opposite ends contraction invariant"

# Recommend bridges (from strong patterns only) and modalities for a target pattern
python scripts/learner_memory.py recommend --file .leetcode-intelligence/learner-memory.json \
  --target-pattern sliding-window

# Export / import portable state block
python scripts/learner_memory.py export-state --file .leetcode-intelligence/learner-memory.json
```

### Mode B — Stateless Fallback (`save state` / `resume from:`)

In web UIs (ChatGPT, Gemini Gems) or read-only/fileless sessions:
- Keep preferences active across the current conversation.
- Never claim automatic cross-session persistence.
- Emit or restore via this exact `LEETCODE_INTELLIGENCE_STATE` block:

```text
LEETCODE_INTELLIGENCE_STATE
problem: <title, drill topic, or short summary>
language: <language or unknown>
pattern: <target pattern>
hint_level: <0-4>
learning_style: <comma-separated modalities, e.g. state_tables, flowcharts, notepad_steps>
strong_patterns: <patterns understood deeply/easily>
weak_patterns: <patterns needing extra visual/table scaffolding>
pattern_levels: <comma-separated pattern:0-5 pairs>
anchors: <optional semicolon-separated pattern=anchor pairs>
policy: <optional code_reveal=never|after_solve>
progress: <what the learner has derived or coded so far>
gaps: <unresolved misconception, pitfall, or edge case>
```

## 4. Progress, Review and Privacy (schema 4.0.0)

`scripts/progress.py` extends the same profile file with spaced review and logs. Old 3.x files migrate on first save (a `.bak-v3.0.0` copy is kept).

```bash
python scripts/progress.py record-attempt --pattern sliding-window --outcome solved --hint-level 1 --explained-back --predicted "O(n)" --actual "O(n)"
python scripts/progress.py due                    # patterns whose review date has arrived
python scripts/progress.py stats                  # independence score, prediction accuracy, reveals, due count
python scripts/progress.py log-mistake --pattern two-pointers --cause off-by-one --confirmed   # only after the learner agrees
python scripts/progress.py set-policy --code-reveal never    # or after_solve
python scripts/progress.py export-anki --out cards.tsv
python scripts/progress.py forget --yes           # deletes the profile and its backups
```

Rules: a level goes up only for an unaided solve with an explain-back; a reveal caps that pattern at level 2 until a transfer check succeeds; never claim persistence unless a file was written.
