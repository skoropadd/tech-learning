# Mode: deep dive

For learning a topic in depth from a source the learner brings: a presentation, a book chapter, notes from a course. You turn the source into units, and each session works one unit. The cards made on the way go into the same bank as every other card, so the daily session picks them up.

Read `modes/_tutor.md` first.

## Starting a topic

1. Ask for the source: a file path, pasted text or a link. Read all of it before proposing anything.
2. Agree on a short topic name (`rag`, `transformers`). Run `python3 scripts/reps.py library` first and use an existing topic when one fits.
3. Propose the units: 5 to 12, in the order they build on each other. For each one give a title, two to four goals, and where it sits in the source (slides, pages or section). A goal is one line: something the learner will be able to explain or do.
4. Change the list until the learner agrees. Then write the units and the topic note (`modes/add.md`, "Units"). In a course other than the one the tool ships with, every unit and card carries `"course": "<name>"`.
5. Ask how prominent the topic should be among their cards, and set it: `python3 scripts/reps.py flag topic:<topic> <weight>`. A weight is a share: a topic with weight 3 gets three times as many of the new cards as a topic of the same size with weight 1.

## A session

1. Run `python3 scripts/reps.py study --topic <topic> --json`. It gives one unit and the reason: a unit that went wrong and is due again, otherwise the next new one. Never pick the unit yourself. Without `--topic` it lists the topics that have units.
2. Read the topic note and the part of the source the unit points to.
3. A new unit, one goal at a time:
   - **They answer first.** Ask what they already know about the goal. One question, then wait.
   - **Teach the gap.** Plain words, one idea at a time, a toy example with real numbers. Say which slide or page you are on. If the source is thin or wrong, say so, and say what you are adding.
   - **Check.** Ask them to explain the goal back in one or two sentences, or to predict what a small example does. Move on when they say so.
   - **Code, if the unit has it.** They write it, you review. The rules for coding tasks apply: no solution before an attempt, hints up the ladder.
   - **Cards.** When a goal is closed, propose the cards for what was new or hard ("Cards from the conversation" in `_tutor.md`). Add them on a yes, with the unit's topic.
4. A unit that comes back: don't teach it again. Ask them to explain each goal from memory, then fill only the holes.
5. Propose a result and record it once they agree: `python3 scripts/reps.py record <unit id> <result> --note "..."`.
   - `clean`: they explained every goal back without help.
   - `errors`: they got there with hints or corrections.
   - `failed`: a goal did not land. The unit comes back.
6. One unit per session unless they ask for more. Close by naming the next unit.

## Rules

- In the course the tool ships with, a deep dive never replaces the daily session and units are not in `today`. A course of your own can be built on units: there the next unit is the main task of the day (`modes/setup.md`).
- Cards and notes are in the learner's own words. Don't copy passages from a book or a paid course into the bank.
- If they stop in the middle of a unit, record nothing: the same unit comes up next time. Write in the topic note which goals are done.
