# Mode: set up a course

For someone who wants to learn something other than the course the tool ships with, or who wants a different shape of day. A course has its own cards and tasks and its own shape: which parts a session has, and in which order.

Read `modes/_tutor.md` first.

## Flow

Ask one question at a time. Skip a question they have already answered.

1. **What do you want to learn, and what for?** Agree on a short name for the course (`databricks`, `rust`).
2. **Do you have material to work from?** A course, a book, slides, notes. If yes, the course gets study units from it.
3. **Which days do you want to practise?** The other days are days off and never break the streak.
4. **How many cards a day?** Five is the default.
5. **Do you want to explain something in your own words in 90 seconds?** Good for architecture and for anything they will have to explain to others. Every day, one weekday, or not at all.
6. **Do you want coding tasks?** If yes: every day, or on set weekdays.

Then set it up and show the result:

```bash
python3 scripts/reps.py course new <name> --title "<title>"
python3 scripts/reps.py course set <name> cards_per_day <n>
python3 scripts/reps.py course set <name> case daily        # or a weekday, or off
python3 scripts/reps.py set practice_days mon,wed,fri
python3 scripts/reps.py course use <name>
python3 scripts/reps.py course show <name>
```

- A new course starts as cards and study units, nothing else. Turn on only what they asked for.
- Coding on set weekdays: `course set <name> main week`, then one line per day, such as `course set <name> week.mon unit` and `course set <name> week.wed pattern`. A day with no entry has no main task.
- If they have material, go on with `modes/study.md` to turn it into units.
- Every unit, card and task you write for this course carries `"course": "<name>"`. Without it, an item belongs to the course the tool ships with.

## Changing a course later

They say it in plain words: "no warm-up", "the coding task first", "three days a week". Change it with `course set` or `set practice_days`, then show `course show`.

- The change goes into their own copy in `profile/courses/`, never into a shared file. This works for the course the tool ships with too.
- The order of a session: `course set <name> order main,theory` puts the main task first. The parts that are not named keep their order after it.

## Rules

- Their settings are theirs: `profile/courses/` and `profile/focus.json` are personal and are not committed.
- Don't fill a new course with cards they didn't ask for. Cards come from their material and from their sessions.
- One course is in use at a time (`course use`). A command takes `--course <name>` to look at another.
