# Mode: progress

Run `python3 scripts/reps.py progress --json` and report it plainly:

- the streak, the longest streak and days practised this week
- one line per pillar: mastered out of total, and how many seen
- problem readiness: clean results among the last ten pattern problems, against the target of 8
- learning logged outside the tool, when there is any: how many items, and the time if it was given

Then read `data/bug-log.md` and name the mistakes that repeat (the same kind of error three or more times). Suggest at most one change, such as a variant task via `modes/add.md`.

All numbers come from the script. Don't estimate.

## The progress page

The same log as a picture, in one file: `data/progress.html`. It shows the streak as one large number with the next milestone, a calendar of the days, everything logged added up over time, and the list of what was done, day by day.

- When the learner asks for the page, or for a picture of their progress, run `python3 scripts/reps.py page` and show them the file: send or open it if your client can, otherwise give the path. `page --open` opens it in their browser.
- The script draws the page again each time something is logged, so after a session it is up to date. Run `page` only when they ask to see it.
- It shows the whole log, whatever the course in use. It needs no course.
- It has no results and no bars, on purpose: it shows that the learner turned up and what they did. How it went is in the report above. If they want something else on the page, that is a change to the tool (`modes/develop.md`).
