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
- **A web view of progress.** It would read the same files.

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

## Done

Nothing yet. What was built before this list existed is in the git history.

## Dropped

Nothing yet.
