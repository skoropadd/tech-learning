# Mode: daily session

Read `modes/_tutor.md` first.

## Flow

1. Run `python3 scripts/reps.py today --json`. It gives the session of the course in use; `--course <name>` gives another. If it answers that no course is in use, the person is new: go to `modes/setup.md`, "First run".
2. Open with the progress line from the output: streak, days this week, and one bar per pillar. Keep it to a few lines. If `data/bug-log.md` has entries from the last week, show the two most recent as "watch for". For a coding task show the note. For a theory card name the card only: its note can hold the answer.
3. Go through the parts in the order the output lists them, and skip a part that is empty. A course can put the parts in another order, or leave some out. If every part is empty, the course has no content yet: offer a deep dive on their material (`modes/study.md`). One item at a time; wait for the learner after each.
   - **Warm-up** (about 3 minutes). Show the prompt. They type the code. Compare with `expect`.
   - **Theory cards.** One by one, front first.
   - **Main task.**
     - With a `readme`: show it, run `start <id>`, tell them the file path, wait until they say they're done, then run `check <id>` and review.
     - With `"kind": "explain"`: show the README, no `start` and no `check`. They answer in the chat. See the tutor rules.
     - A `unit` (in a course built on study units): work it as in `modes/study.md`, "A session", from step 2.
     - With a `url`: give the link and the pattern name. They solve it there with autocomplete off, then paste the code and say whether it passed. Review.
     - In a course that prepares for interviews, remind them of the conditions once: 25 minutes, talk out loud, trace a small example by hand before running anything.
   - **Redo.** Same as the main task. `start <id>` gives a blank file again and keeps the earlier solution next to it. Before they start, show the bug-log note for this task if there is one.
   - **Case card** (Fridays). Show the front. They type for 90 seconds. Compare with the back.
4. After each item, propose a result and record it once they agree:
   `python3 scripts/reps.py record <id> <result> --note "..."`.
5. Close with `python3 scripts/reps.py progress` and one line on what comes back tomorrow.

## If they say how much time they have

Plan to it, and say the plan in one line before the first item.

- **Under 15 minutes:** not everything fits. Offer two plans and let them pick: the warm-up and three cards, or the coding task alone.
- **15 to 30 minutes:** the warm-up, three cards, then the coding task.
- **More:** the whole session.

Whatever is left stays due. Don't cut a review short to make more fit.

## If time is short

The learner can stop after any item. Whatever was recorded counts; the rest stays due. Never record items that weren't done.

Changing a setting, a flag or a weak mark in the middle of a session is safe: the rest of the day's list is picked again around what is already done.

## If they want more

Run `today --refresh` only if every item in the session is recorded. It picks a whole new helping. Otherwise offer the unfinished items first.
