# Pilot study kit (real-learner proof)

Software cannot supply this evidence. This kit lets a person collect it in two weeks.

## Design
- **Who:** 20 or more independent learners (not the authors), comfortable in one language, between "can solve easy problems" and "stuck on mediums".
- **When:** 14 days. Day 1 pre-test, days 2-13 normal practice with the skill, day 14 post-test.
- **Tests:** two sets of 6 problems of matched difficulty (pick from `data/problem-map.json` by tier and pattern; give set A before and set B after, counterbalanced across learners). 45 minutes each, no assistant.
- **Outcome:** *independent solve rate* (solved with no outside help) pre versus post, per learner. Secondary: minutes to first working idea, average hint level in practice sessions (`progress.py stats`).
- **Control (optional, strengthens the claim):** 20 more learners practise for 14 days with a plain assistant. Compare the changes.

## Consent text (adapt)
"This is a voluntary study of a study tool. We record your problem outcomes and optional feedback, with no personal identifiers beyond a learner code. You may stop at any time. Results may be published in aggregate."

## Data format
One CSV, one row per problem attempt: `learner_id,phase,problem_id,independent,hint_level,minutes` where `phase` is `pre` or `post`, `independent` is 0 or 1.

```bash
python scripts/pilot_analyze.py results.csv        # report
python scripts/pilot_analyze.py --demo demo.csv    # writes SYNTHETIC data, prints the report
```

## Feedback form (anonymous)
1. How often did the coach give you more than you wanted? (never ... often)
2. How often did it hold back when you needed more? (never ... often)
3. One moment it helped. One moment it annoyed you.
4. Would you keep using it? Why or why not?

## Success bar for claiming "10/10"
At least 20 learners, 100 sessions, a positive paired change with the sign-test p-value reported, and the raw CSV published. Until then say "pilot pending".
