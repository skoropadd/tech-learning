"""The progress page: the streak, the days and everything logged, as one HTML file.

    python3 scripts/reps.py page            # draws data/progress.html

This file only draws. Every number comes from scripts/reps.py, which hands itself over as `core`
(see `build`), so the page cannot count differently from `progress`. Standard library only.

The page is one file. It loads nothing from anywhere else and can be read without JavaScript; with
it, a day and the chart show what is behind them.

What is on the page is a choice: that you showed up, and what you did. Results and the bars of the
task bank are not on it. They are in `progress`.
"""
import html
import json
from collections import Counter
from datetime import date, timedelta

KINDS = ("session", "outside", "learning")      # fixed order: a kind keeps its colour and its place
KIND_NAMES = {"session": "Sessions in the tool", "outside": "Practice elsewhere", "learning": "Learning on your own"}
KIND_HINTS = {"session": "cards, warm-ups, tasks", "outside": "puzzles, problems", "learning": "videos, chapters"}
# What a session's items are called, in the order they are named. A type that is not here is named as it is.
TYPE_WORDS = {
    "warmup": ("warm-up", "warm-ups"), "theory": ("card", "cards"), "oop": ("class exercise", "class exercises"),
    "debug": ("bug hunt", "bug hunts"), "pattern": ("problem", "problems"),
    "case": ("90-second answer", "90-second answers"), "unit": ("study unit", "study units"),
}
MILESTONES = (3, 7, 14, 21, 30, 50, 75, 100, 150, 200, 250, 300, 365)
DAYS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
FULL_DAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
FULL_MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September",
               "October", "November", "December")
MAX_WEEKS = 12          # the calendar shows at most this many weeks; the chart and the list show everything
OPEN_DAYS = 14          # the list shows this many days; older ones are folded away


def esc(text):
    return html.escape(str(text), quote=True)


def plural(n, one, many=None):
    return f"{n} {one if n == 1 else (many or one + 's')}"


def short(d):
    return f"{d.day} {MONTHS[d.month - 1]}"


def weekday(d):
    return f"{DAYS[d.weekday()]} {short(d)}"


def kind_of(entry, core):
    if entry.get("type") == core.LEARNING:
        return "learning"
    return "outside" if entry.get("outside") else "session"


def rows_for(kinds, core):
    """What was done on one day, as (kind, text) lines. A session is one line; the rest is named by its title."""
    rows = []
    if kinds["session"]:
        counts = Counter(str(entry.get("type") or "item") for entry in kinds["session"])
        order = [t for t in TYPE_WORDS if t in counts] + sorted(t for t in counts if t not in TYPE_WORDS)
        words = [plural(counts[t], *TYPE_WORDS.get(t, (t, t + "s"))) for t in order]
        rows.append(("session", "Session: " + ", ".join(words)))
    for entry in kinds["outside"]:
        rows.append(("outside", entry.get("title") or "Practice elsewhere"))
    for entry in kinds["learning"]:
        text = entry.get("title") or "Learning"
        if entry.get("minutes"):
            text += " · " + core.hours_and_minutes(entry["minutes"])
        rows.append(("learning", text))
    return rows


def next_milestone(streak):
    for milestone in MILESTONES:
        if milestone > streak:
            return milestone
    return (streak // 100 + 1) * 100


def nice_axis(total):
    """A step and a top for an axis that starts at 0: at most five steps, round numbers."""
    step = 1
    for step in (1, 2, 5, 10, 20, 25, 50, 100, 200, 250, 500, 1000, 2000, 2500, 5000, 10000):
        if total / step <= 5:
            break
    return step, step * max(1, -(-total // step))


def x_ticks(all_days):
    """Which days get a label under the chart: the first, the last, and round dates between that fit."""
    span = len(all_days) - 1
    if span <= 42:
        wanted = [i for i, d in enumerate(all_days) if d.weekday() == 0]
    elif span <= 400:
        wanted = [i for i, d in enumerate(all_days) if d.day == 1]
    else:
        wanted = [i for i, d in enumerate(all_days) if d.day == 1 and d.month in (1, 4, 7, 10)]
    keep = [0]
    for i in wanted:
        if (i - keep[-1]) / span >= 0.16 and (span - i) / span >= 0.16:
            keep.append(i)
    return keep + [span]


# ---------- the parts of the page ----------

def hero_html(report, lit, day_off):
    streak, longest = report["streak"], report["longest_streak"]
    if streak >= 2:
        lead = f"{weekday(lit[0])} to {weekday(lit[-1])}."
    elif streak == 1:
        lead = f"Started on {weekday(lit[0])}."
    else:
        lead = "No streak is running."
    if streak > 1 and streak == longest:
        lead += " Your longest streak so far."
    elif longest > streak:
        lead += f" Your longest so far: {plural(longest, 'day')}."
    if report["practised_today"]:
        today = "Today is done."
    elif streak and day_off:
        today = "Today is a day off, so your streak is safe."
    elif streak:
        today = f"Today is still open: one thing today makes it {streak + 1}."
    else:
        today = "Log one thing today and a new streak starts."
    goal = next_milestone(streak)
    flame = '<span class="flame" aria-hidden="true">🔥</span>' if streak >= 3 else ""
    return f"""
<section class="card hero" aria-label="Your streak">
  <div class="streak">
    <div class="figure"><span class="n">{streak}</span>{flame}</div>
    <div class="unit">{'day' if streak == 1 else 'days'} in a row</div>
  </div>
  <div class="side">
    <p class="lead">{esc(lead)}</p>
    <p>{esc(today)}</p>
    <div class="meter" role="img" aria-label="{streak} of {goal} days to the next milestone">
      <div class="meter-top"><span>Next milestone: <b>{goal} days</b></span><span>{goal - streak} to go</span></div>
      <div class="track"><div class="fill" style="width:{100 * streak / goal:.1f}%"></div></div>
    </div>
  </div>
</section>"""


def tiles_html(report, days, log, core):
    planned, week = len(report["practice_days"]), report["days_this_week"]
    learning = report["learning"]
    tiles = [
        ("Days practised", str(len(days)), "since " + short(date.fromisoformat(min(days)))),
        ("Days this week", str(week), (f"of {plural(planned, 'practice day')}" if week <= planned
                                       else f"more than your {plural(planned, 'practice day')}")),
        ("Things logged", str(len(log)), "cards, problems, videos"),
    ]
    if learning["logged"]:
        timed = sum(1 for entry in log if entry.get("type") == core.LEARNING and entry.get("minutes"))
        note = plural(learning["logged"], "thing")
        if timed < learning["logged"]:
            note += f", {timed} with a time"
        if learning["minutes"]:
            tiles.append(("Learning time logged", core.hours_and_minutes(learning["minutes"]), note))
        else:
            tiles.append(("Learned on your own", str(learning["logged"]), "videos, chapters"))
    cells = "".join(f'<div class="tile"><div class="label">{esc(label)}</div>'
                    f'<div class="value{" long" if len(value) > 11 else ""}">{esc(value)}</div>'
                    f'<div class="note">{esc(note)}</div></div>' for label, value, note in tiles)
    return f'<section class="tiles" aria-label="Totals">{cells}</section>'


def legend_html(counts):
    items = "".join(f'<li><span class="sw k-{kind}"></span>{esc(KIND_NAMES[kind])} <b>{counts[kind]}</b></li>'
                    for kind in KINDS if counts[kind])
    return f'<ul class="legend">{items}</ul>'


def keys_html(counts, has_streak):
    items = "".join(f'<li><span class="sw k-{kind}"></span><span><b>{esc(KIND_NAMES[kind])} · {counts[kind]}</b>'
                    f'<small>{esc(KIND_HINTS[kind])}</small></span></li>' for kind in KINDS if counts[kind])
    items += '<li><span class="sw-today"></span><span>today</span></li>'
    if has_streak:
        items += '<li><span class="sw-chain"></span><span>your streak</span></li>'
    return f'<ul class="keys">{items}</ul>'


def calendar_html(days, first, day, lit, between, core, tips):
    """Whole weeks, Monday to Sunday, up to the week of today. A practised day is washed in the colour of
    what there was most of, with a strip for every kind; a line runs under the days of the streak."""
    start = min(first, day)
    start -= timedelta(days=start.weekday())
    end = day + timedelta(days=6 - day.weekday())
    if (end - start).days + 1 > 7 * MAX_WEEKS:
        start = end - timedelta(days=7 * MAX_WEEKS - 1)
    chain = set(lit) | set(between)
    cells = [f'<div class="dow" aria-hidden="true">{name}</div>' for name in DAYS]
    cursor = start
    while cursor <= end:
        iso = cursor.isoformat()
        kinds = days.get(iso)
        classes, inner, attrs = ["day"], "", ""
        if kinds:
            classes.append("lit")
            most = max(KINDS, key=lambda kind: len(kinds[kind]))       # on a tie, the first in the fixed order
            parts = "".join(f'<i class="k-{kind}"></i>' for kind in KINDS if kinds[kind])
            inner = f'<span class="wash k-{most}"><span class="bar">{parts}</span></span>'
        elif cursor < first:
            classes.append("before")
        elif cursor > day:
            classes.append("future")
        else:
            classes.append("empty")
        if cursor == day:
            classes.append("today")
        if cursor in chain:
            classes.append("chain")
            if cursor.weekday() == 0 or cursor - timedelta(days=1) not in chain:
                classes.append("cap-l")
            if cursor.weekday() == 6 or cursor + timedelta(days=1) not in chain:
                classes.append("cap-r")
        if cursor.day == 1 or cursor == start:
            classes.append("tagged")
            inner += f'<span class="tag">{MONTHS[cursor.month - 1]}</span>'
        if kinds or first <= cursor <= day:
            if kinds:
                rows = [[kind, None, text] for kind, text in rows_for(kinds, core)]
            else:
                rows = [[None, None, "Nothing logged yet" if cursor == day else "Nothing logged"]]
            tips[iso] = {"title": weekday(cursor) + (" · today" if cursor == day else ""), "rows": rows}
            label = weekday(cursor) + ": " + "; ".join(row[2] for row in rows)
            attrs = f' tabindex="0" data-day="{iso}" aria-label="{esc(label)}"'
        cells.append(f'<div class="{" ".join(classes)}"{attrs}>{inner}<span class="num">{cursor.day}</span></div>')
        cursor += timedelta(days=1)
    return '<div class="cal" role="group" aria-label="Your days">' + "".join(cells) + "</div>"


def chart_html(days, first, last, counts, chart):
    """Everything logged, added up day by day, one band for each kind."""
    all_days = [first + timedelta(days=i) for i in range((last - first).days + 1)]
    if len(all_days) < 2:
        return '<p class="sub">The chart starts on your second day.</p>'
    present = [kind for kind in KINDS if counts[kind]]
    running = {kind: 0 for kind in present}
    series = {kind: [] for kind in present}
    for d in all_days:
        kinds = days.get(d.isoformat())
        for kind in present:
            running[kind] += len(kinds[kind]) if kinds else 0
            series[kind].append(running[kind])
    total = [sum(series[kind][i] for kind in present) for i in range(len(all_days))]
    step, top = nice_axis(total[-1])
    span = len(all_days) - 1

    def x(i):
        return 100 * i / span

    def y(value):
        return 100 - 100 * value / top

    shapes = []
    lower = [0] * len(all_days)
    for kind in present:
        upper = [lower[i] + series[kind][i] for i in range(len(all_days))]
        # A band and its line start one day before that kind's first entry, not at the left edge:
        # a line drawn from the start would colour days on which there was nothing of that kind.
        begin = max(0, next(i for i, value in enumerate(series[kind]) if value) - 1)
        up = [f"{x(i):.2f},{y(upper[i]):.2f}" for i in range(begin, len(all_days))]
        down = [f"{x(i):.2f},{y(lower[i]):.2f}" for i in reversed(range(begin, len(all_days)))]
        shapes.append(f'<polygon class="band k-{kind}" points="{" ".join(up + down)}"/>')
        shapes.append(f'<polyline class="edge k-{kind}" points="{" ".join(up)}"/>')
        lower = upper
    lines = "".join(f'<div class="gl{" base" if value == 0 else ""}" style="bottom:{100 * value / top:.2f}%"></div>'
                    for value in range(0, top + 1, step))
    y_labels = "".join(f'<span style="bottom:{100 * value / top:.2f}%">{value}</span>'
                       for value in range(0, top + 1, step))

    def place(i):
        if i in (0, span):
            return "first" if i == 0 else "last"
        return "near" if min(i, span - i) / span < 0.3 else ""
    x_labels = "".join(f'<span class="{place(i)}" style="left:{x(i):.2f}%">{short(all_days[i])}</span>'
                       for i in x_ticks(all_days))
    chart.update({"dates": [weekday(d) for d in all_days], "kinds": [[kind, KIND_NAMES[kind]] for kind in present],
                  "series": series, "total": total})
    drawn = "".join(shapes)
    summary = (f"Everything you logged from {short(first)} to {short(last)}, added up: {total[-1]} in all. "
               + ", ".join(f"{KIND_NAMES[kind]} {counts[kind]}" for kind in present) + ".")
    return f"""
<figure class="chart">
  {legend_html(counts)}
  <div class="plot-grid">
    <div class="yaxis" aria-hidden="true">{y_labels}</div>
    <div class="plot" id="plot" tabindex="0" role="img" aria-label="{esc(summary)}">
      {lines}
      <svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">{drawn}</svg>
      <div class="cross" hidden></div>
    </div>
    <div class="endlabel" aria-hidden="true"><span style="top:{y(total[-1]):.2f}%"><b>{total[-1]}</b> in all</span></div>
    <div class="xaxis" aria-hidden="true">{x_labels}</div>
  </div>
</figure>"""


def list_html(days, core):
    def one(iso):
        rows = "".join(f'<li><span class="key k-{kind}"></span><span>{esc(text)}</span></li>'
                       for kind, text in rows_for(days[iso], core))
        return f'<li><div class="d">{weekday(date.fromisoformat(iso))}</div><ul>{rows}</ul></li>'

    newest_first = sorted(days, reverse=True)
    shown, older = newest_first[:OPEN_DAYS], newest_first[OPEN_DAYS:]
    out = '<ol class="days">' + "".join(one(iso) for iso in shown) + "</ol>"
    if older:
        out += (f'<details><summary>{plural(len(older), "earlier day")}</summary><ol class="days">'
                + "".join(one(iso) for iso in older) + "</ol></details>")
    return out


def build(core, log, day, now):
    """The whole page as text, for `day` as today.

    `core` is scripts/reps.py itself, handed over by the command that draws. The streak and the totals
    are asked from it (`log_report`, `streak_days`), so they are counted in one place. It is not
    imported here: it runs as a script, and an import would load a second copy of it."""
    log = sorted(log, key=lambda entry: entry["date"])      # a thing logged later for an earlier day
    title = "Your learning so far"
    stamp = f"{FULL_DAYS[day.weekday()]} {day.day} {FULL_MONTHS[day.month - 1]} {day.year}"
    stale = f"This page shows {weekday(day)}. It is drawn again when something is logged, or with"
    made = (f"Drawn from your log on {short(now.date())} {now.year} at {now:%H:%M}. "
            "It is drawn again each time something is logged.")
    data = {"drawn": day.isoformat()}
    if not log:
        body = ('<section class="card"><h2>Nothing is logged yet</h2><p class="sub">Your streak, your days and '
                'everything you do will show here after the first thing you log.</p></section>')
    else:
        report = core.log_report(log, day)
        lit, between = core.streak_days(log, day, report["practice_days"])
        day_off = core.WEEKDAYS[day.weekday()] not in report["practice_days"]
        days = {}                                   # "2026-12-01" -> {kind: [entries]}, oldest day first
        for entry in log:
            days.setdefault(entry["date"], {kind: [] for kind in KINDS})[kind_of(entry, core)].append(entry)
        counts = {kind: sum(len(kinds[kind]) for kinds in days.values()) for kind in KINDS}
        first = date.fromisoformat(min(days))
        last = max(day, date.fromisoformat(max(days)))
        tips, chart = {}, {}
        body = "".join([
            hero_html(report, lit, day_off),
            tiles_html(report, days, log, core),
            '<section class="card"><h2>Your days</h2><p class="sub">The colours say what you did that day.</p>'
            '<div class="days-wrap">',
            calendar_html(days, first, day, lit, between, core, tips),
            keys_html(counts, bool(lit)),
            "</div></section>",
            '<section class="card"><h2>Everything you logged, added up</h2>'
            '<p class="sub">Each card, each problem and each video counts as one.</p>',
            chart_html(days, first, last, counts, chart),
            "</section>",
            '<section class="card"><h2>What you did</h2><p class="sub">Day by day, the newest first.</p>',
            list_html(days, core),
            "</section>",
        ])
        data.update(days=tips, chart=chart)
    # Titles are a person's own words: in the data block no "<" is left, so none of them can end the block.
    block = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    return PAGE.format(title=title, stamp=stamp, stale=esc(stale), body=body, made=esc(made), css=CSS, js=JS,
                       data=block)


PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<title>{title}</title>
<style>{css}</style>
</head>
<body>
<main>
<header><h1>{title}</h1><p class="when">{stamp}</p></header>
<p id="stale" class="stale" hidden>{stale} <code>python3 scripts/reps.py page</code></p>
{body}
<footer>{made}</footer>
</main>
<div id="tip" class="tip" hidden></div>
<script type="application/json" id="page-data">{data}</script>
<script>{js}</script>
</body>
</html>
"""

DARK = """color-scheme: dark; --page: #0b0b0b; --surface-1: #191919; --text-primary: #efefef; --text-secondary: #9c9c9c;
  --grid: #303030; --axis: #474747; --border: rgba(255,255,255,.10); --track: #303030;
  --k-session: #338ced; --k-outside: #e76624; --k-learning: #00a888; --wash: .30; --shadow: rgba(0,0,0,.5);"""

CSS = """
:root { color-scheme: light; --page: #f9f9f9; --surface-1: #ffffff; --text-primary: #191919; --text-secondary: #666666;
  --grid: #e7e7e7; --axis: #c2c2c2; --border: rgba(11,11,11,.10); --track: #e7e7e7;
  --k-session: #257de0; --k-outside: #f47230; --k-learning: #00b894; --wash: .20; --shadow: rgba(0,0,0,.14); }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { %(dark)s } }
:root[data-theme="dark"] { %(dark)s }
* { box-sizing: border-box; }
body { margin: 0; background: var(--page); color: var(--text-primary);
  font: 15px/1.45 system-ui, -apple-system, "Segoe UI", sans-serif; -webkit-font-smoothing: antialiased; }
main { max-width: 760px; margin: 0 auto; padding: 28px 16px 36px; display: grid; gap: 16px; }
h1 { font-size: 22px; font-weight: 650; margin: 0; letter-spacing: -.01em; }
.when { margin: 2px 0 0; color: var(--text-secondary); font-size: 14px; }
h2 { font-size: 16px; font-weight: 650; margin: 0 0 2px; }
.sub { color: var(--text-secondary); font-size: 13px; margin: 0 0 14px; }
.card { background: var(--surface-1); border: 1px solid var(--border); border-radius: 16px; padding: 20px; min-width: 0; }
footer { color: var(--text-secondary); font-size: 12px; padding: 0 4px; }
.stale { margin: 0; padding: 10px 14px; border: 1px solid var(--border); border-radius: 12px; background: var(--surface-1);
  color: var(--text-secondary); font-size: 13px; }
.stale code { font: 12px ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; color: var(--text-primary); white-space: nowrap; }
.k-session { --k: var(--k-session); } .k-outside { --k: var(--k-outside); } .k-learning { --k: var(--k-learning); }

.hero { display: grid; grid-template-columns: auto minmax(0, 1fr); gap: 12px 36px; align-items: center; padding: 24px 28px; }
.figure { display: flex; align-items: flex-start; gap: 6px; }
.figure .n { font-size: 92px; line-height: .92; font-weight: 700; letter-spacing: -.03em; }
.figure .flame { font-size: 30px; line-height: 1; margin-top: 6px; }
.unit { font-size: 17px; font-weight: 600; margin-top: 6px; }
.hero p { margin: 0 0 3px; }
.hero .lead { color: var(--text-secondary); }
.meter { margin-top: 14px; }
.meter-top { display: flex; justify-content: space-between; gap: 12px; font-size: 13px; color: var(--text-secondary); margin-bottom: 6px; }
.meter-top b { color: var(--text-primary); font-weight: 600; }
.track { height: 8px; border-radius: 99px; background: var(--track); overflow: hidden; }
.fill { height: 100%; border-radius: 99px; background: var(--text-primary); }

.tiles { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 12px; }
.tile { background: var(--surface-1); border: 1px solid var(--border); border-radius: 14px; padding: 14px 16px; min-width: 0; }
.tile .label { font-size: 13px; color: var(--text-secondary); }
.tile .value { font-size: 26px; font-weight: 650; letter-spacing: -.01em; margin: 2px 0 1px; white-space: nowrap; }
.tile .value.long { font-size: 21px; line-height: 1.795; }
.tile .note { font-size: 12px; color: var(--text-secondary); }

.legend { list-style: none; margin: 0 0 16px; padding: 0; display: flex; flex-wrap: wrap; gap: 6px 18px;
  font-size: 13px; color: var(--text-secondary); }
.legend li { display: flex; align-items: center; gap: 7px; }
.legend b { color: var(--text-primary); font-weight: 600; }
.sw { width: 10px; height: 10px; border-radius: 3px; background: var(--k); flex: none; }
.sw-today { width: 8px; height: 8px; border-radius: 3px; box-shadow: 0 0 0 2px var(--text-primary); flex: none; margin: 0 1px; }
.sw-chain { width: 14px; height: 3px; border-radius: 2px; background: var(--text-primary); flex: none; margin-left: -2px; }

.days-wrap { display: grid; grid-template-columns: minmax(0, 470px) auto; gap: 16px 36px; align-items: start; }
.keys { list-style: none; margin: 30px 0 0; padding: 0; display: grid; gap: 13px; font-size: 13px; color: var(--text-secondary); }
.keys li { display: grid; grid-template-columns: 22px minmax(0, 1fr); align-items: center; }
.keys li .sw { margin-top: 5px; align-self: start; }
.keys b { display: block; color: var(--text-primary); font-weight: 600; white-space: nowrap; }
.keys small { display: block; font-size: 13px; }

.cal { display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); gap: 14px 8px; max-width: 470px; padding-bottom: 8px; }
.dow { font-size: 12px; color: var(--text-secondary); text-align: center; margin-bottom: -6px; }
.day { position: relative; aspect-ratio: 1 / 1; border-radius: 10px; display: grid; place-items: center;
  font-size: 15px; font-variant-numeric: tabular-nums; color: var(--text-secondary); outline: none; }
.day.empty { box-shadow: inset 0 0 0 1px var(--grid); }
.day.before, .day.future { opacity: .45; }
.day.lit { color: var(--text-primary); font-weight: 600; }
.day .wash { position: absolute; inset: 0; border-radius: inherit; overflow: hidden; }
.day .wash::before { content: ""; position: absolute; inset: 0; background: var(--k); opacity: var(--wash); }
.day .bar { position: absolute; left: 0; right: 0; bottom: 0; height: 6px; display: flex; gap: 2px; }
.day .bar i { flex: 1; background: var(--k); }
.day .num { position: relative; }
.day .tag { position: absolute; top: 4px; left: 0; right: 0; text-align: center; font-size: 9px; font-weight: 600;
  letter-spacing: .04em; text-transform: uppercase; color: var(--text-secondary); }
.day.tagged .num { transform: translateY(4px); }
.day.today { box-shadow: 0 0 0 2px var(--surface-1), 0 0 0 4px var(--text-primary); }
.day[tabindex]:hover, .day[tabindex]:focus-visible { filter: brightness(.96); }
.day[tabindex]:focus-visible { box-shadow: 0 0 0 2px var(--surface-1), 0 0 0 4px var(--axis); }
.day.chain::after { content: ""; position: absolute; left: -4px; right: -4px; bottom: -9px; height: 3px; background: var(--text-primary); }
.day.chain.cap-l::after { left: 0; border-top-left-radius: 2px; border-bottom-left-radius: 2px; }
.day.chain.cap-r::after { right: 0; border-top-right-radius: 2px; border-bottom-right-radius: 2px; }

.chart { margin: 0; }
.plot-grid { display: grid; grid-template-columns: 30px minmax(0, 1fr) 72px; }
.yaxis, .plot, .endlabel { position: relative; height: 200px; }
.yaxis span { position: absolute; right: 8px; transform: translateY(50%); font-size: 12px; color: var(--text-secondary);
  font-variant-numeric: tabular-nums; }
.plot { outline: none; touch-action: pan-y; }
.plot:focus-visible { box-shadow: 0 0 0 2px var(--axis); border-radius: 4px; }
.gl { position: absolute; left: 0; right: 0; height: 1px; background: var(--grid); transform: translateY(50%); }
.gl.base { background: var(--axis); }
.plot svg { position: absolute; inset: 0; width: 100%; height: 100%; overflow: visible; }
.band { fill: var(--k); fill-opacity: .14; }
.edge { fill: none; stroke: var(--k); stroke-width: 2; vector-effect: non-scaling-stroke; stroke-linejoin: round; stroke-linecap: round; }
.cross { position: absolute; top: 0; bottom: 0; width: 1px; background: var(--axis); pointer-events: none; }
.endlabel span { position: absolute; left: 10px; transform: translateY(-50%); font-size: 13px; color: var(--text-secondary); white-space: nowrap; }
.endlabel b { color: var(--text-primary); font-size: 15px; font-weight: 650; }
.xaxis { grid-column: 2; position: relative; height: 20px; margin-top: 7px; }
.xaxis span { position: absolute; top: 0; transform: translateX(-50%); font-size: 12px; color: var(--text-secondary);
  white-space: nowrap; font-variant-numeric: tabular-nums; }
.xaxis span.first { transform: none; } .xaxis span.last { transform: translateX(-100%); }

.days { list-style: none; margin: 0; padding: 0; }
.days > li { display: grid; grid-template-columns: 92px minmax(0, 1fr); gap: 4px 12px; padding: 9px 0; border-top: 1px solid var(--grid); }
.days > li:first-child { border-top: 0; padding-top: 2px; }
.days .d { color: var(--text-secondary); font-size: 13px; padding-top: 1px; font-variant-numeric: tabular-nums; }
.days ul { list-style: none; margin: 0; padding: 0; display: grid; gap: 3px; }
.days ul li { display: flex; gap: 9px; align-items: baseline; }
.days ul li span:last-child { min-width: 0; overflow-wrap: anywhere; }
.key { width: 8px; height: 8px; border-radius: 50%; background: var(--k); flex: none; transform: translateY(-1px); }
details summary { cursor: pointer; color: var(--text-secondary); font-size: 13px; padding: 10px 0 4px; }

.tip { position: fixed; z-index: 10; max-width: 300px; background: var(--surface-1); color: var(--text-primary);
  border: 1px solid var(--border); border-radius: 10px; padding: 8px 11px; font-size: 13px; line-height: 1.4;
  box-shadow: 0 6px 24px var(--shadow); pointer-events: none; overflow-wrap: anywhere; }
.tip[hidden], .cross[hidden], .stale[hidden] { display: none; }
.tip-title { font-weight: 650; margin-bottom: 3px; }
.tip-row { display: flex; gap: 7px; align-items: baseline; }
.tip-row b { font-weight: 650; }
.tip-row b + span { color: var(--text-secondary); }
.tip-key { width: 10px; height: 2px; border-radius: 1px; background: var(--k); align-self: center; flex: none; }

@media (max-width: 700px) {
  .days-wrap { grid-template-columns: minmax(0, 1fr); }
  .keys { order: -1; margin: 0 0 4px; display: flex; flex-wrap: wrap; gap: 6px 16px; }
  .keys li { display: flex; gap: 7px; align-items: center; }
  .keys li .sw { margin-top: 0; align-self: center; }
  .keys b { display: inline; }
  .keys small { display: none; }
}
@media (max-width: 560px) {
  main { padding: 20px 12px 28px; gap: 12px; }
  .card { padding: 16px; }
  .hero { grid-template-columns: minmax(0, 1fr); padding: 20px; }
  .figure .n { font-size: 76px; }
  .cal { gap: 14px 6px; }
  .tile .value { font-size: 23px; }
  .plot-grid { grid-template-columns: 26px minmax(0, 1fr) 62px; }
  .xaxis span.near { display: none; }
  .days > li { grid-template-columns: 78px minmax(0, 1fr); }
}
""".replace("%(dark)s", DARK)

JS = """
(function () {
  var data;
  try { data = JSON.parse(document.getElementById('page-data').textContent); } catch (e) { return; }

  // A page that is opened on a later day says which day it shows.
  var stale = document.getElementById('stale');
  if (stale && data.drawn) {
    var now = new Date();
    var today = now.getFullYear() + '-' + ('0' + (now.getMonth() + 1)).slice(-2) + '-' + ('0' + now.getDate()).slice(-2);
    if (today !== data.drawn) { stale.hidden = false; }
  }

  var tip = document.getElementById('tip');
  function show(title, rows, x, y) {
    tip.textContent = '';
    var head = document.createElement('div');
    head.className = 'tip-title';
    head.textContent = title;
    tip.appendChild(head);
    rows.forEach(function (row) {
      var line = document.createElement('div');
      line.className = 'tip-row';
      if (row[0]) { var key = document.createElement('span'); key.className = 'tip-key k-' + row[0]; line.appendChild(key); }
      if (row[1] !== null) { var value = document.createElement('b'); value.textContent = row[1]; line.appendChild(value); }
      var text = document.createElement('span');
      text.textContent = row[2];
      line.appendChild(text);
      tip.appendChild(line);
    });
    tip.hidden = false;
    var w = tip.offsetWidth, h = tip.offsetHeight;
    var left = Math.max(8, Math.min(window.innerWidth - w - 8, x - w / 2));
    var top = y - h - 10;
    if (top < 8) { top = y + 28; }
    tip.style.left = left + 'px';
    tip.style.top = top + 'px';
  }
  function hide() { tip.hidden = true; }

  Array.prototype.forEach.call(document.querySelectorAll('.day[data-day]'), function (cell) {
    var day = (data.days || {})[cell.getAttribute('data-day')];
    if (!day) { return; }
    function open() { var r = cell.getBoundingClientRect(); show(day.title, day.rows, r.left + r.width / 2, r.top); }
    cell.addEventListener('pointerenter', open);
    cell.addEventListener('focus', open);
    cell.addEventListener('pointerleave', hide);
    cell.addEventListener('blur', hide);
  });

  var plot = document.getElementById('plot');
  var chart = data.chart;
  if (plot && chart && chart.dates) {
    var cross = plot.querySelector('.cross');
    var n = chart.dates.length, at = -1;
    function point(i) {
      at = Math.max(0, Math.min(n - 1, i));
      var r = plot.getBoundingClientRect();
      var x = at / (n - 1);
      cross.style.left = (x * 100) + '%';
      cross.hidden = false;
      var rows = [[null, String(chart.total[at]), 'in all']];
      chart.kinds.forEach(function (kind) { rows.push([kind[0], String(chart.series[kind[0]][at]), kind[1]]); });
      show(chart.dates[at], rows, r.left + x * r.width, r.top + 6);
    }
    function leave() { cross.hidden = true; hide(); }
    plot.addEventListener('pointermove', function (e) {
      var r = plot.getBoundingClientRect();
      point(Math.round((e.clientX - r.left) / r.width * (n - 1)));
    });
    plot.addEventListener('pointerleave', leave);
    plot.addEventListener('focus', function () { point(at < 0 ? n - 1 : at); });
    plot.addEventListener('blur', leave);
    plot.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowLeft') { point(at - 1); e.preventDefault(); }
      if (e.key === 'ArrowRight') { point(at + 1); e.preventDefault(); }
    });
  }
})();
"""
