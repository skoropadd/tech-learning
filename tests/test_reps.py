"""Checks for scripts/reps.py. Run: python tests/test_reps.py"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tasks"))
from _runner import run  # noqa: E402


def reps(tmp, *args, first_run=False, **extra_env):
    """Run the script in a scratch folder. The learner has chosen the ready-made course, as every test
    that is not about a first run assumes."""
    focus = Path(tmp) / "profile" / "focus.json"
    if not first_run and not focus.exists():
        focus.parent.mkdir(parents=True, exist_ok=True)
        focus.write_text(json.dumps({"course": "interview"}), encoding="utf-8")
    env = dict(os.environ, REPS_DATA_DIR=str(Path(tmp) / "data"), REPS_WORK_DIR=str(Path(tmp) / "work"),
               REPS_PROFILE_DIR=str(Path(tmp) / "profile"), **extra_env)
    env.pop("REPS_TASKS_DIR", None)
    if (Path(tmp) / "tasks").exists():           # a test that brings its own small task bank
        env["REPS_TASKS_DIR"] = str(Path(tmp) / "tasks")
    out = subprocess.run([sys.executable, str(ROOT / "scripts" / "reps.py"), *args],
                         env=env, capture_output=True, text=True)
    return out


def session(tmp, day):
    return json.loads(reps(tmp, "today", "--json", "--date", day).stdout)


def test_task_bank_loads_and_every_file_exists():
    for path in sorted((ROOT / "tasks").glob("*.json")):
        for task in json.loads(path.read_text(encoding="utf-8")):
            for key in ("readme", "starter", "test", "solution"):
                if key in task:
                    assert (ROOT / task[key]).exists(), f"{task['id']}: missing {task[key]}"


def test_every_card_is_complete_and_every_local_task_can_be_solved():
    bank = [task for path in sorted((ROOT / "tasks").glob("*.json"))
            for task in json.loads(path.read_text(encoding="utf-8"))]
    for task in bank:
        assert task.get("title"), f"{task['id']}: no title"
        if task["type"] in ("theory", "case"):
            assert task.get("front") and task.get("back"), f"{task['id']}: a card needs a front and a back"
        if task["type"] == "warmup":
            assert task.get("prompt") and task.get("expect"), f"{task['id']}: a warm-up needs a prompt and an answer"
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "work").mkdir()
        for task in bank:
            if not task.get("test"):
                continue
            target = Path(tmp) / "work" / f"{task['id']}.py"
            if task.get("starter"):
                shutil.copyfile(ROOT / task["starter"], target)
                assert reps(tmp, "check", task["id"]).returncode == 1, f"{task['id']}: the starter passes the tests"
            shutil.copyfile(ROOT / task["solution"], target)
            assert reps(tmp, "check", task["id"]).returncode == 0, f"{task['id']}: the solution fails its tests"


def test_the_two_copies_of_the_skill_file_match():
    copies = [(ROOT / folder / "skills" / "tech-learning" / "SKILL.md").read_text(encoding="utf-8")
              for folder in (".claude", ".agents")]
    assert copies[0] == copies[1]


def test_session_is_stable_within_a_day():
    with tempfile.TemporaryDirectory() as tmp:
        assert session(tmp, "2026-11-26")["session"] == session(tmp, "2026-11-26")["session"]


def test_weekday_plan_and_case_on_friday():
    with tempfile.TemporaryDirectory() as tmp:
        thursday = session(tmp, "2026-11-26")["session"]
        assert thursday["main"][0]["type"] == "debug"
        assert thursday["case"] == []
        assert len(thursday["theory"]) == 5 and len(thursday["warmup"]) == 1
    with tempfile.TemporaryDirectory() as tmp:
        friday = session(tmp, "2026-11-27")["session"]
        assert friday["main"][0]["type"] == "pattern"
        assert len(friday["case"]) == 1


def test_failed_task_comes_back_as_redo_and_main_is_new():
    with tempfile.TemporaryDirectory() as tmp:
        main = session(tmp, "2026-11-26")["session"]["main"][0]["id"]
        reps(tmp, "record", main, "failed", "--note", "missed super()", "--date", "2026-11-26")
        friday = session(tmp, "2026-11-27")["session"]
        assert [t["id"] for t in friday["redo"]] == [main]
        assert friday["main"][0]["id"] != main and friday["main"][0]["box"] == 0
        assert "missed super()" in (Path(tmp) / "data" / "bug-log.md").read_text()


def test_boxes_move_up_on_clean_and_reset_on_failed():
    with tempfile.TemporaryDirectory() as tmp:
        out = reps(tmp, "record", "warm_01", "clean", "--date", "2026-11-26").stdout
        assert "Box 2" in out and "2026-11-28" in out
        out = reps(tmp, "record", "warm_01", "helped", "--date", "2026-11-28").stdout
        assert "Box 2" in out                                                # solved with help: the box is kept
        out = reps(tmp, "record", "warm_01", "failed", "--date", "2026-11-30").stdout
        assert "Box 1" in out and "2026-12-01" in out


def test_solved_with_help_is_said_in_plain_words():
    with tempfile.TemporaryDirectory() as tmp:
        data = Path(tmp) / "data"
        out = reps(tmp, "record", "warm_01", "helped", "--note", "needed a hint for the slice", "--date", "2026-11-26")
        assert out.returncode == 0 and "warm_01: solved, with help." in out.stdout
        out = reps(tmp, "outside", "A puzzle", "helped", "--note", "one hint", "--date", "2026-11-26")
        assert "A puzzle (solved, with help)" in out.stdout
        assert (data / "bug-log.md").read_text().count(" · solved, with help · ") == 2
        saved = [json.loads(line)["result"] for line in (data / "log.jsonl").read_text().splitlines()]
        assert saved == ["helped", "helped"]                                  # one short word in the files
        help_text = reps(tmp, "record", "--help").stdout
        assert "helped" in help_text and "errors" not in help_text


def test_the_old_name_of_solved_with_help_still_works():
    """Until December 2026 the middle result was called "errors". The word can still be typed, and a log or
    a saved state written before the change is read as if it said the new name."""
    with tempfile.TemporaryDirectory() as tmp:
        data = Path(tmp) / "data"
        cards = [c["id"] for c in session(tmp, "2026-12-01")["session"]["theory"]]
        for card in cards[:4]:
            reps(tmp, "record", card, "clean", "--date", "2026-12-01")       # all four are due again on 3 Dec
        out = reps(tmp, "record", cards[4], "errors", "--date", "2026-12-03")     # typed the old way
        assert out.returncode == 0 and "solved, with help" in out.stdout
        assert json.loads((data / "log.jsonl").read_text().splitlines()[-1])["result"] == "helped"
        assert json.loads((data / "progress.json").read_text())[cards[4]]["last_result"] == "helped"
        assert reps(tmp, "outside", "A puzzle", "errors", "--date", "2026-12-03").returncode == 0
        for name in ("log.jsonl", "progress.json"):                          # now the files as they were written then
            text = (data / name).read_text()
            assert '"helped"' in text
            (data / name).write_text(text.replace('"helped"', '"errors"'))
        friday = session(tmp, "2026-12-04")["session"]["theory"]
        assert [c["id"] for c in friday if c["box"] > 0][0] == cards[4]       # it still comes back first
        report = json.loads(reps(tmp, "progress", "--json", "--date", "2026-12-04").stdout)
        assert (report["total_reps"], report["outside"], report["streak"]) == (6, 1, 1)
        out = reps(tmp, "rebuild")
        assert out.returncode == 0 and "from 5 logged result(s)" in out.stdout     # the old line is replayed, not skipped
        rebuilt = json.loads((data / "progress.json").read_text())
        assert (rebuilt[cards[4]]["last_result"], rebuilt[cards[4]]["box"]) == ("helped", 1)


def test_streak_survives_a_weekend_but_not_a_missed_weekday():
    with tempfile.TemporaryDirectory() as tmp:
        for day in ("2026-11-26", "2026-11-27", "2026-11-30"):      # Thu, Fri, Mon
            reps(tmp, "record", "warm_01", "clean", "--date", day)
        report = json.loads(reps(tmp, "progress", "--json", "--date", "2026-11-30").stdout)
        assert report["streak"] == 3 and report["longest_streak"] == 3
        report = json.loads(reps(tmp, "progress", "--json", "--date", "2026-12-02").stdout)   # Tue missed
        assert report["streak"] == 0 and report["longest_streak"] == 3


def test_check_runs_the_task_tests():
    with tempfile.TemporaryDirectory() as tmp:
        reps(tmp, "start", "oop_01_bank_account")
        assert reps(tmp, "check", "oop_01_bank_account").returncode == 1
        solution = (ROOT / "solutions" / "oop_01_bank_account.py").read_text()
        (Path(tmp) / "work" / "oop_01_bank_account.py").write_text(solution)
        assert reps(tmp, "check", "oop_01_bank_account").returncode == 0


WRONG_ACCOUNT = '''class BankAccount:
    def __init__(self, owner, balance=0):
        self.owner = owner
        self.balance = balance

    def deposit(self, amount):
        return None

    def withdraw(self, amount):
        return None
'''


def test_check_says_what_is_missing_and_shows_the_failing_line():
    with tempfile.TemporaryDirectory() as tmp:
        reps(tmp, "start", "mlc_01_metrics")
        empty = reps(tmp, "check", "mlc_01_metrics")                         # nothing written yet
        assert empty.returncode == 1 and "Not defined yet in mlc_01_metrics.py" in empty.stdout
        assert "Traceback" not in empty.stdout + empty.stderr
        (Path(tmp) / "work" / "oop_01_bank_account.py").write_text(WRONG_ACCOUNT)
        wrong = reps(tmp, "check", "oop_01_bank_account")                    # the right names, the wrong behaviour
        assert wrong.returncode == 1 and "FAIL" in wrong.stdout
        assert "test.py, line" in wrong.stdout and "assert" in wrong.stdout  # the check that failed is shown
        assert wrong.stderr == ""                                            # in order, next to its test


def test_check_stops_a_solution_that_never_ends():
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "work").mkdir()
        (Path(tmp) / "work" / "oop_01_bank_account.py").write_text("while True:\n    pass\n")
        out = reps(tmp, "check", "oop_01_bank_account", REPS_CHECK_SECONDS="1")
        assert out.returncode == 1 and "did not finish" in out.stderr


def test_a_redo_starts_from_a_blank_file_and_keeps_the_old_solution():
    with tempfile.TemporaryDirectory() as tmp:
        solution = Path(tmp) / "work" / "oop_01_bank_account.py"
        reps(tmp, "start", "oop_01_bank_account")
        solution.write_text("# my first attempt\n")
        assert "Already there" in reps(tmp, "start", "oop_01_bank_account").stdout     # still the same attempt
        reps(tmp, "record", "oop_01_bank_account", "helped", "--date", "2026-12-01")
        assert "blank file" in reps(tmp, "start", "oop_01_bank_account").stdout        # a redo
        assert "my first attempt" not in solution.read_text()
        assert (Path(tmp) / "work" / "oop_01_bank_account.2026-12-01.py").read_text() == "# my first attempt\n"
        solution.write_text("# my second attempt\n")
        assert "Already there" in reps(tmp, "start", "oop_01_bank_account").stdout     # the redo is not wiped
        assert solution.read_text() == "# my second attempt\n"


def test_a_switched_off_card_can_still_be_recorded():
    with tempfile.TemporaryDirectory() as tmp:
        card = session(tmp, "2026-12-01")["session"]["theory"][0]["id"]
        reps(tmp, "flag", card, "off")
        assert reps(tmp, "record", card, "failed", "--date", "2026-12-01").returncode == 0


def test_a_change_of_settings_mid_session_keeps_what_is_done():
    with tempfile.TemporaryDirectory() as tmp:
        day = "2026-12-07"
        first = session(tmp, day)["session"]
        warm, cards = first["warmup"][0]["id"], [c["id"] for c in first["theory"]]
        for item in [warm] + cards[:3]:
            reps(tmp, "record", item, "clean", "--date", day)
        reps(tmp, "set", "theory_per_day", "5")                              # any setting, flag or weak mark
        again = session(tmp, day)["session"]
        assert [(w["id"], w["done"]) for w in again["warmup"]] == [(warm, True)]     # no second warm-up
        assert len(again["theory"]) == 5 and sum(c["done"] for c in again["theory"]) == 3
        assert [c["id"] for c in again["theory"][:3]] == cards[:3]                   # the three done ones stay
        more = json.loads(reps(tmp, "today", "--json", "--refresh", "--date", day).stdout)["session"]
        assert sum(c["done"] for c in more["theory"]) == 0                    # asking for more is a new helping


def test_progress_survives_a_damaged_file_and_can_be_rebuilt_from_the_log():
    with tempfile.TemporaryDirectory() as tmp:
        data = Path(tmp) / "data"
        reps(tmp, "record", "warm_01", "clean", "--date", "2026-12-01")
        reps(tmp, "record", "warm_01", "helped", "--date", "2026-12-03")
        reps(tmp, "record", "warm_02", "failed", "--date", "2026-12-03")
        reps(tmp, "outside", "A puzzle", "clean", "--date", "2026-12-03")
        before = json.loads((data / "progress.json").read_text())
        (data / "progress.json").write_text("")                              # cut short by a crash
        broken = reps(tmp, "progress")
        assert broken.returncode != 0 and "rebuild" in broken.stderr and "Traceback" not in broken.stderr
        with (data / "log.jsonl").open("a") as log:
            log.write('{"ts": "2026-12-03T10:00:00", "date": "2026')        # a line cut short as well
        assert reps(tmp, "rebuild").returncode == 0
        assert json.loads((data / "progress.json").read_text()) == before
        reps(tmp, "record", "warm_03", "clean", "--date", "2026-12-04")      # the next result lands on its own line
        report = json.loads(reps(tmp, "progress", "--json", "--date", "2026-12-04").stdout)
        assert report["total_reps"] == 5 and report["pillars"]["Fluency"]["seen"] == 3
        assert reps(tmp, "today", "--date", "2026-13-45").returncode == 2    # a wrong date is refused, no traceback


def test_cards_per_day_setting_and_fast_pass():
    with tempfile.TemporaryDirectory() as tmp:
        assert len(session(tmp, "2026-11-26")["session"]["theory"]) == 5
        assert reps(tmp, "set", "theory_per_day", "10").returncode == 0
        cards = session(tmp, "2026-11-26")["session"]["theory"]
        assert len(cards) == 10
        listed = json.loads(reps(tmp, "triage", "--json", "--limit", "12", "--date", "2026-11-26").stdout)["cards"]
        ids = [c["id"] for c in listed]
        known, weak = ids[:10], ids[10:]
        assert reps(tmp, "triage", "--known", *known, "--weak", *weak, "--date", "2026-11-26").returncode == 0
        progress = json.loads((Path(tmp) / "data" / "progress.json").read_text())
        assert all(progress[i]["box"] == 3 and progress[i]["last_result"] == "known" for i in known)
        assert sorted({progress[i]["due"] for i in known}) == ["2026-11-30", "2026-12-01"]   # five a day, from day 4
        assert not (Path(tmp) / "data" / "log.jsonl").exists()                            # self-report is not a rep
        tomorrow = [c["id"] for c in session(tmp, "2026-11-27")["session"]["theory"]]
        assert tomorrow[:2] == weak and not set(tomorrow) & set(known)                    # weak cards jump the queue
        again = [c["id"] for c in json.loads(reps(tmp, "triage", "--json", "--date", "2026-11-27").stdout)["cards"]]
        assert not set(again) & set(ids)


def new_card_topics(tmp, days):
    return [c["topic"] for day in days for c in session(tmp, day)["session"]["theory"]]


def test_a_heavier_topic_gets_a_larger_share_of_the_new_cards_not_all_of_them():
    days = [f"2026-12-{d:02d}" for d in range(1, 13)]
    with tempfile.TemporaryDirectory() as tmp:
        plain = new_card_topics(tmp, days).count("oop")
    with tempfile.TemporaryDirectory() as tmp:
        assert reps(tmp, "flag", "topic:oop", "5").returncode == 0
        topics = new_card_topics(tmp, days)
        assert topics.count("oop") > 2 * plain                               # weight 5 brings many more of its cards
        assert len(set(topics)) > 3                                          # and the other topics still come up
        thursday = [c["id"] for c in session(tmp, "2026-11-26")["session"]["theory"]]
        friday = [c["id"] for c in session(tmp, "2026-11-27")["session"]["theory"]]
        assert thursday != friday                                            # an unanswered list does not replay
        again = json.loads(reps(tmp, "today", "--json", "--refresh", "--date", "2026-11-27").stdout)["session"]["theory"]
        assert [c["id"] for c in again] == friday                            # but a day keeps its order


def test_a_card_that_went_wrong_comes_back_before_older_clean_reviews():
    with tempfile.TemporaryDirectory() as tmp:
        cards = [c["id"] for c in session(tmp, "2026-12-01")["session"]["theory"]]
        for card in cards[:4]:
            reps(tmp, "record", card, "clean", "--date", "2026-12-01")       # all four are due again on 3 Dec
        reps(tmp, "record", cards[4], "failed", "--date", "2026-12-03")       # due on 4 Dec: the newest due date
        friday = session(tmp, "2026-12-04")["session"]["theory"]
        assert friday[0]["box"] == 0                                          # the day still opens with a new card
        assert [c["id"] for c in friday if c["box"] > 0][0] == cards[4]       # then what went wrong, not the oldest


def test_weak_cards_come_first_in_the_order_marked_and_leave_the_list_when_answered():
    with tempfile.TemporaryDirectory() as tmp:
        listed = json.loads(reps(tmp, "triage", "--json", "--limit", "6", "--date", "2026-12-01").stdout)["cards"]
        ids = [c["id"] for c in listed]
        reps(tmp, "triage", "--weak", ids[5], ids[2], "--date", "2026-12-01")
        first = [c["id"] for c in session(tmp, "2026-12-01")["session"]["theory"]][:2]
        assert first == [ids[5], ids[2]]                                      # the order they were marked in
        reps(tmp, "record", ids[5], "clean", "--date", "2026-12-01")
        reps(tmp, "triage", "--weak", ids[0], "--date", "2026-12-02")
        weak = json.loads((Path(tmp) / "data" / "triage.json").read_text())["weak"]
        assert weak == [ids[2], ids[0]]                                       # an answered card leaves the list


def test_day_opens_with_a_new_card_and_reviews_follow():
    with tempfile.TemporaryDirectory() as tmp:
        wrong = [c["id"] for c in session(tmp, "2026-11-26")["session"]["theory"][:2]]
        for card in wrong:
            reps(tmp, "record", card, "failed", "--date", "2026-11-26")
        friday = session(tmp, "2026-11-27")["session"]["theory"]
        assert friday[0]["box"] == 0 and friday[0]["id"] not in wrong         # a new card first
        assert sorted(c["id"] for c in friday[1:3]) == sorted(wrong)          # then the cards that went wrong
        assert len(friday) == 5 and all(c["box"] == 0 for c in friday[3:])    # then more new ones


def test_warmup_that_went_wrong_comes_back_before_new_ones():
    with tempfile.TemporaryDirectory() as tmp:
        first = session(tmp, "2026-11-26")["session"]["warmup"][0]["id"]
        reps(tmp, "record", first, "failed", "--date", "2026-11-26")
        assert session(tmp, "2026-11-27")["session"]["warmup"][0]["id"] == first


def test_clean_warmup_waits_until_the_new_ones_run_out():
    with tempfile.TemporaryDirectory() as tmp:
        day, seen = date(2026, 11, 26), []
        while True:
            warm = session(tmp, day.isoformat())["session"]["warmup"][0]
            if warm["box"] > 0 or len(seen) > 100:
                break
            seen.append(warm["id"])
            reps(tmp, "record", warm["id"], "clean", "--date", day.isoformat())
            day += timedelta(days=3)                      # by then the clean one is due again, and has to wait
        fluency = json.loads(reps(tmp, "progress", "--json", "--date", day.isoformat()).stdout)["pillars"]["Fluency"]
        assert len(seen) == fluency["total"]              # every snippet was new once before any repeat
        assert warm["id"] == seen[0]                      # then the one that has been due longest comes back


def test_practice_outside_the_tool_counts_for_the_streak_and_readiness():
    with tempfile.TemporaryDirectory() as tmp:
        out = reps(tmp, "outside", "Advent of Code, day 1", "helped", "--note", "forgot nlargest", "--date", "2026-12-01")
        assert out.returncode == 0 and "1 day(s)" in out.stdout
        report = json.loads(reps(tmp, "progress", "--json", "--date", "2026-12-01").stdout)
        assert (report["streak"], report["total_reps"], report["outside"]) == (1, 1, 1)
        assert report["pattern_readiness"]["of"] == 1                      # it counts as a problem
        assert "outside: Advent of Code, day 1" in (Path(tmp) / "data" / "bug-log.md").read_text()
        assert not (Path(tmp) / "data" / "progress.json").exists()         # nothing is scheduled to come back
        assert "Outside practice: 1" in reps(tmp, "progress", "--date", "2026-12-01").stdout
        assert reps(tmp, "outside", "Advent of Code, day 2", "great").returncode != 0
        assert session(tmp, "2026-12-01")["session"]["warmup"]              # the daily session still works


def test_learning_outside_the_tool_is_logged_and_keeps_the_streak_but_is_not_a_rep():
    with tempfile.TemporaryDirectory() as tmp:
        out = reps(tmp, "learned", "Neural networks, videos 1 to 4", "--source", "a video series", "--minutes", "65",
                   "--date", "2026-12-01")
        assert out.returncode == 0 and "1 day(s)" in out.stdout and "1 h 05 min" in out.stdout
        later = reps(tmp, "learned", "A chapter on attention", "--note", "read twice", "--date", "2026-12-02")
        assert later.returncode == 0 and "2 day(s)" in later.stdout       # a day of learning keeps the streak
        reps(tmp, "outside", "A puzzle", "clean", "--date", "2026-12-02")
        report = json.loads(reps(tmp, "progress", "--json", "--date", "2026-12-02").stdout)
        assert report["streak"] == 2 and report["practised_today"]
        assert (report["total_reps"], report["outside"]) == (1, 1)        # it is not a rep and not a problem
        assert report["pattern_readiness"]["of"] == 1
        assert report["learning"] == {"logged": 2, "minutes": 65}         # the time is optional
        assert "Learning: 2 logged, 1 h 05 min" in reps(tmp, "progress", "--date", "2026-12-02").stdout
        first, second = [json.loads(line) for line in (Path(tmp) / "data" / "log.jsonl").read_text().splitlines()[:2]]
        assert (first["type"], first["result"], first["source"], first["minutes"]) == ("learning", "done", "a video series", 65)
        assert first["id"] == "learned:2026-12-01:neural-networks-videos-1-to-4"
        assert second["note"] == "read twice" and "minutes" not in second
        assert not (Path(tmp) / "data" / "bug-log.md").exists()          # a note on learning is not a mistake
        assert reps(tmp, "rebuild").returncode == 0                      # the log can still be replayed
        assert json.loads((Path(tmp) / "data" / "progress.json").read_text()) == {}
        assert reps(tmp, "learned", "  ").returncode != 0                # it needs a title
        assert reps(tmp, "learned", "A talk", "--minutes", "0").returncode != 0
        assert session(tmp, "2026-12-02")["session"]["warmup"]            # the daily session still works


def test_progress_has_no_learning_line_when_nothing_was_logged():
    with tempfile.TemporaryDirectory() as tmp:
        reps(tmp, "outside", "A puzzle", "clean", "--date", "2026-12-01")
        report = json.loads(reps(tmp, "progress", "--json", "--date", "2026-12-01").stdout)
        assert report["learning"] == {"logged": 0, "minutes": 0} and report["total_reps"] == 1
        assert "Learning:" not in reps(tmp, "progress", "--date", "2026-12-01").stdout
        reps(tmp, "learned", "A talk", "--date", "2026-12-01")
        assert "Learning: 1 logged (counted" in reps(tmp, "progress", "--date", "2026-12-01").stdout


def page_of(tmp):
    return (Path(tmp) / "data" / "progress.html").read_text(encoding="utf-8")


def page_data(text):
    """What the page keeps for its notes on a day and on the chart, as a browser reads it."""
    return json.loads(text.split('<script type="application/json" id="page-data">')[1].split("</script>")[0])


def test_the_progress_page_shows_what_progress_counts():
    with tempfile.TemporaryDirectory() as tmp:
        reps(tmp, "record", "warm_01", "clean", "--date", "2026-11-27")                     # Fri
        reps(tmp, "outside", "A puzzle, day 1", "failed", "--date", "2026-11-30")           # Mon
        reps(tmp, "outside", "A puzzle, day 2", "helped", "--date", "2026-12-01")           # Tue
        reps(tmp, "learned", "Videos on attention", "--minutes", "65", "--date", "2026-12-01")
        out = reps(tmp, "page", "--date", "2026-12-02")                                     # Wed, nothing yet
        assert out.returncode == 0 and "progress.html" in out.stdout
        page = page_of(tmp)
        report = json.loads(reps(tmp, "progress", "--json", "--date", "2026-12-02").stdout)
        assert report["streak"] == 3 and '<span class="n">3</span>' in page                 # the weekend was days off
        assert "Fri 27 Nov to Tue 1 Dec." in page and "one thing today makes it 4." in page
        assert len(re.findall(r'<div class="day lit', page)) == 3                           # the days practised
        assert len(re.findall(r'<div class="day[^"]* chain', page)) == 5                    # the line runs over the weekend
        for label, value in (("Days practised", 3), ("Days this week", report["days_this_week"]),
                             ("Things logged", 4), ("Learning time logged", "1 h 05 min")):
            assert f'{label}</div><div class="value">{value}</div>' in page, label
        assert report["days_this_week"] == 2 and "of 5 practice days" in page
        data = page_data(page)
        assert data["drawn"] == "2026-12-02" and 'id="stale"' in page                       # it says which day it shows
        assert data["chart"]["total"] == [1, 1, 1, 2, 4, 4]                                 # Fri to Wed, added up
        ends = {kind: numbers[-1] for kind, numbers in data["chart"]["series"].items()}
        assert ends == {"session": 1, "outside": report["outside"], "learning": report["learning"]["logged"]}
        assert ends["session"] + ends["outside"] == report["total_reps"]
        assert data["days"]["2026-11-27"]["rows"] == [["session", None, "Session: 1 warm-up"]]
        assert data["days"]["2026-12-01"]["rows"] == [["outside", None, "A puzzle, day 2"],
                                                      ["learning", None, "Videos on attention · 1 h 05 min"]]
        assert data["days"]["2026-12-02"]["rows"] == [[None, None, "Nothing logged yet"]]
        for word in ("failed", "with help", "clean"):                                       # no results on this page
            assert word not in page, word


def test_the_progress_page_is_drawn_again_after_every_log():
    with tempfile.TemporaryDirectory() as tmp:
        reps(tmp, "outside", "A first puzzle", "clean")                                     # today: the real one
        assert "A first puzzle" in page_of(tmp) and "The chart starts on your second day." in page_of(tmp)
        reps(tmp, "learned", "A talk on indexes", "--minutes", "20")
        assert "A talk on indexes · 20 min" in page_of(tmp)
        reps(tmp, "record", "warm_01", "helped")
        page = page_of(tmp)
        assert "Session: 1 warm-up" in page and "Today is done." in page
        assert json.loads(reps(tmp, "progress", "--json").stdout)["streak"] == 1 and '<span class="n">1</span>' in page
        assert "of 5 practice days" in page
        reps(tmp, "set", "practice_days", "mon,wed,fri")                                    # the streak is counted with these
        assert "of 3 practice days" in page_of(tmp)


def test_the_progress_page_needs_no_course_and_knows_a_day_off():
    with tempfile.TemporaryDirectory() as tmp:
        out = reps(tmp, "page", first_run=True)                                             # no course, nothing logged
        assert out.returncode == 0 and "Nothing is logged yet" in page_of(tmp)
        reps(tmp, "learned", "A chapter", "--date", "2026-11-27", first_run=True)           # Fri
        assert reps(tmp, "page", "--date", "2026-11-28", first_run=True).returncode == 0    # Sat
        assert "Today is a day off, so your streak is safe." in page_of(tmp)
        reps(tmp, "set", "practice_days", "mon,tue,wed,thu,fri,sat", first_run=True)
        reps(tmp, "page", "--date", "2026-11-28", first_run=True)
        assert "Today is still open: one thing today makes it 2." in page_of(tmp)


def test_the_progress_page_takes_a_title_as_text_and_loads_nothing_from_outside():
    title = '</script><i onclick=x>Tom & "Jerry"'
    with tempfile.TemporaryDirectory() as tmp:
        reps(tmp, "outside", title, "clean", "--date", "2026-12-01")
        reps(tmp, "page", "--date", "2026-12-01")
        page = page_of(tmp)
        assert "<i onclick" not in page and page.count("</script>") == 2                    # only the page's own two
        assert "&lt;/script&gt;&lt;i onclick=x&gt;Tom &amp; &quot;Jerry&quot;" in page
        assert page_data(page)["days"]["2026-12-01"]["rows"] == [["outside", None, title]]  # the notes hold it whole
        for needle in ("http:", "https:", "src=", "href=", "url(", "@import"):
            assert needle not in page, needle


def test_a_page_that_cannot_be_drawn_does_not_cost_a_result():
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "data" / "progress.html").mkdir(parents=True)                          # something is in its way
        out = reps(tmp, "outside", "A puzzle", "clean", "--date", "2026-12-01")
        assert out.returncode == 0 and "Logged outside practice" in out.stdout
        assert "progress page was not drawn" in out.stderr and "Traceback" not in out.stderr
        assert len((Path(tmp) / "data" / "log.jsonl").read_text().splitlines()) == 1
        asked = reps(tmp, "page")
        assert asked.returncode != 0 and "could not be saved" in asked.stderr and "Traceback" not in asked.stderr


def test_the_progress_page_opens_in_the_browser_only_when_asked():
    if os.name == "nt":
        return                                                                              # the stand-in is a shell script
    with tempfile.TemporaryDirectory() as tmp:
        seen, browser = Path(tmp) / "opened.txt", Path(tmp) / "browser"
        browser.write_text(f'#!/bin/sh\nprintf "%s" "$1" > "{seen}"\n', encoding="utf-8")
        browser.chmod(0o755)
        try:
            works = subprocess.run([str(browser), "a check"]).returncode == 0 and seen.read_text() == "a check"
        except OSError:
            works = False
        if not works:
            return                                              # no stand-in on this machine: a real browser must not open
        assert reps(tmp, "page", "--date", "2026-12-01", BROWSER=str(browser)).returncode == 0
        assert seen.read_text() == "a check"                                                # not opened unless asked
        assert reps(tmp, "page", "--open", "--date", "2026-12-01", BROWSER=str(browser)).returncode == 0
        assert seen.read_text() == (Path(tmp) / "data" / "progress.html").resolve().as_uri()


def test_the_progress_page_folds_a_long_history_away():
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "data").mkdir()
        start = date(2026, 6, 1)
        lines = [json.dumps({"date": (start + timedelta(days=i)).isoformat(), "id": f"learned:{i}", "type": "learning",
                             "result": "done", "title": f"Chapter {i}"}) for i in range(0, 200, 2)]
        (Path(tmp) / "data" / "log.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")
        assert reps(tmp, "page", "--date", (start + timedelta(days=199)).isoformat()).returncode == 0
        page = page_of(tmp)
        assert len(re.findall(r'<div class="day[ "]', page)) == 7 * 12                      # the calendar: twelve weeks
        assert "<summary>86 earlier days</summary>" in page and "Chapter 0<" in page        # the list: all of it, folded
        assert page_data(page)["chart"]["total"][-1] == 100                                 # the chart: all of it


OWN_BANK = [
    {"id": "rag_u1", "type": "unit", "title": "Why retrieval", "topic": "rag", "goals": ["say what a model cannot know"]},
    {"id": "rag_u2", "type": "unit", "title": "Chunking", "topic": "rag", "goals": ["cut a document into chunks"]},
    {"id": "rag_u3", "type": "unit", "title": "Ranking", "topic": "rag", "goals": ["rank the chunks"]},
    {"id": "fm_u1", "type": "unit", "title": "Tokens", "topic": "fm", "goals": ["split text into tokens"]},
    {"id": "card_1", "type": "theory", "title": "A card", "front": "Q", "back": "A", "topic": "rag"},
    {"id": "snip_1", "type": "warmup", "title": "A snippet", "prompt": "p", "expect": "e"},
]


def own_bank(tmp, tasks=None):
    bank = Path(tmp) / "tasks"
    bank.mkdir()
    (bank / "10_bank.json").write_text(json.dumps(tasks or OWN_BANK), encoding="utf-8")


def test_study_gives_units_in_order_and_brings_back_what_went_wrong():
    with tempfile.TemporaryDirectory() as tmp:
        own_bank(tmp)

        def rag(day):
            return json.loads(reps(tmp, "study", "--topic", "rag", "--json", "--date", day).stdout)["topics"][0]

        first = rag("2026-12-01")
        assert (first["next"]["id"], first["why"], first["done"], first["total"]) == ("rag_u1", "new", 0, 3)
        reps(tmp, "record", "rag_u1", "failed", "--date", "2026-12-01")
        assert rag("2026-12-01")["next"]["id"] == "rag_u2"                 # not due yet, so the next new unit
        back = rag("2026-12-02")
        assert (back["next"]["id"], back["why"]) == ("rag_u1", "went wrong last time")
        for unit in ("rag_u1", "rag_u2", "rag_u3"):
            reps(tmp, "record", unit, "clean", "--date", "2026-12-02")
        rest = rag("2026-12-10")                                            # all three are due again by now
        assert (rest["next"]["id"], rest["why"], rest["done"]) == ("rag_u1", "revisit", 3)
        assert rag("2026-12-03")["next"] is None                            # the day after, nothing is due


def test_study_lists_topics_and_refuses_an_unknown_one():
    with tempfile.TemporaryDirectory() as tmp:
        own_bank(tmp)
        topics = json.loads(reps(tmp, "study", "--json", "--date", "2026-12-01").stdout)["topics"]
        assert [(t["topic"], t["total"], t["next"]["id"]) for t in topics] == [("fm", 1, "fm_u1"), ("rag", 3, "rag_u1")]
        listed = json.loads(reps(tmp, "study", "--topic", "rag", "--list", "--json").stdout)["topics"][0]["units"]
        assert [u["id"] for u in listed] == ["rag_u1", "rag_u2", "rag_u3"]
        assert reps(tmp, "study", "--topic", "sql").returncode != 0


def test_units_stay_out_of_the_daily_session_and_get_a_progress_bar():
    with tempfile.TemporaryDirectory() as tmp:
        own_bank(tmp)
        today = session(tmp, "2026-12-01")
        assert [t["id"] for slot in today["session"].values() for t in slot] == ["snip_1", "card_1"]
        pillars = today["progress"]["pillars"]
        assert pillars["Study"]["total"] == 4 and pillars["Fluency"]["total"] == 1
        assert "OOP" not in pillars                       # a pillar with nothing in it is not shown


COURSE_BANK = [
    {"id": "db_u1", "type": "unit", "title": "Lakehouse", "topic": "db-arch", "course": "databricks", "goals": ["say what it is"]},
    {"id": "db_u2", "type": "unit", "title": "Catalog", "topic": "db-arch", "course": "databricks", "goals": ["say what it governs"]},
    {"id": "db_c1", "type": "theory", "title": "Card 1", "front": "Q1", "back": "A1", "topic": "db-arch", "course": "databricks"},
    {"id": "db_c2", "type": "theory", "title": "Card 2", "front": "Q2", "back": "A2", "topic": "db-arch", "course": "databricks"},
    {"id": "db_k1", "type": "case", "title": "Explain", "front": "Explain it in 90 seconds", "back": "...", "course": "databricks"},
    {"id": "card_1", "type": "theory", "title": "A card", "front": "Q", "back": "A", "topic": "rag"},
    {"id": "snip_1", "type": "warmup", "title": "A snippet", "prompt": "p", "expect": "e"},
]


def test_a_course_of_your_own_has_its_own_shape_and_its_own_content():
    with tempfile.TemporaryDirectory() as tmp:
        own_bank(tmp, COURSE_BANK)

        def today(day, *more):
            out = json.loads(reps(tmp, "today", "--json", "--date", day, *more).stdout)
            return out["course"], {slot: [t["id"] for t in items] for slot, items in out["session"].items()}

        assert reps(tmp, "course", "new", "databricks", "--title", "Databricks").returncode == 0
        _, mine = today("2026-12-01", "--course", "databricks")
        assert mine["warmup"] == [] and mine["main"] == ["db_u1"] and mine["case"] == []   # units and cards only
        assert sorted(mine["theory"]) == ["db_c1", "db_c2"]
        course, default = today("2026-12-01")
        assert course == "interview" and default["warmup"] == ["snip_1"] and default["theory"] == ["card_1"]
        assert reps(tmp, "course", "set", "databricks", "case", "daily").returncode == 0
        assert today("2026-12-01", "--course", "databricks")[1]["case"] == ["db_k1"]
        reps(tmp, "record", "db_u1", "clean", "--date", "2026-12-01")
        assert today("2026-12-02", "--course", "databricks")[1]["main"] == ["db_u2"]         # the next unit
        assert reps(tmp, "course", "use", "databricks").returncode == 0
        assert today("2026-12-02")[0] == "databricks"                                       # now the one in use
        report = json.loads(reps(tmp, "progress", "--json", "--date", "2026-12-02").stdout)
        assert list(report["pillars"]) == ["Cards", "Units"] and report["pattern_readiness"] is None
        assert reps(tmp, "course", "set", "databricks", "cards_per_day", "0").returncode != 0
        assert reps(tmp, "today", "--course", "nope").returncode != 0
        assert reps(tmp, "course", "new", "databricks").returncode != 0                     # it exists already


def test_the_order_of_a_session_is_your_own_setting():
    shared = ROOT / "config" / "courses" / "interview.json"
    before = shared.read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory() as tmp:
        assert list(session(tmp, "2026-12-01")["session"]) == ["warmup", "theory", "main", "redo", "case"]
        assert reps(tmp, "course", "set", "interview", "order", "main,warmup").returncode == 0
        assert list(session(tmp, "2026-12-01")["session"])[:3] == ["main", "warmup", "theory"]
        assert (Path(tmp) / "profile" / "courses" / "interview.json").exists()               # your own copy
    assert shared.read_text(encoding="utf-8") == before                                     # the shared one is untouched


def test_practice_days_decide_what_breaks_the_streak():
    with tempfile.TemporaryDirectory() as tmp:
        for day in ("2026-11-30", "2026-12-02", "2026-12-04"):                              # Mon, Wed, Fri
            reps(tmp, "record", "warm_01", "clean", "--date", day)
        streak = lambda: json.loads(reps(tmp, "progress", "--json", "--date", "2026-12-04").stdout)["streak"]
        assert streak() == 1                                                                # Thursday was missed
        assert reps(tmp, "set", "practice_days", "mon,wed,fri").returncode == 0
        assert streak() == 3                                                                # now it was a day off
        assert "this week: 3/3 days" in reps(tmp, "progress", "--date", "2026-12-04").stdout
        assert reps(tmp, "set", "practice_days", "someday").returncode != 0


def test_what_you_solved_before_is_personal_and_decides_the_leetcode_goal():
    for path in sorted((ROOT / "tasks").glob("*.json")):                                    # nobody's history
        if not path.name.endswith("_personal.json"):                                        # in the shared bank
            assert "solved_before" not in path.read_text(encoding="utf-8"), path.name
            assert "new_on_leetcode" not in path.read_text(encoding="utf-8"), path.name
    with tempfile.TemporaryDirectory() as tmp:
        reps(tmp, "set", "leetcode_target", "300")
        reps(tmp, "record", "pat_01_two_sum", "clean", "--date", "2026-12-01")
        solved_here = lambda: json.loads(reps(tmp, "progress", "--json", "--date", "2026-12-01").stdout)["leetcode_goal"]["solved_here"]
        assert solved_here() == 1                                                           # a LeetCode problem counts
        assert reps(tmp, "flag", "pat_01_two_sum", "solved").returncode == 0
        assert solved_here() == 0                                                           # unless you had solved it before
        assert reps(tmp, "flag", "pat_01_two_sum", "new").returncode == 0
        assert solved_here() == 1
        log = Path(tmp) / "data" / "log.jsonl"
        for word in ("helped", "errors", "failed"):                                         # "errors": its old name
            log.write_text(log.read_text().replace('"clean"', f'"{word}"'))
            assert solved_here() == (0 if word == "failed" else 1), word                    # solved with help counts
            log.write_text(log.read_text().replace(f'"{word}"', '"clean"'))


def test_a_new_person_is_asked_to_choose_a_course_and_is_not_dropped_into_one():
    with tempfile.TemporaryDirectory() as tmp:
        for command in (["today"], ["progress"], ["study"], ["triage"]):
            out = reps(tmp, *command, first_run=True)
            assert out.returncode != 0 and "No course is in use yet" in out.stderr and "Traceback" not in out.stderr
        listed = json.loads(reps(tmp, "course", "list", "--json", first_run=True).stdout)
        assert listed["in_use"] is None and [c["name"] for c in listed["courses"]] == ["interview"]
        assert reps(tmp, "course", "new", "rust", "--title", "Rust", first_run=True).returncode == 0
        assert reps(tmp, "course", "use", "rust", first_run=True).returncode == 0
        mine = reps(tmp, "today", "--date", "2026-12-02", first_run=True)
        assert mine.returncode == 0 and "Rust" in mine.stdout and "Nothing here yet" in mine.stdout
        assert reps(tmp, "course", "use", "interview", first_run=True).returncode == 0     # the ready-made one is a choice too
        ready = json.loads(reps(tmp, "today", "--json", "--date", "2026-12-02", first_run=True).stdout)
        assert ready["course"] == "interview" and ready["session"]["warmup"]


run(globals())
