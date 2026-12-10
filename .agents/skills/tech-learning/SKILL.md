---
name: tech-learning
description: >-
  Practice and learning sessions for technical skills: theory cards, coding
  exercises and pattern problems, with spaced repetition, a streak and code
  review, plus deep dives into a topic from a source the user brings. Use when
  the user says "daily practice", "today's session", "let's practise", asks for
  their streak or progress, wants a deep dive into a topic, wants to save
  something to learn later, find what they saved on a topic or for the time
  they have, or sort their learning backlog, wants a problem they
  solved elsewhere to count, wants something they watched or read on their own
  to be logged, wants to set up a course of their own or change
  the days or the shape of their sessions, wants to add tasks, make, refine or
  split a card, import Anki cards, or wants to change the tool itself or
  save an idea for improving it.
argument-hint: "[daily | progress | study | backlog | setup | add | anki | triage | develop]"
---

# tech-learning: router

Find the project root: walk up from this file to the directory that contains both `AGENTS.md` and `modes/`. Resolve every path against it.

1. Read `AGENTS.md`. It holds the hard rules, the commands and the table of modes.
2. If `profile/learner.md` or `profile/HANDOFF.md` exists, read it.
3. Read `modes/_tutor.md`.
4. Pick the mode from the argument (the name of a mode file) or from the user's words, using the "Modes" table in `AGENTS.md`, and follow its file. With no argument it is `modes/daily.md`. If the script answers "No course is in use yet", the person is new: start with `modes/setup.md`, "First run".

This file exists in two places with the same content: `.claude/skills/tech-learning/` for Claude Code and `.agents/skills/tech-learning/` for other agents. Change both together. A test checks that they match.
