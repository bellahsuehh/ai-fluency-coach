#!/usr/bin/env python3
"""Progress summary for the AI Fluency Coach plugin (/coach-progress).

  python3 progress.py [data_dir]

Reads the private learning log (learning-log.jsonl) that session coaching
fills, and does all the maths here in code, so the numbers are exact. Claude
can't reliably add up numbers in its head (Anthropic lesson: Next token
prediction), so it only puts these results into words.

Uses scores only. Prompt text in the log is never read into the output.

Prints the numbers for Claude, and saves two shareable reports (scores and
trends only) in <data_dir>/reports/: progress-report-<date>.md (text) and
progress-report-<date>.html (charts, opened in the browser on a Mac).
The chart page's layout is in progress_page.html; the numbers come from here.
"""
import json
import os
import subprocess
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

WINDOW = 10        # compare the first 10 prompts with the last 10
MIN_TREND = 4      # need at least this many prompts to show any change
TREND_LINE = 5     # the chart's trend line averages the last 5 prompts

AREAS = [  # (key in the log, name, Anthropic lesson for that area)
    ("goal", "Goal", "A closer look at Delegation",
     "https://academy.claude.com/courses/ai-fluency-framework-foundations/a-closer-look-at-delegation"),
    ("context", "Context", "Effective prompting techniques",
     "https://academy.claude.com/courses/ai-fluency-framework-foundations/effective-prompting-techniques"),
    ("output", "Output", "A closer look at Description",
     "https://academy.claude.com/courses/ai-fluency-framework-foundations/a-closer-look-at-description"),
    ("approach", "Approach", "A closer look at Description",
     "https://academy.claude.com/courses/ai-fluency-framework-foundations/a-closer-look-at-description"),
    ("working_style", "Working style", "How AI gets its character",
     "https://academy.claude.com/courses/ai-capabilities-and-limitations/how-ai-gets-its-character"),
    ("checking", "Checking", "A closer look at Discernment",
     "https://academy.claude.com/courses/ai-fluency-framework-foundations/a-closer-look-at-discernment"),
    ("follow_up", "Follow-up", "The Description-Discernment loop",
     "https://academy.claude.com/courses/ai-fluency-framework-foundations/the-description-discernment-loop"),
]
NAME = {k: n for k, n, _, _ in AREAS}
NOTE = ("Each prompt was scored automatically in the background by a separate Claude "
        "(Sonnet) helper, using a 7-area rubric based on Anthropic's AI Fluency courses. "
        "Areas a prompt didn't need are left out (n/a). These are self-tracked practice "
        "scores, not an official assessment. Prompt text is kept private and is not in "
        "this report.")
LESSON = {k: (t, u) for k, _, t, u in AREAS}


def data_dir(arg=None):
    d = arg or os.environ.get("CLAUDE_PLUGIN_DATA") or str(
        Path.home() / ".claude" / "plugins" / "data" / "ai-fluency-coach")
    return Path(d)


def level(score):
    # Same bands as scripts/session_grader_instructions.md
    if score < 2.0:
        return "Beginner"
    if score < 3.0:
        return "Developing"
    if score < 4.0:
        return "Solid"
    if score <= 4.5:
        return "Strong"
    return "Expert"


def avg(values):
    values = [v for v in values if isinstance(v, (int, float))]
    return round(sum(values) / len(values), 1) if values else None


def load(path):
    """Keep only the score fields; prompt text is dropped right away."""
    entries = []
    if not path.exists():
        return entries
    for line in path.read_text().splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if not isinstance(e.get("overall"), (int, float)):
            continue
        scores = e.get("scores")
        weakest = e.get("weakest")
        if isinstance(weakest, list):  # the grader may name two tied areas; use the first
            weakest = weakest[0] if weakest else None
        entries.append({"time": e.get("time", ""), "overall": e["overall"],
                        "scores": scores if isinstance(scores, dict) else {},
                        "weakest": weakest if isinstance(weakest, str) else None})
    entries.sort(key=lambda e: e["time"])
    return entries


def area_averages(entries):
    out = {}
    for key, *_ in AREAS:
        vals = [e["scores"].get(key) for e in entries]
        vals = [v for v in vals if isinstance(v, (int, float))]
        out[key] = (avg(vals), len(vals))
    return out


def summarize(entries):
    n = len(entries)
    s = {"count": n}
    if not n:
        return s
    dates = sorted({local_date(e["time"]) for e in entries if e["time"]})
    s["first_date"], s["last_date"], s["days"] = dates[0], dates[-1], len(dates)
    s["average"] = avg(e["overall"] for e in entries)

    if n >= 2 * WINDOW:
        size = WINDOW
    elif n >= MIN_TREND:
        size = n // 2          # too few for 10 vs 10: compare halves
    else:
        size = 0
    if size:
        early, late = entries[:size], entries[-size:]
        s["trend"] = {"size": size, "early": avg(e["overall"] for e in early),
                      "late": avg(e["overall"] for e in late)}
        s["trend"]["change"] = round(s["trend"]["late"] - s["trend"]["early"], 1)
        s["area_trend"] = {k: (area_averages(early)[k][0], area_averages(late)[k][0])
                           for k, *_ in AREAS}

    s["areas"] = area_averages(entries)
    weakest = Counter(e["weakest"] for e in entries if e["weakest"] in NAME)
    s["weakest_counts"] = weakest.most_common()

    # Focus area: most often the weakest in the recent prompts; ties go to
    # the lower recent average.
    recent = entries[-WINDOW:]
    rc = Counter(e["weakest"] for e in recent if e["weakest"] in NAME)
    if rc:
        recent_avg = area_averages(recent)
        top = max(rc.values())
        tied = [k for k, c in rc.items() if c == top]
        s["focus"] = min(tied, key=lambda k: recent_avg[k][0] or 5)
        s["focus_count"] = (top, len(recent))
    return s


def fmt(v):
    return "n/a" if v is None else f"{v:.1f}"


def report(s):
    """Markdown report: scores and trends only, safe to share."""
    L = ["# AI Fluency Coach: progress report", ""]
    if not s["count"]:
        return "\n".join(L + ["No scored prompts yet. Turn on `/coach-on` to start."]) + "\n"
    L += [f"- Prompts scored: **{s['count']}** over {s['days']} day(s) "
          f"({s['first_date']} to {s['last_date']})",
          f"- Average score: **{fmt(s['average'])}/5 · {level(s['average'])}**"]
    t = s.get("trend")
    if t:
        label = (f"first {t['size']} vs last {t['size']} prompts")
        sign = "+" if t["change"] > 0 else ""
        L.append(f"- Change ({label}): {fmt(t['early'])} → {fmt(t['late'])} "
                 f"(**{sign}{t['change']:.1f}**)")
    else:
        L.append(f"- Change over time: needs at least {MIN_TREND} scored prompts")
    L += ["", "## By area", ""]
    if t:
        L += ["| Area | Average | Times scored | Early | Recent |", "|---|---|---|---|---|"]
    else:
        L += ["| Area | Average | Times scored |", "|---|---|---|"]
    for key, name, *_ in AREAS:
        a, c = s["areas"][key]
        row = f"| {name} | {fmt(a)} | {c} |"
        if t:
            e, l = s["area_trend"][key]
            row += f" {fmt(e)} | {fmt(l)} |"
        L.append(row)
    if s["weakest_counts"]:
        L += ["", "## Most often the weakest area", ""]
        L += [f"- {NAME[k]}: {c} time(s)" for k, c in s["weakest_counts"][:3]]
    if s.get("focus"):
        title, url = LESSON[s["focus"]]
        c, of = s["focus_count"]
        L += ["", "## Focus next", "",
              f"**{NAME[s['focus']]}** (weakest in {c} of the last {of} prompts). "
              f"Anthropic lesson: [{title}]({url})"]
    L += ["", "## How these scores are made", "", NOTE, ""]
    return "\n".join(L)


def local_date(t):
    """The day a prompt was sent, in this computer's time zone."""
    try:
        return datetime.fromisoformat(t.replace("Z", "+00:00")).astimezone().strftime("%Y-%m-%d")
    except ValueError:
        return t[:10]


def chart_data(entries, s):
    """Everything the chart page draws, already calculated."""
    prompts = []
    for i, e in enumerate(entries):
        window = entries[max(0, i - TREND_LINE + 1):i + 1]
        prompts.append({"n": i + 1, "date": local_date(e["time"]), "overall": e["overall"],
                        "trend": avg(w["overall"] for w in window)})
    days = {}
    for p in prompts:
        days.setdefault(p["date"], []).append(p["overall"])
    areas = []
    for key, name, *_ in AREAS:
        a, c = s["areas"][key]
        row = {"name": name, "average": a, "times": c}
        if s.get("trend"):
            row["early"], row["recent"] = s["area_trend"][key]
        areas.append(row)
    d = {"count": s["count"], "days": s["days"], "first_date": s["first_date"],
         "last_date": s["last_date"], "average": s["average"], "level": level(s["average"]),
         "trend": s.get("trend"), "trend_window": TREND_LINE, "prompts": prompts,
         "daily": [{"date": k, "avg": avg(v), "n": len(v)} for k, v in sorted(days.items())],
         "areas": areas, "made": datetime.now().strftime("%Y-%m-%d"),
         "note": NOTE}
    if s.get("focus"):
        title, url = LESSON[s["focus"]]
        c, of = s["focus_count"]
        d["focus"] = {"name": NAME[s["focus"]], "lesson": title, "url": url, "count": c, "of": of}
    return d


def chart_page(data):
    template = (Path(__file__).resolve().parent / "progress_page.html").read_text()
    # "</" is escaped so the numbers can never end the page's data block early.
    return template.replace("__DATA__", json.dumps(data).replace("</", "<\\/"))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    base = data_dir(args[0] if args else None)
    entries = load(base / "learning-log.jsonl")
    s = summarize(entries)
    text = report(s)
    if s["count"]:
        out = base / "reports"
        out.mkdir(parents=True, exist_ok=True)
        stem = out / f"progress-report-{datetime.now().strftime('%Y-%m-%d')}"
        md, html = stem.with_suffix(".md"), stem.with_suffix(".html")
        md.write_text(text)
        html.write_text(chart_page(chart_data(entries, s)))
        print(f"REPORT_SAVED: {md}")
        print(f"CHARTS_SAVED: {html}")
        if "--open" in sys.argv and sys.platform == "darwin":
            subprocess.run(["open", str(html)], check=False)
            print("CHARTS_OPENED: yes")
        print()
    print(text)


if __name__ == "__main__":
    main()
