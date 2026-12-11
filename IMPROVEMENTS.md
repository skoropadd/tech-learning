# Improvement backlog

Ideas and known problems of the tool itself: what comes next, what is kept for later and what is known to be weak. What a person wants to learn is a different list: their own learning backlog, `profile/backlog.md`.

The list has the shape of a learning backlog. One thing is in Now, Next is short and ordered, and Later holds what is kept but not planned. A new idea goes into Inbox in one line and is sorted afterwards. Nothing is deleted: what is given up moves to Dropped with the reason. How the list is kept is in `modes/develop.md`.

Last sorted on 2026-12-02. The items were checked against the code that day.

## Now

Nothing is being built.

Deep dives, courses of your own and the learning backlog are new and little used. Real use should decide the order below.

## Next

In this order, at most five.

1. **Reviews that keep up with new cards.** A session gives about 60% of its places to reviews and adds new cards every day, and a card in the last box still comes back every 16 days for ever. So the pile of cards that are due keeps growing. Simulated on the ready-made course with every answer clean, five cards a day on five days a week: after six weeks, 55 of the 66 cards seen were due and waiting, the oldest for 16 days. To do: fewer new cards while reviews wait, and longer gaps after the last box.

2. **A session that fits the time you have.** Today the tutor shortens a session by a rule in `modes/daily.md`. The script should do it, as it decides everything else. For example, `today --minutes 15` gives a list that fits.

3. **A short answer on every card.** The first sentence of an answer is what gets graded, but the answers are written as explanations: half of the 321 cards in the ready-made course are longer than 386 characters. To do: a one-sentence answer next to the full one, topic by topic, each batch reviewed by a person. Items 4 and 5 need it too.

4. **Multiple-choice questions and a mock exam.** For a course that ends in a multiple-choice exam, such as a certification. A card gets one right option and three wrong ones. A mock block asks a set of them against the clock and gives a score, and what was wrong comes back first.

5. **A quiz on the phone, in Telegram.** A few multiple-choice questions for a day without the computer.
   - **What it is for:** reviews of cards already answered at the computer, a fast pass over new cards, and exam-style questions. Choosing an answer is easier than producing one, so a right tap moves a card on but never counts as clean. No coding on the phone.
   - **What it needs:** a short answer and wrong options on a card (items 3 and 4), a bot of your own with its token in a personal file, and a script that sends the questions and collects the answers.
   - **Where it runs:** from your own computer first. After that, a scheduled task in Claude's cloud can send a batch and collect the answers while the computer is closed. It runs once an hour at most, so it can't hand out the next question the moment you answer. It also needs a private repository for the queue and the answers.
   - **To check before building:** the limits of Telegram quiz polls (the length of a question and of an option, how long answers can be read back), and the limits of Claude's scheduled cloud tasks, which are a research preview.

## Later

Kept, not planned. No order inside a group.

### Sessions and cards

- **Progress bars that move.** A bar fills only with mastered items, and an item is mastered after three clean answers. So the bars stay empty for weeks. Show what has been seen in the bar too.
- **Why a card matters.** One line on a card that says where the question comes up, for the moment a learner asks "do I need this?".
- **A timer for a coding task.** For a course that practises under exam or interview conditions.
- **Cards that hold several questions.** 13 cards in the ready-made course add a second question after "Also:". Split them.
- **Reading a long PDF source.** It needs `pdftoppm` (part of poppler) on the machine. The deep-dive mode should check for it and say how to install it.

### For a wider audience

- **Tests that run on GitHub.** Today they run only when someone runs them, and only Python 3.9 has been tried. `import-anki` and `library` have no test.
- **The defaults of the ready-made course.** Topics such as trees, graphs, heaps and linked lists are switched off by default. That is one person's scope. The first run could ask.
- **A second ready-made course.** One on another subject would show that the format carries over. It needs content written for it: material from a paid training can't be shared.
- **A copy of your progress somewhere else.** `data/` lives on one machine. Say how to back it up, or add a command that exports it.
- **A web view of progress.** It would read the same files. The progress page (in Done, 2026-12-11) covers the streak and the log. The bars of the pillars and the boxes are not on it.

### Small defects

- A clean result recorded twice on one day moves the item up two boxes.
- `import-anki` cuts an answer at its first semicolon when the file has `Front;Back` lines.
- `library` shows the type of a task as its topic when the task has none (`warmup`, `pattern`, `case`, `debug`). `flag topic:warmup` then answers that there is no such topic.
- A note on a clean result is written to the bug log, which is meant for mistakes.
- `start` on a read-and-explain task creates a file in `work/` that nothing uses.
- Two commands that run at the same moment can lose a result. Saves are safe against a crash, but there is no lock.

## Inbox

- **The first `check` of a find-the-bugs task gives bugs away.** The test names describe them: all 5 names in `debug_01_pipeline` and 4 of 7 in `debug_02_vectors`. A failed check also prints the failing line. To do: neutral test names, and a quieter first `check` for this kind of task. · checked and added 2026-12-02
- **Two task notes explain the idea with the task's own names.** In `oop_04_abstract_model` and `oop_08_class_methods` a few lines of the answer can be copied from the theory above the task. `modes/add.md` asks for other names there. · checked and added 2026-12-02
- **Two read-and-explain tasks give an answer away in a later question.** In `explain_02_features` and `explain_03_loader` a later question states part of what the first one asks the learner to work out. The tutor rules say to show one question at a time, but `modes/daily.md` says "show the README", which holds the whole list. To do: the same wording in both files, and questions that don't lean on each other. · checked and added 2026-12-02
- **A small program from start to finish, in less time.** A story puzzle solved as a whole program (read a file, small functions, a check behind each step, a main block) trains two things the short tasks don't: thinking a problem through, recursion for example, and the routine of a complete program. But one such puzzle can take an hour, which is too long for a regular day. To think through: a form that keeps both benefits in less time, for example the first part only, a time limit, or the task given in plain words up front. Also: the same kind of program written with classes, for example as a second pass over a task that is already solved, where the checks already exist. · added 2026-12-07
- **An entry logged for a past day prints the streak of that day.** `outside` and `learned` with a `--date` in the past answer "It counts for your streak: N day(s)" with the streak as it stood on that date, and it reads as today's number. To do: say "your streak on that day" there, or print today's streak. · checked and added 2026-12-09

## Done

What was built before this list existed is in the git history.

- **The middle result is called "solved, with help".** It was called `errors`, which read as a verdict on work that had in fact been solved. It is typed as `helped` and shown as "solved, with help". What it does has not changed: the item keeps its box. The old word is still accepted, and entries saved under it are read as `helped`. · built and tested 2026-12-03
- **Learning done outside the tool can be logged.** The log took only practice with a result, so videos or a chapter that someone went through on their own left no trace, and for some people a record of everything they did is what keeps them going. `learned "<title>"` writes it to the log as it is said, with an optional source, time and note. It counts for the streak and has its own line in `progress`; it is not a rep and not a problem, and nothing is scheduled to come back. · built and tested 2026-12-09
- **The learning backlog keeps what is saved by topic and can find it again.** It held single lines for the next big thing to learn, so someone collecting posts and videos on a subject for later had no list for that subject and no way to ask for one, or for something that fits a free 40 minutes. Now a saved thing goes under its topic (a new topic starts in Inbox), with what kind of thing it is, how long it takes and when it was written. "What do I have on" a topic and "I have 40 minutes" look through the whole file. Starting a topic begins with a pass that drops what has become outdated. These are rules in `modes/backlog.md`; the script still has no code for the backlog, so nothing checks the file. · built 2026-12-10
- **The learning backlog is protected from a lost line.** It is one personal file outside git, changed by hand at every save, and nothing could rebuild it. The rule that nothing is ever deleted from it had nothing behind it. Now the file is copied to `profile/backups/` before a change and compared with the copy afterwards, with a command such as `diff`, and a line that is gone without a reason is put back. The whole file is never written again from memory. This is a rule in `modes/backlog.md`, not code: the copy and the comparison are made with the agent's own commands, and no test covers them. · built and tried by hand on a copy of a real file 2026-12-10
- **The streak and everything logged, as a page to look at.** `progress` prints numbers and bars, and a learner asked for a picture that keeps them going. `page` draws one HTML file, `data/progress.html`: the streak as one large number with the next milestone, a calendar of the days, everything logged added up over time, and the list of what was done, day by day. It is drawn again each time something is logged or the practice days change, and `page --open` opens it in the browser. It shows the whole log, whatever the course, and loads nothing from outside. It shows no results and nothing of the task bank, on purpose: the bars of the pillars are still only in `progress`. The days of a streak are now walked in one place, for the count and for the page. · built and tested 2026-12-11

## Dropped

Nothing yet.
