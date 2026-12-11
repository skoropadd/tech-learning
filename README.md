# tech-learning

A practice routine for learning a technical subject, run by Claude. You do the work: you answer from memory and write the code by hand. The tutor reviews it; it does not do it for you.

You learn in a course. Make one from your own material, such as a training, a book or a set of slides. Or use the ready-made course for data-science and ML interviews.

## Why

Reading an explanation and chatting with a model both feel like learning. A week later, little of it is left. What stays is what you had to produce yourself, and what you were asked again after you got it wrong. This tool is a routine for that: a short session on the days you choose, where you do the work and the things that went wrong come back until they don't.

It suits a certification, a new language or platform, a subject you need for your work, or interview preparation.

## What is different

- **The tutor does not solve.** No solution before you have tried. When you are stuck you get a question that points at the gap, then the idea in words, and only then the line of code.
- **A script keeps score, not the AI.** It decides what is due today, runs the tests and counts the streak. Claude is not allowed to pick the tasks, judge a test run or estimate your progress.
- **It grows from your gaps.** What went wrong comes back sooner. When a follow-up question shows something no card covers, Claude proposes a card for it and adds it if you say yes.
- **Your data stays with you.** Progress, solutions, your own cards and your settings are plain files on your machine that git ignores.

## What a session looks like

One card from the ready-made course, as an example:

```text
Claude   Card 2 of 5. First sentence is the answer.
         What goes wrong with a mutable default argument,
         e.g. def add(x, items=[]), and how do you fix it?

You      The values pile up from one call to the next.

Claude   Right, and you led with it. Two things are missing.
         The reason: the list is built once, when the function is
         defined, so every call shares it. And the fix: items=None,
         then make the list inside.
         I'd record this as "solved, with help". Agree?

You      Yes.

Claude   Recorded. It comes back tomorrow.
```

A coding task works the same way. You write the solution in `work/`, the tests run, and the review covers correctness, edge cases, complexity and readability, in that order. Nothing is recorded until you agree with the result.

## Start

You need [Claude Code](https://claude.com/claude-code) and Python 3.9 or later. There is nothing to install: the script uses the standard library only.

1. Clone this repository and open the folder in Claude Code.
2. Say what you want to learn. The first time, Claude asks what you are here for and sets up a course with you: one of your own, the ready-made one, or both. Nobody is put in a course by default.
3. For a course of your own, bring your material and say **"deep dive on"** and the topic. It becomes study units and cards.
4. Say **"daily practice"** on the days you chose.

## What you can say

| Say | What happens |
|---|---|
| "daily practice" | Today's session in your course |
| "set up a course", "change my days", "the coding task first" | A course of your own, or your own days and order for a session |
| "deep dive on" and a topic | You learn a topic from a source you bring, one unit per session |
| "save this for later" | A link or a file goes into your learning backlog, in one line, under its topic |
| "what do I have on" and a topic, "I have 40 minutes" | What you saved on that topic, or what fits the time you have |
| "clean my backlog" | You sort what you saved: next, parked or dropped |
| "count this", after solving something elsewhere | The problem is reviewed and logged, and it counts for your streak |
| "log this", after videos or a chapter you went through on your own | It goes into the log as you say it, and it counts for your streak |
| "fast pass" | You sort the cards you haven't seen into known and weak, 15 at a time |
| "progress" | Your streak, the progress bars and the mistakes that repeat |
| "my progress page" | Your streak, a calendar of your days and everything you logged, as one page to look at |
| "add tasks" or "make a card" | The bank grows |
| "import my Anki cards" | An existing deck becomes theory cards |
| "an idea for the tool" | It is saved in the tool's improvement backlog, in one line |
| Anything about changing the tool | Claude changes it with you, and every script change gets a test |

## Courses and the shape of a day

A course is a set of cards and tasks plus the shape of a day: which parts a session has, and in which order.

- **A course of your own** starts as cards and study units, nothing else. A warm-up, coding tasks by weekday, an "explain it in 90 seconds" card and a redo are switches you turn on.
- **Your practice days are yours.** A day off never breaks the streak.
- **The order of a session is a setting.** "Put the coding task first" works for any course.
- **One course is in use at a time.** You can have several and switch.

```bash
python3 scripts/reps.py course                                   # the courses, and the one in use
python3 scripts/reps.py course new databricks --title "Databricks"
python3 scripts/reps.py course set databricks case daily         # explain something in 90 seconds, every day
python3 scripts/reps.py course set databricks cards_per_day 8
python3 scripts/reps.py course set databricks order main,theory  # the main task before the cards
python3 scripts/reps.py set practice_days mon,wed,fri
python3 scripts/reps.py course use databricks
```

Your changes are saved in `profile/courses/` and `profile/focus.json`. Both are personal and are not committed. A shared course file is never edited: changing the ready-made course gives you your own copy of it.

## Deep dives

To learn a topic in depth, bring a source: a presentation, a book chapter, notes from a training. Say **"deep dive on"** and the topic. Claude turns the source into a list of units and you approve it. Each session works one unit: you answer first, then theory with a small example, then code if the unit has it, and cards for what was new.

```bash
python3 scripts/reps.py study                      # your topics and the next unit of each
python3 scripts/reps.py study --topic rag --list   # every unit of a topic and how it went
```

The cards go into your bank, so your sessions pick them up. In a course of your own the next unit is the main task of the day. A unit that went wrong comes back. Your units and notes stay in personal files that are not committed.

## A backlog for later

Most people save courses, talks and articles to look at later, and then lose them. Say **"save this for later"** with a link or a file, and it goes into one list, `profile/backlog.md`, in one line with its length and the reason you wanted it.

What you save is kept by topic, and the topics are your own. You don't have to name the topic each time: Claude puts the thing with the rest of what you collected on it, or starts a new topic, and tells you where it went. Ask **"what do I have on"** a topic to see its list, or say **"I have 40 minutes"** to see what fits. Some of what you collect will be outdated by the time you get to it. That is sorted out when you start the topic, not when you save.

The list has a shape: one thing in Now, a short ordered Next, and Parked for what you keep on purpose but don't plan. Saving is cheap. Starting is a decision, and only one thing is started at a time. Starting an item means a deep dive on it. Say **"clean my backlog"** to sort what you saved. Nothing is deleted: what you give up moves to Dropped.

The file is yours. You can edit it by hand, and it is not committed. It is the only copy of what you collected, so Claude copies it to `profile/backups/` before each change and checks afterwards that no line was lost.

## Your progress as a page

Numbers in a terminal are easy to skip. Say **"my progress page"** and you get the same log as a picture: your streak as one large number with the next milestone, a calendar of your days, everything you logged added up over time, and the list of what you did, day by day.

The page is one file, `data/progress.html`, and it loads nothing from outside. It is drawn again each time something is logged, so a tab you keep open is up to date after a refresh. It counts everything in your log, whatever the course: sessions, practice elsewhere, and what you watched or read on your own.

It shows no results and no progress bars, on purpose. It is there to show that you turned up, and what you did. How it went is in "progress".

```bash
python3 scripts/reps.py page          # draw it now: data/progress.html
python3 scripts/reps.py page --open   # and open it in your browser
```

## How it decides what comes next

Each result is `clean` (right first time), `helped` (solved, with help: a hint, or a mistake that a test or the review caught) or `failed`. A clean item moves up a box and comes back later: after 1, 2, 4, 8 and 16 days. One solved with help keeps its box. A failed one goes back to the first box. Entries saved under the older name of `helped`, which was `errors`, are still read.

- The day opens with a new card. The cards that are due again follow it, then more new ones.
- A card that went wrong comes back before older reviews, so it is not left waiting behind a pile.
- New cards are mixed by topic weight: a topic with weight 3 gets three times the share of one with weight 1. Cards you marked weak come first.
- The mix changes every day, so a list you didn't finish doesn't replay.
- A coding task that comes back is done from a blank file again. Your earlier solution is kept next to it.

You can stop after any item. Whatever was recorded counts, and the rest stays due.

## Your cards

- **Cards from your sessions.** When a conversation shows a gap that no card covers, Claude proposes a card. When a card is unclear or packs two ideas, Claude proposes a rewording or a split. Nothing is added or changed without your yes.
- **Your own cards.** Anything in `tasks/*_personal.json` is yours and is not committed. An existing Anki deck can be imported: see `anki/README.md`.
- **The fast pass.** If you already know many cards, say "fast pass". Known cards come back spread over the following weeks, and weak ones come first.
- **Topics.** Every card has a topic with a weight. Switch a topic off, or give it a larger share.

```bash
python3 scripts/reps.py library               # per topic: weight, in rotation, parked, off
python3 scripts/reps.py flag topic:trees on   # switch a parked topic on
python3 scripts/reps.py flag topic:oop 5      # raise a topic's weight: a larger share of the new cards
python3 scripts/reps.py flag py_153 off       # switch one card off (or on, or default)
python3 scripts/reps.py triage                # the fast pass by hand: mark with --known / --weak
```

Your flags are saved in `profile/focus.json`, which is personal and not committed.

## The ready-made course: data-science and ML interviews

One course ships with the tool. Use it with `python3 scripts/reps.py course use interview`, or tell Claude that this is what you are preparing for.

Its bank:

- about 470 theory cards on Python, statistics, problem patterns, ML, deep learning and LLMs;
- 14 warm-up snippets, 17 OOP exercises and 5 find-the-bugs tasks, with tests;
- about 100 problems, mostly medium, most of them in five patterns (hash maps, two pointers, sliding windows and prefix sums, matrices, intervals). You solve them on LeetCode or NeetCode and paste the code here for review. A few are local, with tests;
- 5 case cards, typed in 90 seconds.

Its day has a warm-up snippet, theory cards (five by default), one main task and one redo of a task that is due again. The main task follows the week:

| Day | Main task |
|---|---|
| Mon, Wed, Fri | A pattern problem |
| Tue | An OOP exercise |
| Thu | A find-the-bugs task |
| Fri | Plus one typed case card |
| Weekend | Optional |

Every card in it has a `status`: `active` (in the rotation), `parked` (kept, switched off until you turn its topic on) or `off` (a duplicate, or not useful). Nothing is deleted. Some topics, such as trees and graphs, are parked by default.

```bash
python3 scripts/reps.py set theory_per_day 10        # cards per session in this course
python3 scripts/reps.py set leetcode_target 300      # a goal for LeetCode problems that are new to you
python3 scripts/reps.py flag pat_01_two_sum solved   # a problem you had solved before: it won't count as new
```

## Driving it by hand

Claude runs these for you, but they work on their own. Use `python` instead of `python3` if that is what Python 3 is called on your machine.

```bash
python3 scripts/reps.py today                      # today's session in the course in use
python3 scripts/reps.py start oop_01_bank_account  # creates work/oop_01_bank_account.py
python3 scripts/reps.py check oop_01_bank_account  # runs the tests
python3 scripts/reps.py record oop_01_bank_account clean
python3 scripts/reps.py outside "Advent of Code, day 1" clean   # practice done elsewhere counts too
python3 scripts/reps.py learned "Neural networks, videos 1 to 4" --minutes 60   # so does what you watched or read
python3 scripts/reps.py progress
python3 scripts/reps.py page --open                # the same as one page to look at, in your browser
python3 scripts/reps.py rebuild                    # progress from the log, if the file is lost or damaged
```

## Layout

| Path | What it is |
|---|---|
| `AGENTS.md` | The rules Claude follows. Start here to see how it works |
| `modes/` | Instructions for each kind of session |
| `scripts/reps.py` | The deterministic core: schedule, tests, record, progress |
| `scripts/page.py` | Draws the progress page from the log. `reps.py page` runs it |
| `config/courses/` | The shape of a day for each ready-made course. `config/topics.json` holds the default topic weights |
| `tasks/*.json` | The task bank. An item with no `course` field belongs to the ready-made course |
| `tasks/oop/`, `tasks/patterns/`, `tasks/mlcoding/`, `tasks/review/` | Task notes, starter files and tests |
| `solutions/` | Reference solutions. Not opened before an attempt |
| `tests/test_reps.py` | Tests for the script: `python3 tests/test_reps.py` |
| `IMPROVEMENTS.md` | The tool's own backlog: what comes next and what is known to be weak |
| `.claude/skills/tech-learning/`, `.agents/skills/tech-learning/` | The skill file that routes to the modes: the same file twice, for Claude Code and for other agents |
| `data/` | Your progress, log, bug log and progress page (not committed) |
| `work/` | Your solutions (not committed) |
| `profile/` | Who you are and what you are here for, your flags, your own courses and their settings, your learning backlog and the copies kept of it (not committed) |

## Status

Early. The first version is from November 2026. The script's main behaviour is tested (`python3 tests/test_reps.py`), including that every local task can be solved, but the tests do not cover everything. The content and the shape of a session are still being tuned through real use. What comes next and what is known to be weak is listed in `IMPROVEMENTS.md`.

## Licence

MIT. See `LICENSE`.
