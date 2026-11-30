# Mode: add tasks

Tasks live in `tasks/*.json`. Files load in name order, and list order is the order new tasks are introduced.

## Fields

- Every task: `id` (unique), `type` (`warmup`, `theory`, `oop`, `debug`, `pattern` or `case`), `title`.
- `warmup`: `prompt`, `expect`.
- `theory` and `case`: `front`, `back`, optional `tags`.
- `oop` and `debug`: `readme`, `starter`, `test`, `solution` (paths from the repo root).
- `pattern`: a `url` to the problem, or `readme` + `test` + `solution` for a local one. Also `pattern` and `level`.

## Local coding tasks

- The folder is `tasks/oop/<id>/` or `tasks/patterns/<id>/` with `README.md`, `starter.py` (optional) and `test.py`.
- `test.py` imports from a module named exactly `<id>` and ends with `run(globals())` from `tasks/_runner.py`.
- The README opens with theory in three lines, then the task.
- Verify before adding: the solution passes the tests and the starter fails them.
- For a `debug` task, state the number of bugs in the README and list them at the top of the solution file.

## Variants

When the bug log shows a repeated mistake, write one new task that needs the same skill in a different setting. Don't reuse the numbers or names of the failed task.

## Cards

A card is a `theory` task. Besides `front` and `back` it has a `title` (the front, cut to about 70 characters), a `track`, a `topic` that already exists (`python scripts/reps.py library` lists them) and `"status": "active"`.

- **Where it goes.** A card made from the learner's own gaps goes in `tasks/62_gaps_personal.json`, with ids `gap_001`, `gap_002` and so on. Create the file if it isn't there. Any `tasks/*_personal.json` is personal and is not committed. A card for the shared bank goes in the file for its kind.
- **A new card.** Set `"source"` to where it came from, for example `"session 2026-11-30"`. Then run `python scripts/reps.py triage --weak <id>`, so it comes first among the new cards.
- **Rewording a card.** Keep the id, so the progress recorded for it carries over.
- **Splitting a card.** The original id keeps the first idea. The second idea becomes a new card with a new id, right after it in the same file.
- **Dropping a card.** Don't delete it. Run `python scripts/reps.py flag <id> off`.

Propose first, change after a yes. The rules for when to propose are in `modes/_tutor.md`.

## After adding

Run `python tests/test_reps.py`. It checks that every referenced file exists.
