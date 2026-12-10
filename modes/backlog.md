# Mode: learning backlog

Things the learner wants to learn later, kept in one place so they don't get lost and don't pile up. Saving is cheap. Starting is a decision, and only one thing is started at a time.

The backlog is one personal file, `profile/backlog.md`. The learner can read and edit it by hand. Create it on the first save.

## The file

Six sections, in this order:

- **Now**: the one thing being learned. At most one item.
- **Next**: a short ordered list, at most five. The top one starts when Now is finished.
- **Parked**: kept on purpose, not planned. Each item or group says when to pull it.
- **Inbox**: saved, not sorted yet.
- **Done** and **Dropped**: with the date, and for a dropped item the reason. Nothing is ever deleted from the file.

An item is one source, or a topic with the material collected for it.

**One source** takes one line: the title in bold, where it is (a link or a path), why they want it, and the date it was added. An item being worked as a deep dive also carries its topic name, as the script knows it (`topic: rag`).

`- **Title** · where · why: one line · added 2026-12-01`

**A topic** is something they want to go through properly at some point and collect material for until then: posts, videos, a course, a paper. It has a line of its own with the reason. Under it there is one line for each thing collected: the title, where it is, what kind of thing it is and how long it takes, when it was written if the page says so, and the date it was added. The reason is on the topic's line and is not repeated under it.

```
- **Container networking** · why: our services move to it next year
  - How a packet gets from one pod to another · https://example.com/pods · post, 15 min, written 2026-03 · added 2026-12-01
  - A talk on network policies · https://example.com/talk · video, 40 min · added 2026-12-03
```

A topic may sit inside a bigger item, as one part of a block of several topics. Its material still stays in one list.

## Keeping the file safe

The backlog is the only copy of what the learner collected. It is not committed, you change it by hand, and nothing can rebuild it. So every change to the file goes like this:

1. **Copy first.** Before you change the file, copy it to `profile/backups/`, with the date and the time in the name: `backlog-2026-12-01-143005.md`. Make the copy with a file copy, such as `cp`. Don't write it out from what you read. One copy is enough for one round of changes: a save, or a whole cleaning pass.
2. **Change only the lines the change is about.** Never write the whole file again from what you remember of it.
3. **Compare afterwards**, with a command such as `diff` on the copy and the file, not by reading the two. Every line the comparison shows as gone must still be in the file: in another place because you moved it, or in new words because you changed it on purpose, such as a line that got the date it was gone through. A line that is nowhere was lost. Put it back from the copy and tell the learner in one line. In a cleaning pass, compare after each item.

Do this quietly: the learner hears about it only when a line was lost. There is nothing to copy before the first save.

Keep the copies. They are small, and the learner may delete old ones. If the file is missing or damaged, say so and offer to bring it back from the newest copy. Don't do it without a yes.

## Saving

Triggers: "save this for later", "add this to my backlog", or a link or a file they want to go through "at some point".

1. For a link, open it only to get the real title, what kind of thing it is, how long it takes and when it was written. For a file outside the project, offer to move a copy into `profile/sources/`, so it can't be cleaned away, and write the new path on the line.
2. Decide which topic it belongs to. The topics are the learner's own and can be anything. You do the sorting, so they don't have to name the topic each time.
   - If the file already has that topic, in any section, add the line under it. The topic stays where it is.
   - If the topic is new, start it in Inbox: the topic's line, and the thing under it.
   - A whole thing to learn that is no part of a topic, such as a book or a course, is an item of its own in Inbox.
   - Keep topics broad: something a person would set time aside for, not one concept. Between two topics that both fit, take the one that is already in the file.
3. The reason is asked once, when a topic or an item is first saved: "What do you want it for?" If they skip the question, save it anyway. Don't ask again for each thing added to a topic.
4. Confirm in one line that says where it went, and go back to what you were doing. If they say it belongs somewhere else, move it. Saving never turns into a discussion and never interrupts a session.

Collect first, judge later. Don't weigh at saving time whether a thing is still current or good enough. Some of it will be outdated by the time the topic is started, and that is sorted out then.

## Showing

Triggers: "what is on my backlog", "what should I learn next".

Show Now and the top three of Next, and say how many items are in Inbox and in Parked. If Now is empty, propose the top of Next.

## Finding

Triggers: "what do I have on" a topic, "where is that post about ...", "I have 40 minutes, what can I go through".

- **By topic.** Look through the whole file, every section. Show the topic's line and what is under it, each with its length, and say which section the topic is in. If material on the same topic sits in two places, say so and offer to put it together.
- **By the time they have.** Show what fits, five lines at most: first what belongs to Now, then to Next, then the rest. Say how many lines have no length and could not be matched. Going through one short thing does not start its topic and changes nothing in Now.
- When they have gone through something, log it (`modes/_tutor.md`, "Learning outside the tool") and write the date on its line. The line stays under its topic.

## Cleaning

Triggers: "clean my backlog", "sort my inbox".

Go through Inbox one item at a time. A topic is one item, and its material moves with it.

1. Say in one line what it is. If it repeats or overlaps something already in the file, say so.
2. Propose a place with a reason: Next, Parked or Dropped. The learner decides.
3. Next is full at five. To add a sixth, one of them goes to Parked first.

Then offer one pass over Parked: anything they no longer want moves to Dropped.

## Starting and finishing

- Only one item is in Now. To start another, the current one first moves to Done, or back to Next or Parked. The learner says which.
- Starting a topic begins with one pass over what was collected for it. For each line say what it is, how long it takes and when it was written. What is outdated or doubled moves to Dropped with the reason, and the learner puts the rest in order.
- Starting an item that has a source means a deep dive on it (`modes/study.md`). Write the topic name on the item's line. In a topic with several sources the learner picks the one to work as a deep dive; the shorter things are gone through as they are and logged.
- When every unit of the topic is done (`python3 scripts/reps.py study --topic <topic>`), or the learner says they are finished, propose moving the item to Done with the date.

## Rules

- Propose first, change the file after a yes. Never reorder, start or drop an item on your own. Putting a saved thing under its topic is part of saving and not a reordering: do it, and say where it went.
- Every change to the file goes the way "Keeping the file safe" says: copy first, compare afterwards.
- The daily session is not a backlog item. It runs underneath whatever is in Now.
- If the learner keeps a plan somewhere else, that plan is theirs. Read it when they share it, and never edit it.
- An idea for the tool itself is not a learning item. It goes into `IMPROVEMENTS.md`: see `modes/develop.md`.
