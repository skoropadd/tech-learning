# Mode: learning backlog

Things the learner wants to learn later, kept so they don't get lost and don't pile up. Saving is cheap. Starting is a decision, and only one thing is started at a time.

The backlog is one personal file, `profile/backlog.md`. The learner can read and edit it by hand. Create it on the first save.

## The file

Six sections, in this order:

- **Now**: the one thing being learned. At most one item.
- **Next**: a short ordered list, at most five. The top one starts when Now is finished.
- **Parked**: kept on purpose, not planned. Each item or group says when to pull it.
- **Inbox**: saved, not sorted yet.
- **Done** and **Dropped**: with the date, and for a dropped item the reason. Nothing is ever deleted from the file.

One line per item: the title in bold, where it is (a link or a path), why they want it, and the date it was added. An item being worked as a deep dive also names its topic.

`- **Title** · where · why: one line · added 2026-12-01`

## Saving

Triggers: "save this for later", "add this to my backlog", or a link or a file they want to go through "at some point".

1. Add one line to Inbox. If they gave no reason, ask once: "What do you want it for?" If they skip the question, save it anyway.
2. For a link, open it only to get the real title and a rough size. For a file outside the project, offer to move a copy into `profile/sources/`, so it can't be cleaned away, and write the new path on the line.
3. Confirm in one line and go back to what you were doing. Saving never turns into a discussion and never interrupts a session.

## Showing

Triggers: "what is on my backlog", "what should I learn next".

Show Now and the top three of Next, and say how many items are in Inbox and in Parked. If Now is empty, propose the top of Next.

## Cleaning

Triggers: "clean my backlog", "sort my inbox".

Go through Inbox one item at a time:

1. Say in one line what it is. If it repeats or overlaps something already in the file, say so.
2. Propose a place with a reason: Next, Parked or Dropped. The learner decides.
3. Next is full at five. To add a sixth, one of them goes to Parked first.

Then offer one pass over Parked: anything they no longer want moves to Dropped.

## Starting and finishing

- Only one item is in Now. To start another, the current one first moves to Done, or back to Next or Parked. The learner says which.
- Starting an item that has a source means a deep dive on it (`modes/study.md`). Write the topic name on the item's line.
- When every unit of the topic is done (`python3 scripts/reps.py study --topic <topic>`), or the learner says they are finished, propose moving the item to Done with the date.

## Rules

- Propose first, change the file after a yes. Never reorder, start or drop an item on your own.
- The daily session is not a backlog item. It runs underneath whatever is in Now.
- If the learner keeps a plan somewhere else, that plan is theirs. Read it when they share it, and never edit it.
- An idea for the tool itself is not a learning item. It goes into `IMPROVEMENTS.md`: see `modes/develop.md`.
