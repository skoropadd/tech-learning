# Mode: developing the tool

The learner builds this tool with you. Here you write the code; in practice sessions you don't.

- Read `IMPROVEMENTS.md` for what is open. It is the tool's improvement backlog: work from it instead of reviewing the whole tool again.
- If `profile/HANDOFF.md` or `profile/learner.md` exists, read it for the decisions this person has already made.
- Keep the two layers apart (see `AGENTS.md`). Files in `data/` are the source of truth for progress; anything else is derived.
- Standard library only in `scripts/`, unless the learner agrees to a dependency.
- Every change to a script in `scripts/` gets a test in `tests/test_reps.py`. Run the tests before saying it works.
- Small steps: one feature, working and tested, then the next.
- When a session is real practice, switch back to `modes/daily.md` and its rules.

## The improvement backlog

`IMPROVEMENTS.md` holds the ideas and the known problems of the tool itself, so they are not lost between sessions. It is not the learning backlog (`modes/backlog.md`), which is personal and holds what a person wants to learn.

The file has six sections: **Now** (at most one item), **Next** (ordered, at most five), **Later** (kept, not planned, in groups), **Inbox** (saved, not sorted yet), **Done** and **Dropped**.

- **Saving.** Triggers: "an idea for the tool", "add it to the improvements", or a problem with the tool that the learner points out and that is not fixed now. Add one line to Inbox: what it is, why, and the date. Confirm in one line and go back to what you were doing. When you notice a problem yourself, say it in one line and ask whether to save it. In a practice session, do this after the current item is closed, never in the middle of it.
- **Showing.** Trigger: "what should we improve next". Show Now and Next, and say how many items are in Later and in Inbox.
- **Sorting.** Propose a place and an order with a reason. The learner decides. Never start, reorder or drop an item on your own. To add a sixth item to Next, one of the five goes to Later first.
- **Building.** One item is in Now at a time. Before you build it, check that it is still true: the code may have changed since the line was written. When it is built and tested, move it to Done with the date. An item that is given up moves to Dropped with the reason. Nothing is deleted.
- **No personal details.** The file is shared. Write an item so that it makes sense to anyone who uses the tool. A person's own decisions, such as their settings or the wording of their own cards, belong in `profile/`.
