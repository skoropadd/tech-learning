# tech-learning

Daily practice for technical skills, run by Claude. You write the code by hand and answer from memory. The tutor reviews your work; it does not do it for you.

It ships with a bank for data-science and ML interviews. A deep-dive mode lets you learn any other topic from your own material, with the same cards and the same rules.

## Why

If an assistant writes most of your code, two skills fade: writing code from a blank file, and explaining an idea from memory. Interviews test exactly those two. Reading solutions and chatting with a model feels like learning, but neither brings them back. Repetition does: a short session on most days, where you do the work yourself and the things that went wrong come back until they don't.

## What is different

- **The tutor does not solve.** No solution before you have tried. When you are stuck you get a question that points at the gap, then the idea in words, and only then the line of code.
- **A script keeps score, not the AI.** It decides what is due today, runs the tests and counts the streak. Claude is not allowed to pick the tasks, judge a test run or estimate your progress.
- **It grows from your gaps.** What went wrong comes back sooner. When a follow-up question shows something no card covers, Claude proposes a card for it and adds it if you say yes.
- **Your data stays with you.** Progress, solutions and personal cards are plain files on your machine that git ignores.

## What a session looks like

One theory card, as an example:

```text
Claude   Card 2 of 5. First sentence is the answer.
         What goes wrong with a mutable default argument,
         e.g. def add(x, items=[]), and how do you fix it?

You      The values pile up from one call to the next.

Claude   Right, and you led with it. Two things are missing.
         The reason: the list is built once, when the function is
         defined, so every call shares it. And the fix: items=None,
         then make the list inside.
         I'd record this as "errors". Agree?

You      Yes.

Claude   Recorded. It comes back tomorrow.
```

A coding task works the same way. You write the solution in `work/`, the tests run, and the review covers correctness, edge cases, complexity and readability, in that order. Nothing is recorded until you agree with the result.

## Start

You need [Claude Code](https://claude.com/claude-code) and Python 3.9 or later. There is nothing to install: the script uses the standard library only.

1. Clone this repository and open the folder in Claude Code.
2. Say **"daily practice"**. Your progress starts empty, so the first session is all new material.
3. Make it yours. Say **"fast pass"** to sort out the cards you already know, and switch off the topics you don't need (see [Making the bank yours](#making-the-bank-yours)).
4. Learning something else? Say **"set up a course"**. You get a course of your own, with its own cards and its own shape of day (see [Your own course](#your-own-course-your-own-shape-of-day)).

## What you can say

| Say | What happens |
|---|---|
| "daily practice" | Today's session: a warm-up, theory cards, a coding task and a redo |
| "deep dive on" and a topic | You learn a topic from a source you bring, one unit per session |
| "save this for later" | A link or a file goes into your learning backlog, in one line |
| "clean my backlog" | You sort what you saved: next, parked or dropped |
| "count this", after solving something elsewhere | The problem is reviewed and logged, and it counts for your streak |
| "fast pass" | You sort the cards you haven't seen into known and weak, 15 at a time |
| "progress" | Your streak, the progress bars and the mistakes that repeat |
| "set up a course", "change my days", "the coding task first" | A course of your own, or your own days and order for a session |
| "add tasks" or "make a card" | The bank grows |
| "import my Anki cards" | An existing deck becomes theory cards |
| Anything about changing the tool | Claude changes it with you, and every script change gets a test |

## The daily session

This is the shape of the course the tool ships with. A session has a warm-up snippet, theory cards (five by default), one main task and one redo of a task that is due again. The main task follows the week:

| Day | Main task |
|---|---|
| Mon, Wed, Fri | A pattern problem |
| Tue | An OOP exercise |
| Thu | A find-the-bugs task |
| Fri | Plus one typed case card |
| Weekend | Optional |

You can stop after any item. Whatever was recorded counts, and the rest stays due. A coding task that comes back is done from a blank file again; your earlier solution is kept next to it.

Each result is `clean` (right first time), `errors` (got there with bugs or a hint) or `failed`. A clean item moves up a box and comes back later: after 1, 2, 4, 8 and 16 days. A failed one goes back to the first box.

How the cards and the warm-up are picked:

- The day opens with a new card. The cards that are due again follow it, then more new ones.
- A card that went wrong comes back before older reviews, so it is not left waiting behind a pile.
- New cards are mixed by topic weight: a topic with weight 3 gets three times the share of one with weight 1. Cards you marked weak come first.
- The mix changes every day, so a list you didn't finish doesn't replay.
- A warm-up that went wrong comes back when it is due. A clean one waits until every snippet has been seen once.

## Your own course, your own shape of day

A course is a set of cards and tasks plus the shape of a day. The tool ships with one, for data-science and ML interviews. Say **"set up a course"** to make your own, for a certification or a new language, say.

- A new course starts as cards and study units, nothing else. A warm-up, coding tasks by weekday, an "explain it in 90 seconds" card and a redo are switches you turn on.
- Your practice days are yours. A day off never breaks the streak.
- The order of a session is a setting too. "Put the coding task first" works for any course, the shipped one included.

```bash
python3 scripts/reps.py course                                   # your courses, and the one in use
python3 scripts/reps.py course new databricks --title "Databricks"
python3 scripts/reps.py course set databricks case daily         # explain something in 90 seconds, every day
python3 scripts/reps.py course set interview order main,theory   # the coding task before the cards
python3 scripts/reps.py set practice_days mon,wed,fri
python3 scripts/reps.py course use databricks
```

Your changes are saved in `profile/courses/` and `profile/focus.json`. Both are personal and are not committed, and a shared course file is never edited.

## Deep dives

To learn a topic in depth, bring a source: a presentation, a book chapter, notes from a course. Say **"deep dive on"** and the topic. Claude turns the source into a list of units and you approve it. Each session works one unit: you answer first, then theory with a small example, then code if the unit has it, and cards for what was new.

```bash
python3 scripts/reps.py study                      # your topics and the next unit of each
python3 scripts/reps.py study --topic rag --list   # every unit of a topic and how it went
```

The cards go into the same bank, so your daily session picks them up. Units never appear in the daily session. A unit that went wrong comes back at a later deep dive. Your units and notes stay in personal files that are not committed.

## A backlog for later

Most people save courses, talks and articles to look at later, and then lose them. Say **"save this for later"** with a link or a file, and it goes into one list, `profile/backlog.md`, in one line with the reason you wanted it.

The list has a shape: one thing in Now, a short ordered Next, and Parked for what you keep on purpose but don't plan. Saving is cheap. Starting is a decision, and only one thing is started at a time. Starting an item means a deep dive on it. Say **"clean my backlog"** to sort what you saved. Nothing is deleted: what you give up moves to Dropped.

The file is yours. You can edit it by hand, and it is not committed.

## Making the bank yours

The bank that ships here is aimed at data-science and ML interviews:

- about 470 theory cards on Python, statistics, problem patterns, ML, deep learning and LLMs;
- 14 warm-up snippets, 17 OOP exercises and 5 find-the-bugs tasks, with tests;
- about 100 problems, mostly medium, most of them in five patterns (hash maps, two pointers, sliding windows and prefix sums, matrices, intervals). You solve them on LeetCode or NeetCode and paste the code here for review. A few are local, with tests;
- 5 case cards, typed in 90 seconds.

Every card has a `track`, a `topic` and a `status`: `active` (in the rotation), `parked` (kept, switched off until you turn its topic on) or `off` (a duplicate, or not useful). Nothing is deleted.

```bash
python3 scripts/reps.py library               # per topic: weight, in rotation, parked, off
python3 scripts/reps.py flag topic:trees on   # switch a parked topic on
python3 scripts/reps.py flag topic:oop 5      # raise a topic's weight: a larger share of the new cards
python3 scripts/reps.py flag py_153 off       # switch one card off (or on, or default)
python3 scripts/reps.py flag pat_01_two_sum solved   # a problem you had solved before: it won't count as new
python3 scripts/reps.py set theory_per_day 10 # cards per session (default 5)
python3 scripts/reps.py triage                # the fast pass by hand: mark with --known / --weak
```

- **The fast pass.** If you already know many cards, say "fast pass". Known cards come back spread over the following weeks, and weak ones come first in your daily sessions.
- **Cards from your sessions.** When a conversation shows a gap that no card covers, Claude proposes a card. When a card is unclear or packs two ideas, Claude proposes a rewording or a split. Nothing is added or changed without your yes.
- **Your own cards.** Anything in `tasks/*_personal.json` is yours and is not committed. An existing Anki deck can be imported: see `anki/README.md`.

Default topic weights are in `config/topics.json`. Your own flags are saved in `profile/focus.json`, which is personal and not committed.

## Driving it by hand

Claude runs these for you, but they work on their own. Use `python` instead of `python3` if that is what Python 3 is called on your machine.

```bash
python3 scripts/reps.py today                      # today's session and your streak
python3 scripts/reps.py start oop_01_bank_account  # creates work/oop_01_bank_account.py
python3 scripts/reps.py check oop_01_bank_account  # runs the tests
python3 scripts/reps.py record oop_01_bank_account clean
python3 scripts/reps.py outside "Advent of Code, day 1" clean   # practice done elsewhere counts too
python3 scripts/reps.py progress
python3 scripts/reps.py rebuild                    # progress from the log, if the file is lost or damaged
```

## Layout

| Path | What it is |
|---|---|
| `AGENTS.md` | The rules Claude follows. Start here to see how it works |
| `modes/` | Instructions for each kind of session |
| `scripts/reps.py` | The deterministic core: schedule, tests, record, progress |
| `config/courses/` | The shape of a day for each shared course. `config/topics.json` holds the default topic weights |
| `tasks/*.json` | The task bank. Files load in name order; list order is the curriculum order |
| `tasks/oop/`, `tasks/patterns/`, `tasks/mlcoding/`, `tasks/review/` | Task notes, starter files and tests |
| `solutions/` | Reference solutions. Not opened before an attempt |
| `tests/test_reps.py` | Tests for the script: `python3 tests/test_reps.py` |
| `.claude/skills/tech-learning/`, `.agents/skills/tech-learning/` | The skill file that routes to the modes: the same file twice, for Claude Code and for other agents |
| `data/` | Your progress, log and bug log (not committed) |
| `work/` | Your solutions (not committed) |
| `profile/` | Personal context, your flags, your own courses and their settings (not committed) |

## Status

Early. The first version is from November 2026. The script's main behaviour is tested (`python3 tests/test_reps.py`), including that every local task can be solved, but the tests do not cover everything. The content and the shape of a session are still being tuned through real use.

## Licence

MIT. See `LICENSE`.
