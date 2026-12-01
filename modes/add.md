# Mode: add tasks

Tasks live in `tasks/*.json`. Files load in name order, and list order is the order new tasks are introduced.

## Fields

- Every task: `id` (unique), `type` (`warmup`, `theory`, `oop`, `debug`, `pattern`, `case` or `unit`), `title`.
- `course`: only for an item that belongs to another course than the one the tool ships with (`modes/setup.md`).
- `warmup`: `prompt`, `expect`.
- `theory` and `case`: `front`, `back`, optional `tags`.
- `oop` and `debug`: `readme`, `starter`, `test`, `solution` (paths from the repo root).
- `pattern`: a `url` to the problem, or `readme` + `test` + `solution` for a local one. Also `level`, and a `pattern` or a `topic` to group it.
- `"kind": "explain"` on a task: no tests. The README holds the code and the questions, and `answers` holds the output and the answers.

## Local coding tasks

- The folder is `tasks/oop/<id>/`, `tasks/patterns/<id>/`, `tasks/mlcoding/<id>/` or `tasks/review/<id>/`, with `README.md`, `starter.py` (optional) and `test.py`.
- `test.py` imports from a module named exactly `<id>` and ends with `run(globals())` from `tasks/_runner.py`.
- A task that teaches something new opens with the theory in a few lines, then the task. A task that only applies it goes straight to the task. Use other names in the theory than in the task, so the theory doesn't hold lines of the answer.
- The README names everything the tests use: every class, function, method, attribute, exception type and exact value. What a learner could only find by reading the tests is a defect.
- Verify before adding: the solution passes the tests and the starter fails them.
- For a `debug` task, state the number of bugs in the README and list them at the top of the solution file.
- For an `explain` task, no later question may give away the answer to an earlier one.

## Variants

When the bug log shows a repeated mistake, write one new task that needs the same skill in a different setting. Don't reuse the numbers or names of the failed task.

## Cards

A card is a `theory` task. Besides `front` and `back` it has a `title` (the front, cut to about 70 characters), a `track`, a `topic` that already exists (`python3 scripts/reps.py library` lists them) and `"status": "active"`.

- **Where it goes.** A card made from the learner's own gaps goes in `tasks/62_gaps_personal.json`, with ids `gap_001`, `gap_002` and so on. Create the file if it isn't there. Any `tasks/*_personal.json` is personal and is not committed. A card for the shared bank goes in the file for its kind.
- **A new card.** Set `"source"` to where it came from, for example `"session 2026-11-30"`. Then run `python3 scripts/reps.py triage --weak <id>`, so it comes first among the new cards.
- **Rewording a card.** Keep the id, so the progress recorded for it carries over.
- **Splitting a card.** The original id keeps the first idea. The second idea becomes a new card with a new id, right after it in the same file.
- **Dropping a card.** Don't delete it. Run `python3 scripts/reps.py flag <id> off`.

Propose first, change after a yes. The rules for when to propose are in `modes/_tutor.md`.

## Units

A unit is one step of a deep dive (`modes/study.md`). It is a task of type `unit`:

- `id`, `title`, `topic`, `track` and `"status": "active"`.
- `goals`: two to four lines, each something the learner will be able to explain or do.
- `source`: where the unit sits in the source, for example `"slides 12 to 19"`.
- For a unit with code, also `readme`, `starter`, `test` and `solution`, as for a local coding task. Then `start` and `check` work on it.

Units made from the learner's own material go in `tasks/7N_<topic>_personal.json`, for example `tasks/70_rag_personal.json`. The file is personal and is not committed. List order is the order the units are worked. Ids follow the topic: `rag_u01`, `rag_u02`.

Keep one note per topic in `profile/sources/<topic>.md`: where the source is (a path or a link), the unit list as agreed, and one line saying where the last session stopped.

## After adding

Run `python3 tests/test_reps.py`. It checks that every card is complete, that every referenced file exists, that every solution passes its tests and that every starter fails them.
