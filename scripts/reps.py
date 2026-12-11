#!/usr/bin/env python3
"""tech-learning: the deterministic core.

Decides what is due today, records results, runs task tests and reports
progress. Standard library only, so it runs on any Python 3.9+.

    python3 scripts/reps.py today            # today's session (stable for the day)
    python3 scripts/reps.py start <task_id>  # copy a task's starter file into work/
    python3 scripts/reps.py check <task_id>  # run the task's tests against work/
    python3 scripts/reps.py record <task_id> clean|helped|failed [--note "..."]
    python3 scripts/reps.py outside "<title>" clean|helped|failed   # practice done elsewhere counts too
    python3 scripts/reps.py learned "<title>" [--minutes N]         # so does a video or a chapter you went through
    python3 scripts/reps.py progress         # streak, progress bars, readiness
    python3 scripts/reps.py page             # the streak and everything logged, as one page to look at
    python3 scripts/reps.py study --topic <name> # deep dives: the next unit of a topic
    python3 scripts/reps.py library              # what is in the rotation, per topic
    python3 scripts/reps.py flag <id|topic:name> on|off   # personal flags (profile/focus.json)
    python3 scripts/reps.py set theory_per_day 10         # session size, goals, practice days
    python3 scripts/reps.py course               # courses: your own subject with its own shape of day
    python3 scripts/reps.py triage               # the fast pass: mark unseen cards --known or --weak
    python3 scripts/reps.py import-anki <file>   # turn an Anki text export into theory cards
    python3 scripts/reps.py rebuild              # rebuild progress from the log, if the file is lost or damaged

Add --json to today / progress for machine-readable output.
"""
import argparse
import ast
from collections import Counter
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TASKS_DIR = Path(os.environ.get("REPS_TASKS_DIR", ROOT / "tasks"))
DATA = Path(os.environ.get("REPS_DATA_DIR", ROOT / "data"))
WORK = Path(os.environ.get("REPS_WORK_DIR", ROOT / "work"))
PROGRESS = DATA / "progress.json"
LOG = DATA / "log.jsonl"
TODAY = DATA / "today.json"
BUG_LOG = DATA / "bug-log.md"
PAGE = DATA / "progress.html"       # the streak and everything logged, as one page: drawn from the log
TRIAGE = DATA / "triage.json"        # cards marked "weak" in the fast pass: they come first as new cards
PROFILE = Path(os.environ.get("REPS_PROFILE_DIR", ROOT / "profile"))
FOCUS = PROFILE / "focus.json"      # personal flags: which topics and cards are in the rotation
TOPIC_DEFAULTS = ROOT / "config" / "topics.json"

# Leitner boxes: a task in box N comes back after INTERVALS[N] days.
INTERVALS = {1: 1, 2: 2, 3: 4, 4: 8, 5: 16}
MASTERED_BOX = 4
# A check that runs longer than this is stopped: most likely a loop that never ends.
CHECK_SECONDS = int(os.environ.get("REPS_CHECK_SECONDS", 60))

THEORY_PER_DAY = 5      # cards per session, unless the course or you say otherwise
                        # reviews take at most 60% of those, unless you set theory_reviews

TYPES = ("warmup", "theory", "oop", "debug", "pattern", "case", "unit")
CODING = ("warmup", "oop", "debug", "pattern")
RESULTS = ("clean", "helped", "failed")
LEARNING = "learning"   # the type of a log entry made by `learned`: something you went through, with no result
# "helped" is a solve with help: a hint, or a bug that a test or the review caught. Until December 2026 it
# was called "errors". That word is still accepted, and a log line or a saved state that holds it is read
# as "helped".
OLD_RESULTS = {"errors": "helped"}
RESULT_WORDS = {"clean": "clean", "helped": "solved, with help", "failed": "failed"}     # as a person reads it
WEEKDAYS = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")
SLOTS = ("warmup", "theory", "main", "redo", "case")

# A course is a set of tasks plus the shape of a day: which parts a session has and what goes in them.
# Shared courses live in config/courses/, your own in profile/courses/. Nobody is put in a course: a new
# person chooses one, or makes their own. A task with no "course" field belongs to the ready-made course
# the tool ships with.
COURSES = ROOT / "config" / "courses"
MY_COURSES = PROFILE / "courses"
BUNDLED_COURSE = "interview"
# What a new course looks like until its owner says otherwise: cards and study units, nothing else.
NEW_COURSE = {
    "title": "",
    "cards_per_day": THEORY_PER_DAY,
    "warmup": False,            # a short snippet to type before the cards
    "main": "units",            # "units": the next study unit | "week": by weekday, see "week" | "none"
    "week": {},                 # weekday -> pattern | oop | debug | free | unit | none
    "redo": False,              # one coding task that is due again
    "case": "off",              # an "explain it in 90 seconds" card: "off", "daily" or a weekday
    "order": list(SLOTS),       # the order the parts of a session come in
    "pillars": {"Cards": ["theory", "case"], "Units": ["unit"]},
}
MAIN_FALLBACK = {"pattern": ["pattern", "oop", "debug"], "oop": ["oop", "debug", "pattern"],
                 "debug": ["debug", "oop", "pattern"], "free": ["pattern", "oop", "debug"]}


# ---------- loading and saving ----------

def load_focus():
    """Topic weights (defaults overlaid with personal ones) and per-card flags."""
    weights = {k: v for k, v in load_json(TOPIC_DEFAULTS, {}).items() if not k.startswith("_")}
    focus = load_json(FOCUS, {})
    personal = focus.get("topics", {})
    weights.update(personal)
    return weights, personal, focus.get("cards", {}), set(focus.get("solved_before", []))


def new_on_leetcode(task):
    """A LeetCode problem you had not solved before you started here: it counts toward a LeetCode goal."""
    return "leetcode.com" in task.get("url", "") and not task.get("_solved_before")


def in_rotation(item, weights, personal, card_flags):
    """A card flag wins. Otherwise: 'off' is out, 'parked' needs its topic switched on by you,
    'active' is in unless its topic weight is 0."""
    flag = card_flags.get(item["id"])
    if flag in ("on", "off"):
        return flag == "on"
    status = item.get("status", "active")
    topic = item.get("topic")
    if status == "off":
        return False
    if status == "parked":
        return personal.get(topic, 0) > 0
    return weights.get(topic, 1) > 0


def load_tasks(include_all=False):
    """Tasks from tasks/*.json, in file order then list order. Only tasks in rotation unless include_all."""
    tasks = []
    seen = set()
    weights, personal, card_flags, solved_before = load_focus()
    for path in sorted(TASKS_DIR.glob("*.json")):
        for item in json.loads(path.read_text(encoding="utf-8")):
            if item["type"] not in TYPES:
                sys.exit(f"{path.name}: task {item.get('id')} has unknown type {item['type']!r}")
            if item["id"] in seen:
                sys.exit(f"{path.name}: duplicate task id {item['id']!r}")
            seen.add(item["id"])
            item["_order"] = len(seen)
            item["_weight"] = weights.get(item.get("topic"), 1)
            item["_in"] = in_rotation(item, weights, personal, card_flags)
            item["_solved_before"] = item["id"] in solved_before
            if item["_in"] or include_all:
                tasks.append(item)
    return tasks


def load_json(path, default):
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except ValueError:
        if path == TODAY:
            return default                      # only a saved pick: it is simply made again
        hint = " Run: python3 scripts/reps.py rebuild" if path == PROGRESS else ""
        sys.exit(f"{path} is damaged and cannot be read.{hint}")


def save_text(path, text):
    """The whole file or nothing: write a temporary file, then swap it in with one rename."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(text, encoding="utf-8")
    os.replace(temporary, path)


def save_json(path, value):
    save_text(path, json.dumps(value, indent=2, ensure_ascii=False) + "\n")


def read_log():
    """Every result ever recorded, oldest first. A line that cannot be read (cut short by a crash) is skipped."""
    if not LOG.exists():
        return []
    entries = []
    for line in LOG.read_text(encoding="utf-8").splitlines():
        try:
            entry = json.loads(line) if line.strip() else None
        except ValueError:
            entry = None
        if isinstance(entry, dict) and {"date", "id", "result"} <= entry.keys():
            entry["result"] = OLD_RESULTS.get(str(entry["result"]), entry["result"])
            entries.append(entry)
    return entries


def load_progress():
    """What is saved for each item. A state saved under the old name of a result is read under the new one."""
    progress = load_json(PROGRESS, {})
    for state in progress.values():
        if isinstance(state, dict) and state.get("last_result") in OLD_RESULTS:
            state["last_result"] = OLD_RESULTS[state["last_result"]]
    return progress


def a_result(text):
    """A result as it was typed. The old name of "helped" is still understood."""
    return OLD_RESULTS.get(text, text)


def a_date(text):
    try:
        date.fromisoformat(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{text!r} is not a date like 2026-12-01")
    return text


def today_date(args):
    return date.fromisoformat(args.date) if getattr(args, "date", None) else date.today()


# ---------- courses ----------

def course_names():
    found = {path.stem for folder in (COURSES, MY_COURSES) if folder.exists() for path in folder.glob("*.json")}
    return sorted(found | {BUNDLED_COURSE})


def load_recipe(course):
    """The shape of a day for a course. Your own file wins over a shared one; a missing key takes its default."""
    for folder in (MY_COURSES, COURSES):
        path = folder / f"{course}.json"
        if path.exists():
            recipe = dict(NEW_COURSE, **load_json(path, {}))
            recipe["order"] = [s for s in recipe["order"] if s in SLOTS] + [s for s in SLOTS if s not in recipe["order"]]
            recipe["name"] = course
            return recipe
    sys.exit(f"No course called {course!r}. Courses: {', '.join(course_names())}. "
             f"Make one with: python3 scripts/reps.py course new {course}")


def course_list():
    tasks = load_tasks()
    return [{"name": name, "title": load_recipe(name)["title"], "items": len(in_course(tasks, name)),
             "yours": (MY_COURSES / f"{name}.json").exists()} for name in course_names()]


def active_course(args=None):
    """The course a command works on: --course, else the one chosen with `course use`. There is no
    default: someone who has not chosen yet is told how to, and is not dropped into a course."""
    course = getattr(args, "course", None) or load_json(FOCUS, {}).get("course")
    if course:
        return course
    ready = "\n".join(f"  {c['name']:<14} {c['title'] or '-'} ({c['items']} items)" for c in course_list())
    sys.exit("No course is in use yet. A course is what you are here to learn, with its own shape of day.\n\n"
             f"Ready to use:\n{ready}\n\n"
             "Use one:        python3 scripts/reps.py course use NAME\n"
             "Make your own:  python3 scripts/reps.py course new NAME\n"
             "With Claude:    say what you want to learn, and it sets a course up with you (modes/setup.md).")


def in_course(tasks, course):
    return [t for t in tasks if t.get("course", BUNDLED_COURSE) == course]


def today_file(course):
    return TODAY if course == BUNDLED_COURSE else DATA / f"today.{course}.json"


def practice_days():
    """The weekdays you practise on. A missed day breaks the streak only if it is one of these."""
    chosen = load_json(FOCUS, {}).get("settings", {}).get("practice_days")
    return [d for d in WEEKDAYS if d in chosen] if chosen else list(WEEKDAYS[:5])


# ---------- scheduling ----------

def is_due(task, progress, day):
    state = progress.get(task["id"])
    return state is None or state["due"] <= day.isoformat()


def settings(recipe):
    """Session sizes. The course gives the number of cards; your own theory_per_day and theory_reviews
    (reps.py set ...) apply to the default course."""
    personal = load_json(FOCUS, {}).get("settings", {}) if recipe["name"] == BUNDLED_COURSE else {}
    per_day = int(personal.get("theory_per_day", recipe["cards_per_day"]))
    reviews = int(personal.get("theory_reviews", max(1, round(per_day * 0.6))))
    return {"theory_per_day": per_day, "theory_reviews": min(reviews, per_day)}


def group(task):
    return task.get("topic") or task.get("pattern") or task["type"]


def daily_share(task, day):
    """A number between 0 and 1 that is the same all day and different the next day. Sorted largest first
    it gives a new order every day, in which a card's chance to come early grows with its topic's weight:
    a card from a topic with weight 3 is three times as likely to be next as one from a topic with weight 1."""
    digest = hashlib.sha256(f"{day.isoformat()}:{task['id']}".encode()).hexdigest()
    uniform = (int(digest[:13], 16) + 1) / (16 ** 13 + 1)
    weight = task["_weight"] if task["_weight"] > 0 else 1       # a card switched on by hand in a topic that is off
    return uniform ** (1.0 / weight)


def pick_session(tasks, progress, day, keep=None, recipe=None):
    """Today's session for one course: `tasks` are that course's tasks and `recipe` is the shape of its day.
    `keep` holds, per slot, the items already done today: they stay in the session and use up their
    places, so a re-pick in the middle of a day never hands out a second helping."""
    recipe = recipe or load_recipe(BUNDLED_COURSE)
    keep = {slot: list((keep or {}).get(slot, [])) for slot in SLOTS}
    by_type = {name: [t for t in tasks if t["type"] == name] for name in TYPES}
    chosen = {task_id for ids in keep.values() for task_id in ids}
    weak = {card_id: place for place, card_id in enumerate(load_json(TRIAGE, {}).get("weak", []))}
    size = settings(recipe)
    weekday = WEEKDAYS[day.weekday()]

    def reviews(kind):
        """Seen tasks that are due again. What went wrong comes first, so it is not left waiting behind
        a pile of older reviews; then the oldest due date."""
        pool = [t for t in by_type[kind] if t["id"] in progress and is_due(t, progress, day)
                and t["id"] not in chosen]
        return sorted(pool, key=lambda t: (progress[t["id"]]["last_result"] not in ("helped", "failed"),
                                           progress[t["id"]]["due"], t["_order"]))

    def fresh(kind):
        """Tasks never done, in curriculum order. Theory cards: mixed by topic weight, reshuffled daily."""
        pool = [t for t in by_type[kind] if t["id"] not in progress and t["id"] not in chosen]
        if kind == "theory":
            # Cards marked weak come first, in the order they were marked. The rest are mixed by topic
            # weight (see daily_share). The mix changes every day, so a card that was listed but not
            # answered does not keep its place.
            return sorted(pool, key=lambda t: (weak.get(t["id"], len(weak)), -daily_share(t, day), t["_order"]))
        if kind == "pattern":
            # Rotate through the topics, so matrix, hash map, ML coding ... take turns.
            done = Counter(group(t) for t in by_type[kind] if t["id"] in progress)
            rank, position = {}, Counter()
            # Within a topic: pinned tasks, then problems not solved before, then redos of old ones.
            for t in sorted(pool, key=lambda t: (-t.get("priority", 0), t["_solved_before"], t["_order"])):
                rank[t["id"]] = done[group(t)] + position[group(t)]
                position[group(t)] += 1
            return sorted(pool, key=lambda t: (rank[t["id"]], -t["_weight"], t["_order"]))
        return pool

    def take(pool, count=1):
        picked = pool[:count]
        chosen.update(t["id"] for t in picked)
        return picked

    session = {"date": day.isoformat(), **keep}

    # Warm-up: one that went wrong and is due again, otherwise the next new snippet.
    # A clean one comes back only when there is no new snippet left.
    if recipe["warmup"] and not session["warmup"]:
        wrong = [t for t in reviews("warmup") if progress[t["id"]]["last_result"] != "clean"]
        session["warmup"] = [t["id"] for t in (take(wrong) or take(fresh("warmup")) or take(reviews("warmup")))]

    # Theory: reviews up to the cap in settings(), filled with new cards, then more reviews if short.
    # The day opens with a new card; the reviews follow it.
    room = max(size["theory_per_day"] - len(session["theory"]), 0)
    due = take(reviews("theory"), min(size["theory_reviews"], room))
    new = take(fresh("theory"), room - len(due))
    more = take(reviews("theory"), room - len(due) - len(new))
    session["theory"] += [t["id"] for t in new[:1] + due + new[1:] + more]

    # Main task. In a study course it is the next unit. With a weekly plan it is new material of the
    # day's type, falling back to other types and then to reviews.
    if not session["main"]:
        plan = {"units": "unit", "week": recipe["week"].get(weekday, "none")}.get(recipe["main"], "none")
        main = []
        if plan == "unit":
            unit, _ = next_unit([u for u in by_type["unit"] if u["id"] not in chosen], progress, day)
            main = take([unit]) if unit else []
        else:
            order = MAIN_FALLBACK.get(plan, [])
            for kind in order:
                main = take(fresh(kind))
                if main:
                    break
            if not main:
                for kind in order:
                    main = take(reviews(kind))
                    if main:
                        break
        session["main"] = [t["id"] for t in main]

    # Redo: one coding task that is due again. Tasks that went wrong come first.
    if recipe["redo"] and not session["redo"]:
        pool = [t for kind in ("pattern", "oop", "debug") for t in reviews(kind)]
        pool.sort(key=lambda t: (progress[t["id"]]["last_result"] == "clean", progress[t["id"]]["due"], t["_order"]))
        session["redo"] = [t["id"] for t in take(pool)]

    if recipe["case"] in ("daily", weekday) and not session["case"]:
        # Like the warm-up: a case that went wrong and is due, then a new one, then a clean one.
        wrong = [t for t in reviews("case") if progress[t["id"]]["last_result"] != "clean"]
        session["case"] = [t["id"] for t in (take(wrong) or take(fresh("case")) or take(reviews("case")))]
    return session


def get_session(tasks, progress, day, recipe, refresh=False):
    """The saved session for the day, or a new pick. A change of settings or flags marks the saved one
    stale: it is then picked again around what is already done. `refresh` asks for a whole new helping."""
    saved_in = today_file(recipe["name"])
    saved = load_json(saved_in, None)
    same_day = bool(saved) and saved.get("date") == day.isoformat()
    if same_day and not refresh and not saved.get("stale"):
        return saved
    keep = None
    if same_day and not refresh:
        done = {entry["id"] for entry in read_log() if entry["date"] == day.isoformat()}
        keep = {slot: [i for i in saved.get(slot, []) if i in done] for slot in SLOTS}
    session = pick_session(tasks, progress, day, keep, recipe)
    save_json(saved_in, session)
    return session


def mark_session_stale():
    """Settings or flags changed: today's saved sessions are picked again around what is already done."""
    for path in (sorted(DATA.glob("today*.json")) if DATA.exists() else []):
        saved = load_json(path, None)
        if saved:
            saved["stale"] = True
            save_json(path, saved)


# ---------- progress ----------

def streaks(log, day, days=None):
    """Current and longest streak. Only a missed practice day breaks it: by default Monday to Friday,
    so a missed Saturday or Sunday does not."""
    days = days or practice_days()
    practised = {date.fromisoformat(entry["date"]) for entry in log}
    if not practised:
        return 0, 0

    def is_weekend(d):                     # a day off: not one of your practice days
        return WEEKDAYS[d.weekday()] not in days

    longest = run = 0
    cursor = min(practised)
    while cursor <= max(practised):
        if cursor in practised:
            run += 1
            longest = max(longest, run)
        elif not is_weekend(cursor):
            run = 0
        cursor += timedelta(days=1)

    return len(streak_days(log, day, days)[0]), longest


def streak_days(log, day, days=None):
    """The days of the current streak, oldest first, and the days off that lie between two of them.
    The streak is counted from these days, and the progress page draws them."""
    days = days or practice_days()
    practised = {date.fromisoformat(entry["date"]) for entry in log}
    if not practised:
        return [], []
    first = min(practised)
    lit, between, passed = [], [], []
    cursor = day
    if cursor not in practised:          # today not done yet: the streak still stands
        cursor -= timedelta(days=1)
    while cursor >= first:
        if cursor in practised:
            if lit:
                between += passed        # days off with a practised day on either side
            passed = []
            lit.append(cursor)
        elif WEEKDAYS[cursor.weekday()] not in days:     # a day off: it does not break the streak
            passed.append(cursor)
        else:
            break
        cursor -= timedelta(days=1)
    return sorted(lit), sorted(between)


def hours_and_minutes(minutes):
    """65 -> '1 h 05 min', 45 -> '45 min'."""
    hours, rest = divmod(int(minutes), 60)
    return f"{hours} h {rest:02d} min" if hours else f"{rest} min"


def bar(done, total, width=20):
    filled = round(width * done / total) if total else 0
    return "[" + "#" * filled + "." * (width - filled) + "]"


def log_report(log, day):
    """What the log alone says, whatever the course: the streak, the week, and how much was logged."""
    days = practice_days()
    current, longest = streaks(log, day, days)
    week_start = day - timedelta(days=day.weekday())
    week_days = {entry["date"] for entry in log if entry["date"] >= week_start.isoformat()}
    learned = [entry for entry in log if entry.get("type") == LEARNING]
    return {
        "date": day.isoformat(),
        "streak": current,
        "longest_streak": longest,
        "days_this_week": len(week_days),
        "practice_days": days,
        "practised_today": day.isoformat() in {entry["date"] for entry in log},
        "total_reps": len(log) - len(learned),
        "outside": sum(1 for entry in log if entry.get("outside")),
        "learning": {"logged": len(learned), "minutes": sum(int(entry.get("minutes") or 0) for entry in learned)},
    }


def progress_report(tasks, progress, log, day, recipe=None):
    recipe = recipe or load_recipe(BUNDLED_COURSE)
    pillars = {}
    for name, kinds in recipe["pillars"].items():
        group = [t for t in tasks if t["type"] in kinds]
        if not group:
            continue                     # a pillar with nothing in it is not shown
        seen = [t for t in group if t["id"] in progress]
        mastered = [t for t in seen if progress[t["id"]]["box"] >= MASTERED_BOX]
        pillars[name] = {"total": len(group), "seen": len(seen), "mastered": len(mastered)}
    last_patterns = [entry["result"] for entry in log if entry.get("type") == "pattern"][-10:]
    counts_problems = any("pattern" in kinds for kinds in recipe["pillars"].values())
    goal = load_json(FOCUS, {}).get("settings", {})
    leetcode_goal = None
    if "leetcode_target" in goal:
        fresh_ids = {t["id"] for t in tasks if new_on_leetcode(t)}
        solved = {entry["id"] for entry in log if entry["id"] in fresh_ids and entry["result"] in ("clean", "helped")}
        base = int(goal.get("leetcode_baseline", 0))
        leetcode_goal = {"baseline": base, "solved_here": len(solved), "total": base + len(solved),
                         "target": int(goal["leetcode_target"])}
    return {
        "course": recipe["name"],
        "leetcode_goal": leetcode_goal if counts_problems else None,
        **log_report(log, day),
        "pillars": pillars,
        "pattern_readiness": ({"clean": last_patterns.count("clean"), "of": len(last_patterns), "target": 8}
                              if counts_problems else None),
    }


def print_progress(report):
    days, goal_days = report["days_this_week"], len(report["practice_days"])
    week = f"{days}/{goal_days} days" if days <= goal_days else f"{days} days"      # an extra day on top
    print(f"Streak: {report['streak']} day(s)   longest: {report['longest_streak']}   "
          f"this week: {week}   total reps: {report['total_reps']}")
    for name, numbers in report["pillars"].items():
        print(f"  {name:<9}{bar(numbers['mastered'], numbers['total'])} "
              f"{numbers['mastered']}/{numbers['total']} mastered, {numbers['seen']} seen")
    goal = report.get("leetcode_goal")
    if goal:
        print(f"  LeetCode {bar(goal['total'], goal['target'])} {goal['total']}/{goal['target']} "
              f"({goal['baseline']} before + {goal['solved_here']} here)")
    ready = report["pattern_readiness"]
    if ready:
        print(f"  Problem readiness: {ready['clean']}/{ready['of']} of the last pattern problems clean "
              f"(target {ready['target']} of 10)")
    if report.get("outside"):
        print(f"  Outside practice: {report['outside']} logged (counted in the streak and the reps)")
    learning = report.get("learning") or {}
    if learning.get("logged"):
        time = f", {hours_and_minutes(learning['minutes'])}" if learning["minutes"] else ""
        print(f"  Learning: {learning['logged']} logged{time} (counted in the streak, not in the reps)")


# ---------- the progress page ----------

def page_module():
    """scripts/page.py, loaded from beside this file, whatever the import path is."""
    spec = importlib.util.spec_from_file_location("reps_page", Path(__file__).resolve().parent / "page.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def draw_page(day=None):
    """Draw the progress page from the log and save it whole. It shows the log, whatever the course."""
    text = page_module().build(sys.modules[__name__], read_log(), day or date.today(), datetime.now())
    save_text(PAGE, text)
    return PAGE


def redraw_page():
    """The log or the practice days changed: the page is drawn again, so it is never behind. A page that
    cannot be drawn must not cost a result that is already written down: say so in one line and go on."""
    try:
        draw_page()
    except (Exception, SystemExit) as error:
        print(f"The progress page was not drawn again ({type(error).__name__}: {error}). "
              "Nothing else is affected. Try: python3 scripts/reps.py page", file=sys.stderr)


# ---------- commands ----------

def cmd_today(args):
    recipe = load_recipe(active_course(args))
    tasks = load_tasks()
    mine = in_course(tasks, recipe["name"])
    index = {t["id"]: t for t in tasks}
    progress = load_progress()
    day = today_date(args)
    session = get_session(mine, progress, day, recipe, refresh=args.refresh)
    done_today = {entry["id"] for entry in read_log() if entry["date"] == day.isoformat()}
    report = progress_report(mine, progress, read_log(), day, recipe)
    if args.json:
        # The parts of the session, in the order this course wants them worked.
        full = {slot: [dict({k: v for k, v in index[i].items() if not k.startswith("_")},
                            done=i in done_today, box=progress.get(i, {}).get("box", 0),
                            **({"new_on_leetcode": True} if new_on_leetcode(index[i]) else {}))
                       for i in session.get(slot, []) if i in index]
                for slot in recipe["order"]}
        print(json.dumps({"date": session["date"], "course": recipe["name"], "session": full, "progress": report},
                         indent=2, ensure_ascii=False))
        return
    print(f"Session for {day.strftime('%A %d %B %Y')}  ·  {recipe['title'] or recipe['name']}")
    print_progress(report)
    labels = {"warmup": "Warm-up", "theory": "Theory cards", "main": "Main task", "redo": "Redo", "case": "Case card"}
    if not any(i in index for slot in SLOTS for i in session.get(slot, [])):
        print("\nNothing here yet. A course gets its cards and units from your material: start a deep dive"
              " (modes/study.md) or add cards (modes/add.md).")
    for slot, label in ((slot, labels[slot]) for slot in recipe["order"]):
        ids = [i for i in session.get(slot, []) if i in index]
        if not ids:
            continue
        print(f"\n{label}:")
        for task_id in ids:
            task = index[task_id]
            mark = "x" if task_id in done_today else " "
            where = task.get("url") or task.get("readme") or ""
            print(f"  [{mark}] {task_id}  {task['title']}" + (f"  ({where})" if where else ""))


def find_task(task_id):
    """A task by id, whether or not it is in the rotation: a task you switched off can still be finished."""
    task = {t["id"]: t for t in load_tasks(include_all=True)}.get(task_id)
    if task is None:
        sys.exit(f"Unknown task id: {task_id}")
    return task


def cmd_start(args):
    task = find_task(args.task_id)
    WORK.mkdir(parents=True, exist_ok=True)
    target = WORK / f"{task['id']}.py"
    progress = load_progress()
    state = progress.get(task["id"])
    if target.exists():
        # A redo is done from a blank file. The file is a redo's old solution when the task has a result
        # and no blank file has been handed out since that result.
        if state is None or state.get("blank_since") == state["last"]:
            print(f"Already there: {target}")
            return
        kept = WORK / f"{task['id']}.{state['last']}.py"
        number = 1
        while kept.exists():
            number += 1
            kept = WORK / f"{task['id']}.{state['last']}.{number}.py"
        target.rename(kept)
        print(f"This is a redo, so you start from a blank file. Your earlier solution is kept as: {kept}")
    starter = task.get("starter")
    if starter:
        shutil.copyfile(ROOT / starter, target)
    else:
        target.write_text(f"# {task['id']}: {task['title']}\n\n", encoding="utf-8")
    if state is not None:
        state["blank_since"] = state["last"]
        save_json(PROGRESS, progress)
    print(f"Write your solution in: {target}")


def missing_names(test_path, work_path, module):
    """Names the tests import from the solution file that the file does not define at its top level."""
    try:
        needed = [alias.name for node in ast.walk(ast.parse(test_path.read_text(encoding="utf-8")))
                  if isinstance(node, ast.ImportFrom) and node.module == module for alias in node.names]
        body = ast.parse(work_path.read_text(encoding="utf-8")).body
    except SyntaxError:
        return []
    defined = set()
    for node in body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            defined.add(node.name)
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            defined.update(target.id for target in targets if isinstance(target, ast.Name))
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            defined.update((alias.asname or alias.name).split(".")[0] for alias in node.names)
    return [name for name in needed if name not in defined]


def cmd_check(args):
    task = find_task(args.task_id)
    if not task.get("test"):
        sys.exit(f"{args.task_id} has no local tests (check it on the linked site, or by review).")
    solution = WORK / f"{task['id']}.py"
    if not solution.exists():
        sys.exit(f"No solution yet. Run: python3 scripts/reps.py start {task['id']}")
    env = dict(os.environ, PYTHONPATH=str(WORK), PYTHONDONTWRITEBYTECODE="1")
    try:
        result = subprocess.run([sys.executable, str(ROOT / task["test"])], env=env,
                                capture_output=True, text=True, timeout=CHECK_SECONDS)
    except subprocess.TimeoutExpired:
        sys.exit(f"The tests did not finish in {CHECK_SECONDS} seconds. Look for a loop that never ends.")
    missing = missing_names(ROOT / task["test"], solution, task["id"])
    if missing and "ImportError" in result.stderr:
        # The tests could not even start: say what is missing instead of showing a traceback.
        print(f"Not defined yet in {solution.name}: {', '.join(missing)}.")
        print("The tests need these names. Write them, then run the check again.")
        sys.exit(1)
    sys.stdout.write(result.stdout)
    sys.stderr.write(result.stderr)
    sys.exit(result.returncode)


def next_state(state, result, day):
    """Leitner: a clean result moves the task up one box, helped keeps the box, failed sends it back to box 1."""
    state = state or {"box": 0, "seen": 0}
    previous = max(state["box"], 1)
    box = min(previous + 1, 5) if result == "clean" else previous if result == "helped" else 1
    return {"box": box, "seen": state["seen"] + 1, "last": day.isoformat(),
            "due": (day + timedelta(days=INTERVALS[box])).isoformat(), "last_result": result}


def append_to_log(entry):
    """The log is the record of truth: progress.json can be rebuilt from it. One line per result."""
    DATA.mkdir(parents=True, exist_ok=True)
    cut_short = LOG.exists() and LOG.stat().st_size > 0 and not LOG.read_bytes().endswith(b"\n")
    with LOG.open("a", encoding="utf-8") as handle:
        handle.write(("\n" if cut_short else "") + json.dumps(entry, ensure_ascii=False) + "\n")


def cmd_record(args):
    task = find_task(args.task_id)
    day = today_date(args)
    progress = load_progress()
    entry = {"ts": datetime.now().isoformat(timespec="seconds"), "date": day.isoformat(),
             "id": task["id"], "type": task["type"], "result": args.result}
    if args.note:
        entry["note"] = args.note
    append_to_log(entry)                              # the log first: progress can be rebuilt from it
    state = next_state(progress.get(task["id"]), args.result, day)
    progress[task["id"]] = state
    save_json(PROGRESS, progress)
    if args.note:
        add_to_bug_log(day, f"`{task['id']}`", args.result, args.note)
    print(f"Recorded {task['id']}: {RESULT_WORDS[args.result]}. Box {state['box']}, back on {state['due']}.")
    redraw_page()


def cmd_rebuild(args):
    """Rebuild progress.json from the log, for when the file is lost or damaged. Cards marked known in the
    fast pass are not in the log; they are kept only if the old file can still be read."""
    known = {}
    if PROGRESS.exists():
        try:
            old = json.loads(PROGRESS.read_text(encoding="utf-8"))
            known = {i: s for i, s in old.items() if isinstance(s, dict) and s.get("last_result") == "known"}
        except ValueError:
            pass
        shutil.copyfile(PROGRESS, PROGRESS.with_name("progress.before-rebuild.json"))
    progress, replayed = {}, 0
    for entry in read_log():
        if entry.get("outside") or entry["result"] not in RESULTS:
            continue
        progress[entry["id"]] = next_state(progress.get(entry["id"]), entry["result"], date.fromisoformat(entry["date"]))
        replayed += 1
    for card_id, state in known.items():
        progress.setdefault(card_id, state)
    save_json(PROGRESS, progress)
    mark_session_stale()
    print(f"Rebuilt progress for {len(progress)} item(s) from {replayed} logged result(s)."
          + (" The old file is kept as progress.before-rebuild.json." if PROGRESS.with_name("progress.before-rebuild.json").exists() else ""))


def add_to_bug_log(day, what, result, note):
    if not BUG_LOG.exists():
        BUG_LOG.write_text("# Bug log\n\nOne line per mistake. Read it before each session.\n\n", encoding="utf-8")
    with BUG_LOG.open("a", encoding="utf-8") as handle:
        handle.write(f"- {day.isoformat()} · {what} · {RESULT_WORDS.get(result, result)} · {note}\n")


def title_slug(title):
    return "-".join("".join(ch if ch.isalnum() else " " for ch in title.lower()).split())[:40]


def cmd_outside(args):
    """Practice done outside the tool: a puzzle site, a contest, a book. It is logged like any other
    result, so it counts for the streak and, as a problem, for readiness. Nothing is scheduled to come back."""
    day = today_date(args)
    title = " ".join(args.title.split())
    if not title:
        sys.exit('Give the practice a title, for example: outside "Advent of Code, day 1" helped')
    DATA.mkdir(parents=True, exist_ok=True)
    entry = {"ts": datetime.now().isoformat(timespec="seconds"), "date": day.isoformat(),
             "id": f"outside:{day.isoformat()}:{title_slug(title)}", "type": args.type, "result": args.result,
             "title": title, "outside": True}
    if args.url:
        entry["url"] = args.url
    if args.note:
        entry["note"] = args.note
    append_to_log(entry)
    if args.note:
        add_to_bug_log(day, f"outside: {title}", args.result, args.note)
    current, _ = streaks(read_log(), day)
    print(f"Logged outside practice: {title} ({RESULT_WORDS[args.result]}). It counts for your streak: {current} day(s).")
    redraw_page()


def cmd_learned(args):
    """Learning done outside the tool: videos, a chapter, a talk. It is written down as you say it, with
    no result: nothing is checked and nothing is scheduled to come back. It counts for the streak, and
    progress shows it on its own line, apart from the reps."""
    day = today_date(args)
    title = " ".join(args.title.split())
    if not title:
        sys.exit('Say what you went through, for example: learned "Neural networks, videos 1 to 4" --minutes 60')
    if args.minutes is not None and args.minutes <= 0:
        sys.exit("--minutes takes a whole number above 0, for example --minutes 45")
    entry = {"ts": datetime.now().isoformat(timespec="seconds"), "date": day.isoformat(),
             "id": f"learned:{day.isoformat()}:{title_slug(title)}", "type": LEARNING, "result": "done",
             "title": title}
    for key in ("source", "minutes", "note"):
        if getattr(args, key):
            entry[key] = getattr(args, key)
    append_to_log(entry)
    current, _ = streaks(read_log(), day)
    time = f" ({hours_and_minutes(args.minutes)})" if args.minutes else ""
    print(f"Logged learning: {title}{time}. It counts for your streak: {current} day(s).")
    redraw_page()


def cmd_progress(args):
    recipe = load_recipe(active_course(args))
    tasks = in_course(load_tasks(), recipe["name"])
    report = progress_report(tasks, load_progress(), read_log(), today_date(args), recipe)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print_progress(report)


def cmd_page(args):
    """The streak, the days and everything logged, as one page to look at: data/progress.html.
    It is drawn again by itself each time something is logged, so this command is for seeing it:
    after a day with nothing logged, or with --open in your browser."""
    try:
        path = draw_page(today_date(args))
    except OSError as error:
        sys.exit(f"The progress page could not be saved: {error}")
    print(f"Your progress page: {path}")
    if args.open:
        import webbrowser               # only this option needs it
        if not webbrowser.open(path.resolve().as_uri()):
            print("No browser could be opened from here. Open the file yourself.")


def next_unit(units, progress, day):
    """The unit to work on now. One that went wrong and is due again comes first, then the next new
    unit. A clean one comes back only when no new unit is left."""
    due = sorted((u for u in units if u["id"] in progress and is_due(u, progress, day)),
                 key=lambda u: (progress[u["id"]]["due"], u["_order"]))
    wrong = [u for u in due if progress[u["id"]]["last_result"] != "clean"]
    new = [u for u in units if u["id"] not in progress]
    if wrong:
        return wrong[0], "went wrong last time"
    if new:
        return new[0], "new"
    if due:
        return due[0], "revisit"
    return None, "nothing due"


def cmd_study(args):
    """Deep dives: units made from a source, worked one at a time.
    study                    the topics that have units, and the next unit of each
    study --topic T          the next unit of one topic
    study --topic T --list   every unit of the topic with its state"""
    progress = load_progress()
    day = today_date(args)
    topics = {}
    for unit in in_course(load_tasks(), active_course(args)):
        if unit["type"] == "unit":
            topics.setdefault(unit.get("topic", "unit"), []).append(unit)
    if args.topic and args.topic not in topics:
        sys.exit(f"No units for topic {args.topic!r}. Topics with units: {', '.join(sorted(topics)) or 'none yet'}.")

    def public(unit):
        state = progress.get(unit["id"], {})
        return dict({k: v for k, v in unit.items() if not k.startswith("_")},
                    box=state.get("box", 0), last_result=state.get("last_result"), due=state.get("due"))

    report = []
    for name in ([args.topic] if args.topic else sorted(topics)):
        unit, why = next_unit(topics[name], progress, day)
        entry = {"topic": name, "total": len(topics[name]),
                 "done": sum(1 for u in topics[name] if u["id"] in progress),
                 "why": why, "next": public(unit) if unit else None}
        if args.list:
            entry["units"] = [public(u) for u in topics[name]]
        report.append(entry)
    if args.json:
        print(json.dumps({"date": day.isoformat(), "topics": report}, indent=2, ensure_ascii=False))
        return
    if not report:
        print("No units yet. A deep dive makes them from a source: see modes/study.md.")
    for entry in report:
        print(f"{entry['topic']}: {entry['done']} of {entry['total']} units done")
        for unit in entry.get("units", []):
            mark = {"clean": "x", "helped": "~", "failed": "~"}.get(unit["last_result"], " ")
            back = f"  (back on {unit['due']})" if unit["due"] else ""
            print(f"  [{mark}] {unit['id']}  {unit['title']}{back}")
        if entry["next"]:
            print(f"  next ({entry['why']}): {entry['next']['id']}  {entry['next']['title']}")
        else:
            print("  nothing due: every unit is done for now")


def cmd_import_anki(args):
    """Anki 'Notes in Plain Text' export (tab-separated) or 'Front;Back' lines -> theory cards."""
    source = Path(args.file)
    out = TASKS_DIR / "theory_anki.json"
    existing = load_json(out, [])
    fronts = {card["front"] for card in existing}
    added = 0
    for line in source.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        sep = "\t" if "\t" in line else ";"
        parts = [part.strip().strip('"') for part in line.split(sep)]
        if len(parts) < 2 or not parts[0] or parts[0] in fronts:
            continue
        fronts.add(parts[0])
        existing.append({"id": f"anki_{len(existing) + 1:04d}", "type": "theory", "title": parts[0][:70],
                         "front": parts[0], "back": parts[1], "tags": ["anki"]})
        added += 1
    save_json(out, existing)
    print(f"Imported {added} new card(s) into {out} ({len(existing)} in total).")


def cmd_triage(args):
    """The fast pass over theory cards never seen before.
    triage [--topic T] [--limit N]   list the next unseen cards (fronts only)
    triage --known ID ...            you know these: box 3, coming back spread over the next weeks
    triage --weak ID ...             you don't: they stay new and jump the queue"""
    tasks = [t for t in load_tasks() if t["type"] == "theory"]
    index = {t["id"]: t for t in tasks}
    progress = load_progress()
    triage = load_json(TRIAGE, {"weak": []})
    day = today_date(args)
    for card_id in (args.known or []) + (args.weak or []):
        if card_id not in index:
            sys.exit(f"No theory card in the rotation with id {card_id!r}.")
    if args.known or args.weak:
        spread = sum(1 for state in progress.values() if state.get("last_result") == "known" and state["due"] > day.isoformat())
        added = 0
        for card_id in args.known or []:
            if card_id in progress:
                continue
            due = day + timedelta(days=INTERVALS[3] + spread // 5)     # about five known cards come back per day
            progress[card_id] = {"box": 3, "seen": 0, "last": day.isoformat(), "due": due.isoformat(), "last_result": "known"}
            spread += 1
            added += 1
        # The weak list is a queue: first marked, first shown. A card that has been answered leaves it.
        waiting = [i for i in triage["weak"] if i not in progress]
        newly_weak = [i for i in dict.fromkeys(args.weak or []) if i not in progress and i not in waiting]
        triage["weak"] = waiting + newly_weak
        save_json(PROGRESS, progress)
        save_json(TRIAGE, triage)
        mark_session_stale()
        print(f"Marked {added} known and {len(newly_weak)} weak.")
    unseen = [t for t in in_course(tasks, active_course(args))
              if t["id"] not in progress and t["id"] not in triage["weak"]]
    unseen.sort(key=lambda t: (-t["_weight"], t.get("topic", ""), t["_order"]))
    pool = [t for t in unseen if not args.topic or t.get("topic") == args.topic]
    batch = pool[:args.limit]
    summary = {"left_to_triage": len(unseen), "known": sum(1 for v in progress.values() if v.get("last_result") == "known"),
               "weak": len(triage["weak"])}
    if args.json:
        print(json.dumps({"summary": summary, "cards": [{"id": t["id"], "topic": t.get("topic"), "front": t["front"]} for t in batch]},
                         indent=2, ensure_ascii=False))
        return
    for number, t in enumerate(batch, start=1):
        front = " ".join(t["front"].split())
        print(f"{number:>2}. {t['id']}  [{t.get('topic')}]  {front[:110]}")
    print(f"Left to triage: {summary['left_to_triage']}   known: {summary['known']}   weak: {summary['weak']}")


def cmd_set(args):
    """set theory_per_day 10 | theory_reviews 6 | leetcode_baseline N | leetcode_target N
    set practice_days mon,wed,fri     the days a missed session breaks your streak"""
    focus = load_json(FOCUS, {})
    if args.name == "practice_days":
        days = [d.strip().lower()[:3] for d in args.value.split(",") if d.strip()]
        if not days or any(d not in WEEKDAYS for d in days):
            sys.exit("Give weekdays separated by commas, for example: mon,wed,fri")
        focus.setdefault("settings", {})[args.name] = [d for d in WEEKDAYS if d in days]
        save_json(FOCUS, focus)
        print(f"practice_days = {', '.join(practice_days())}. Other days are days off: they never break your streak.")
        redraw_page()                   # the streak on the page is counted with these days
        return
    if args.name not in ("theory_per_day", "theory_reviews", "leetcode_baseline", "leetcode_target"):
        sys.exit("Settings: theory_per_day, theory_reviews, leetcode_baseline, leetcode_target, practice_days")
    if not args.value.isdigit() or int(args.value) < 1:
        sys.exit("The value must be a whole number, 1 or more.")
    focus.setdefault("settings", {})[args.name] = int(args.value)
    save_json(FOCUS, focus)
    mark_session_stale()
    print(f"{args.name} = {args.value}. Now: {settings(load_recipe(BUNDLED_COURSE))}")


def describe_course(recipe):
    week = ", ".join(f"{day} {recipe['week'][day]}" for day in WEEKDAYS if recipe["week"].get(day, "none") != "none")
    main = {"units": "the next study unit", "week": f"by weekday ({week or 'nothing planned'})",
            "none": "none"}.get(recipe["main"], recipe["main"])
    return [f"cards per day: {recipe['cards_per_day']}", f"warm-up: {'on' if recipe['warmup'] else 'off'}",
            f"main task: {main}", f"redo: {'on' if recipe['redo'] else 'off'}",
            f"explain-in-90-seconds card: {recipe['case']}", f"order: {', '.join(recipe['order'])}"]


def cmd_course(args):
    """course                         your courses, and the one in use
    course new NAME [--title T]    a course of your own: cards and study units, nothing else, until you change it
    course use NAME                make it the course your commands work on
    course show NAME               the shape of its day
    course set NAME KEY VALUE      title TEXT | cards_per_day N | warmup on|off | redo on|off |
                                   main units|week|none | case off|daily|<weekday> |
                                   week.<weekday> pattern|oop|debug|free|unit|none | order main,theory,..."""
    focus = load_json(FOCUS, {})
    in_use = focus.get("course")
    if args.action == "list":
        courses = course_list()
        if args.json:
            print(json.dumps({"in_use": in_use, "courses": courses}, indent=2, ensure_ascii=False))
            return
        for c in courses:
            print(f"{'*' if c['name'] == in_use else ' '} {c['name']:<16} {c['title'] or '-':<36} {c['items']:>4} items   "
                  f"{'yours' if c['yours'] else 'ready-made'}")
        if in_use:
            print("* = the course in use. Change it with: python3 scripts/reps.py course use NAME")
        else:
            print("No course is in use yet. Choose one with: python3 scripts/reps.py course use NAME"
                  "   or make your own: python3 scripts/reps.py course new NAME")
        return
    if not args.name:
        sys.exit("Give the course a name, for example: course new databricks")
    name = args.name.lower()
    own = MY_COURSES / f"{name}.json"
    if args.action == "new":
        if not (name[:1].isalpha() and name.replace("-", "").isalnum()):
            sys.exit("A course name is letters, digits and dashes, starting with a letter, for example: databricks")
        if name in course_names():
            sys.exit(f"There is already a course called {name!r}.")
        save_json(own, dict(NEW_COURSE, title=args.title or name))
        print(f"Made the course {name!r}: cards and study units, nothing else. It is saved in {own}.")
        print(f"Use it with: python3 scripts/reps.py course use {name}")
        return
    recipe = load_recipe(name)                          # exits if there is no such course
    if args.action == "show":
        if args.json:
            print(json.dumps({k: v for k, v in recipe.items()}, indent=2, ensure_ascii=False))
        else:
            print(f"{name}: {recipe['title'] or '-'}" + ("  (in use)" if name == in_use else ""))
            for line in describe_course(recipe):
                print("  " + line)
        return
    if args.action == "use":
        focus["course"] = name
        save_json(FOCUS, focus)
        print(f"Now using the course {name!r}. Commands work on it unless you add --course.")
        return
    # set: the change goes into your own copy of the course, never into a shared file
    key, value = args.key, args.value
    if key is None or value is None:
        sys.exit("Say what to change, for example: course set databricks cards_per_day 8")
    saved = load_json(own, None) or {k: v for k, v in recipe.items() if k != "name"}
    on_off = {"on": True, "off": False}
    if key == "title":
        saved["title"] = value
    elif key == "cards_per_day" and value.isdigit() and int(value) >= 1:
        saved["cards_per_day"] = int(value)
        if name == BUNDLED_COURSE:                      # keep the older setting in step with it
            focus.setdefault("settings", {})["theory_per_day"] = int(value)
            save_json(FOCUS, focus)
    elif key in ("warmup", "redo") and value in on_off:
        saved[key] = on_off[value]
    elif key == "main" and value in ("units", "week", "none"):
        saved["main"] = value
    elif key == "case" and value in ("off", "daily") + WEEKDAYS:
        saved["case"] = value
    elif key.startswith("week.") and key[5:] in WEEKDAYS and value in tuple(MAIN_FALLBACK) + ("unit", "none"):
        saved["week"] = dict(saved.get("week", {}), **{key[5:]: value})
    elif key == "order" and sorted(value.split(",")) == sorted(SLOTS):
        saved["order"] = value.split(",")
    elif key == "order" and all(part in SLOTS for part in value.split(",")):
        saved["order"] = value.split(",") + [s for s in SLOTS if s not in value.split(",")]
    else:
        sys.exit(f"Cannot set {key} to {value!r}. See: python3 scripts/reps.py course --help")
    save_json(own, saved)
    mark_session_stale()
    print(f"{name}: {key} = {value}. Saved in {own}.")
    for line in describe_course(load_recipe(name)):
        print("  " + line)


def cmd_library(args):
    """Every card and task by track and topic, with how many are in the rotation."""
    rows = {}
    for t in load_tasks(include_all=True):
        key = (t.get("track", t["type"]), t.get("topic", t["type"]))
        row = rows.setdefault(key, {"in": 0, "parked": 0, "off": 0, "weight": t["_weight"]})
        row["in" if t["_in"] else ("parked" if t.get("status") == "parked" else "off")] += 1
    if args.json:
        print(json.dumps([dict(track=k[0], topic=k[1], **v) for k, v in sorted(rows.items())], indent=2))
        return
    print(f"{'track':<10}{'topic':<17}{'weight':>6}{'in':>6}{'parked':>8}{'off':>6}")
    for (track, topic), row in sorted(rows.items()):
        print(f"{track:<10}{topic:<17}{row['weight']:>6}{row['in']:>6}{row['parked']:>8}{row['off']:>6}")
    print(f"In rotation: {sum(r['in'] for r in rows.values())} of {sum(r['in'] + r['parked'] + r['off'] for r in rows.values())}")


def cmd_flag(args):
    """flag <card id> on|off|default   or   flag topic:<name> on|off|<weight>|default
    flag <problem id> solved|new    a problem you had already solved before you started here, or not"""
    focus = load_json(FOCUS, {})
    all_tasks = load_tasks(include_all=True)
    if args.target.startswith("topic:"):
        name = args.target[6:]
        if name not in {t.get("topic") for t in all_tasks}:
            sys.exit(f"No topic called {name!r}. Run: python3 scripts/reps.py library")
        topics = focus.setdefault("topics", {})
        if args.value == "default":
            topics.pop(name, None)
        elif args.value in ("on", "off"):
            topics[name] = 1 if args.value == "on" else 0
        elif args.value.isdigit():
            topics[name] = int(args.value)
        else:
            sys.exit("For a topic use on, off, default or a whole number weight.")
    else:
        if args.target not in {t["id"] for t in all_tasks}:
            sys.exit(f"No card or task with id {args.target!r}.")
        if args.value in ("solved", "new"):
            solved = set(focus.get("solved_before", []))
            (solved.add if args.value == "solved" else solved.discard)(args.target)
            focus["solved_before"] = sorted(solved)
        elif args.value not in ("on", "off", "default"):
            sys.exit("For a card or a task use on, off or default, or solved / new for a problem.")
        else:
            cards = focus.setdefault("cards", {})
            if args.value == "default":
                cards.pop(args.target, None)
            else:
                cards[args.target] = args.value
    save_json(FOCUS, focus)
    mark_session_stale()   # today's session is picked again around what is already done
    print(f"{args.target} -> {args.value}. Saved in {FOCUS}.")


def main():
    parser = argparse.ArgumentParser(description="tech-learning: practice scheduler")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("today", help="show today's session")
    p.add_argument("--json", action="store_true")
    p.add_argument("--refresh", action="store_true", help="re-pick today's session")
    p.add_argument("--course", help="another course than the one in use")
    p.add_argument("--date", type=a_date, help="pretend today is YYYY-MM-DD (testing)")
    p.set_defaults(func=cmd_today)

    p = sub.add_parser("course", help="courses: list, new NAME, use NAME, show NAME, set NAME KEY VALUE",
                       description=cmd_course.__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("action", nargs="?", default="list", choices=("list", "new", "use", "show", "set"))
    p.add_argument("name", nargs="?")
    p.add_argument("key", nargs="?")
    p.add_argument("value", nargs="?")
    p.add_argument("--title")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_course)

    p = sub.add_parser("start", help="copy a task's starter file into work/")
    p.add_argument("task_id")
    p.set_defaults(func=cmd_start)

    p = sub.add_parser("check", help="run a task's tests against work/")
    p.add_argument("task_id")
    p.set_defaults(func=cmd_check)

    p = sub.add_parser("record", help="record a result")
    p.add_argument("task_id")
    p.add_argument("result", type=a_result, choices=RESULTS)
    p.add_argument("--note", help="what went wrong, for the bug log")
    p.add_argument("--date", type=a_date, help="record for YYYY-MM-DD (testing)")
    p.set_defaults(func=cmd_record)

    p = sub.add_parser("outside", help="log practice done outside the tool, so it counts")
    p.add_argument("title")
    p.add_argument("result", type=a_result, choices=RESULTS)
    p.add_argument("--type", choices=CODING, default="pattern", help="what kind of practice it was (default: a problem)")
    p.add_argument("--url")
    p.add_argument("--note", help="what went wrong, for the bug log")
    p.add_argument("--date", type=a_date, help="the day it was done, YYYY-MM-DD (default: today)")
    p.set_defaults(func=cmd_outside)

    p = sub.add_parser("learned", help="log something you went through outside the tool (videos, a chapter), so it counts")
    p.add_argument("title")
    p.add_argument("--source", help="where it is: a link, a book, a course")
    p.add_argument("--minutes", type=int, help="how long it took, if you want the time counted")
    p.add_argument("--note", help="one line to remember it by")
    p.add_argument("--date", type=a_date, help="the day it was done, YYYY-MM-DD (default: today)")
    p.set_defaults(func=cmd_learned)

    p = sub.add_parser("progress", help="streak and progress bars")
    p.add_argument("--json", action="store_true")
    p.add_argument("--course", help="another course than the one in use")
    p.add_argument("--date", type=a_date, help="pretend today is YYYY-MM-DD (testing)")
    p.set_defaults(func=cmd_progress)

    p = sub.add_parser("page", help="the streak and everything logged, as one page: data/progress.html",
                       description=cmd_page.__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--open", action="store_true", help="open the page in your browser")
    p.add_argument("--date", type=a_date, help="pretend today is YYYY-MM-DD (testing)")
    p.set_defaults(func=cmd_page)

    p = sub.add_parser("study", help="deep dives: the next unit of a topic, or --list all of them")
    p.add_argument("--topic")
    p.add_argument("--list", action="store_true", help="every unit of the topic with its state")
    p.add_argument("--course", help="another course than the one in use")
    p.add_argument("--json", action="store_true")
    p.add_argument("--date", type=a_date, help="pretend today is YYYY-MM-DD (testing)")
    p.set_defaults(func=cmd_study)

    p = sub.add_parser("rebuild", help="rebuild progress.json from the log, if it is lost or damaged")
    p.set_defaults(func=cmd_rebuild)

    p = sub.add_parser("import-anki", help="import an Anki text export as theory cards")
    p.add_argument("file")
    p.set_defaults(func=cmd_import_anki)

    p = sub.add_parser("triage", help="fast pass over unseen theory cards: list, --known, --weak")
    p.add_argument("--topic")
    p.add_argument("--limit", type=int, default=15)
    p.add_argument("--known", nargs="*", metavar="ID")
    p.add_argument("--weak", nargs="*", metavar="ID")
    p.add_argument("--course", help="another course than the one in use")
    p.add_argument("--json", action="store_true")
    p.add_argument("--date", type=a_date, help="pretend today is YYYY-MM-DD (testing)")
    p.set_defaults(func=cmd_triage)

    p = sub.add_parser("set", help="personal session size: set theory_per_day 10")
    p.add_argument("name")
    p.add_argument("value")
    p.set_defaults(func=cmd_set)

    p = sub.add_parser("library", help="cards and tasks per topic: in rotation, parked, off")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_library)

    p = sub.add_parser("flag", help="switch a card or a topic on or off: flag py_153 off | flag topic:trees on")
    p.add_argument("target")
    p.add_argument("value")
    p.set_defaults(func=cmd_flag)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
