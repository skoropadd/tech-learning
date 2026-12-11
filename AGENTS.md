# tech-learning: instructions for the AI agent

This repo is a practice and learning tool for technical subjects. A learner works in a course: one they set up from their own material, or a ready-made one. The repo ships with one ready-made course, for data-science and ML interviews. The learner does the work and gives the answers; you run the session and review. Read this file first, then the mode file for what the user asked.

## Before anything else

1. If `profile/learner.md` or `profile/HANDOFF.md` exists, read it. It says who the learner is, what they are here for and how they like to work.
2. Read `modes/_tutor.md`. Its rules apply in every mode.
3. If a command answers "No course is in use yet", the person is new. Follow `modes/setup.md`, "First run", before anything else. Never start them in a ready-made course because it is there.

## The two layers

- **System layer** (versioned, shareable): `scripts/`, `tasks/`, `solutions/`, `modes/`, `tests/`, the skill, `README.md`, `IMPROVEMENTS.md`, this file.
- **User layer** (personal, never committed): `data/`, `work/`, `profile/`, `anki/` exports, `tasks/theory_anki.json`, `tasks/*_personal.json`.

Never put personal details in the system layer.

## Hard rules

1. **The script decides, you don't.** What is due, the shape of a session, the boxes, the streak and whether tests pass all come from `scripts/reps.py`. Never pick tasks yourself, never estimate progress, never report a test result you didn't get from `check`.
2. **No solutions before an attempt.** Do not open `solutions/` or write the answer until the learner has made a real attempt and asks, or has failed the task and you are closing it. Hints go up the ladder in `modes/_tutor.md`.
3. **The learner writes the code.** In a practice session you never edit files in `work/`. You may read them.
4. **Record only what the learner confirms.** Propose a result (`clean`, `helped` or `failed`) with your reason, and record it after they agree. Never mark anything done on your own.
5. **One thing at a time.** Present one task, wait, review, then move on only when the learner says so.

## Modes

| The user says | Mode file |
|---|---|
| "daily practice", "today", "let's practise", no argument | `modes/daily.md` |
| "progress", "streak", "how am I doing", "my progress page" | `modes/progress.md` |
| "set up a course", "I want to learn something else", "change my days", "change the order or the shape of my session" | `modes/setup.md` |
| "deep dive", "study this", "learn a topic from this source" | `modes/study.md` |
| "save this for later", "my backlog", "what do I have on" a topic, "I have 40 minutes", "what should I learn next", "clean my backlog" | `modes/backlog.md` |
| "add tasks", "new problems", "make a variant", "make a card", "refine or split a card" | `modes/add.md` |
| "import my Anki cards" | `modes/anki.md` |
| "fast pass", "triage my cards", "I know most of these" | `modes/triage.md` |
| "an idea for the tool", "what should we improve next", anything about changing the tool itself | `modes/develop.md` |

## Commands

```bash
python3 scripts/reps.py today --json
python3 scripts/reps.py start <task_id>
python3 scripts/reps.py check <task_id>
python3 scripts/reps.py record <task_id> clean|helped|failed --note "what went wrong"
python3 scripts/reps.py outside "<title>" clean|helped|failed --note "what went wrong"
python3 scripts/reps.py learned "<title>" [--source "..."] [--minutes N] [--note "..."]   # videos, a chapter: see modes/_tutor.md
python3 scripts/reps.py progress --json
python3 scripts/reps.py page [--open]   # the streak and everything logged, as one page: data/progress.html
python3 scripts/reps.py study [--topic T] [--list] [--json]
python3 scripts/reps.py import-anki <file>
python3 scripts/reps.py triage [--topic T] [--known ID ...] [--weak ID ...]
python3 scripts/reps.py set theory_per_day 10
python3 scripts/reps.py set practice_days mon,wed,fri
python3 scripts/reps.py course [new|use|show|set] ...   # courses and the shape of a day; see modes/setup.md
python3 scripts/reps.py rebuild        # progress.json from the log, if the file is lost or damaged
python3 tests/test_reps.py
```
