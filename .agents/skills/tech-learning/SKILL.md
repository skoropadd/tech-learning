---
name: tech-learning
description: >-
  Practice and learning sessions for technical skills: theory cards, coding
  exercises and pattern problems, with spaced repetition, a streak and code
  review, plus deep dives into a topic from a source the user brings. Use when
  the user says "daily practice", "today's session", "let's practise", asks for
  their streak or progress, wants a deep dive into a topic, wants to save
  something to learn later or sort their learning backlog, wants to add tasks,
  make, refine or split a card, import Anki cards, or wants to change the tool
  itself.
argument-hint: "[daily | progress | study | backlog | add | anki | triage | develop]"
---

# tech-learning: router

Find the project root: walk up from this file to the directory that contains both `AGENTS.md` and `modes/`. Resolve every path against it.

1. Read `AGENTS.md`.
2. If `profile/HANDOFF.md` exists, read it.
3. Read `modes/_tutor.md`.
4. Pick the mode from the argument or the user's words, and follow its file:

| Input | Mode file |
|---|---|
| empty, `daily`, "daily practice", "today" | `modes/daily.md` |
| `progress`, "streak", "how am I doing" | `modes/progress.md` |
| `study`, "deep dive", "study this", "learn a topic from this source" | `modes/study.md` |
| `backlog`, "save this for later", "what should I learn next", "clean my backlog" | `modes/backlog.md` |
| `add`, "new tasks", "make a variant", "make a card", "refine or split a card" | `modes/add.md` |
| `anki`, "import my cards" | `modes/anki.md` |
| `triage`, "fast pass", "I know most of these cards" | `modes/triage.md` |
| `develop`, anything about changing the tool | `modes/develop.md` |

The hard rules in `AGENTS.md` apply in every mode: the script decides what is due, no solutions before an attempt, the learner writes the code, and nothing is recorded without their agreement.

The card bank grows from the sessions. In any mode, when a conversation shows a gap that no card covers, or a card turns out to need rewording or splitting, propose the card or the fix and make it only on a yes. The details are in `modes/_tutor.md` and `modes/add.md`.
