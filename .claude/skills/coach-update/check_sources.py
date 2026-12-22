#!/usr/bin/env python3
"""Check the coach's Anthropic sources for changes.

Used by /coach-update. Claude can't reliably tell whether a long page changed,
so this script does that part:

1. Reads every link in coach/skills/coach/principles/sources.md.
2. Lesson, doc and article pages: downloads the page's main text and makes a
   "fingerprint" (a short code that changes whenever the text changes).
   Compares it with the fingerprint saved last time.
3. Course pages and the Claude blog feed: lists their links and reports any
   that weren't there last time (possible new lessons or posts).

Page text is saved only in notes/source-snapshots/, which git ignores, so
Anthropic's text never goes into the public repo. The saved fingerprints file
holds only codes, links and dates.

Run without options to check. Run with --save after Bella has reviewed the
results, to record today's fingerprints as the new starting point.
"""

import difflib
import hashlib
import html
import json
import re
import sys
import urllib.request
from datetime import date
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent
REPO = SKILL_DIR.parents[2]
SOURCES = REPO / "coach" / "skills" / "coach" / "principles" / "sources.md"
FINGERPRINTS = SKILL_DIR / "fingerprints.json"
SNAPSHOTS = REPO / "notes" / "source-snapshots"  # private: notes/ is gitignored

# Extra list pages to watch for new material (not cited in sources.md).
WATCH_FEEDS = ["https://claude.com/resources/articles/rss.xml"]

OFFICIAL = ("academy.claude.com", "anthropic.com", "claude.com", "claude.dev",
            "platform.claude.com", "code.claude.com", "docs.claude.com",
            "support.claude.com")
USER_AGENT = "Mozilla/5.0 (compatible; ai-fluency-coach source check)"
MAX_DIFF_LINES = 40


def is_official(url):
    host = re.sub(r"^https?://", "", url).split("/")[0]
    return any(host == d or host.endswith("." + d) for d in OFFICIAL)


def is_course_page(url):
    # https://academy.claude.com/courses/<course> with no lesson after it
    return re.fullmatch(r"https://academy\.claude\.com/courses/[^/]+/?", url) is not None


def source_links():
    text = SOURCES.read_text(encoding="utf-8")
    links = []
    for url in re.findall(r"\]\((https?://[^)\s]+)\)", text):
        if is_official(url) and url not in links:
            links.append(url)
    return links


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8", errors="ignore")


def main_text(page):
    """The readable text of a page's main section, without menus or code."""
    for tag in ("main", "article", "body"):
        m = re.search(rf"<{tag}\b.*?</{tag}>", page, re.S | re.I)
        if m:
            page = m.group(0)
            break
    page = re.sub(r"<(script|style|svg|noscript|nav|footer)\b.*?</\1>", " ",
                  page, flags=re.S | re.I)
    page = re.sub(r"<(br|/p|/li|/h\d|/tr|/div)\b[^>]*>", "\n", page, flags=re.I)
    text = html.unescape(re.sub(r"<[^>]+>", " ", page))
    lines = [re.sub(r"\s+", " ", line).strip() for line in text.split("\n")]
    return "\n".join(line for line in lines if line)


def fingerprint(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def snapshot_path(url):
    name = re.sub(r"[^A-Za-z0-9]+", "-", re.sub(r"^https?://", "", url)).strip("-")
    return SNAPSHOTS / f"{name}.txt"


def course_lessons(url, page):
    path = re.sub(r"^https://academy\.claude\.com", "", url).rstrip("/")
    found = re.findall(rf'href="((?:https://academy\.claude\.com)?{re.escape(path)}/[^"#?]+)"', page)
    out = []
    for link in found:
        if link.startswith("/"):
            link = "https://academy.claude.com" + link
        if link not in out:
            out.append(link)
    return out


def feed_items(page):
    items = []
    for block in re.findall(r"<item>(.*?)</item>", page, re.S):
        title = re.search(r"<title>(.*?)</title>", block, re.S)
        link = re.search(r"<link>(.*?)</link>", block, re.S)
        when = re.search(r"<pubDate>(.*?)</pubDate>", block, re.S)
        if link:
            items.append({
                "link": link.group(1).strip(),
                "title": html.unescape(re.sub(r"<!\[CDATA\[|\]\]>", "", title.group(1))).strip() if title else "",
                "date": when.group(1).strip() if when else "",
            })
    return items


def short_diff(old, new):
    lines = list(difflib.unified_diff(old.splitlines(), new.splitlines(), lineterm="", n=0))
    lines = [l for l in lines if l[:1] in "+-" and not l.startswith(("+++", "---"))]
    shown = [l[:300] for l in lines[:MAX_DIFF_LINES]]
    if len(lines) > MAX_DIFF_LINES:
        shown.append(f"... and {len(lines) - MAX_DIFF_LINES} more changed lines")
    return shown


def main():
    save = "--save" in sys.argv
    old = json.loads(FINGERPRINTS.read_text()) if FINGERPRINTS.exists() else {}
    old_pages = old.get("pages", {})
    old_lists = old.get("lists", {})
    first_run = not old_pages
    new_pages, new_lists = {}, {}
    report = {"CHANGED": [], "UNCHANGED": [], "FIRST_CHECK": [], "FAILED": []}
    new_links = []

    links = source_links()
    for url in links:
        try:
            page = fetch(url)
        except Exception as err:  # keep going; report it
            report["FAILED"].append(f"{url} ({err}). Kept the last saved version; try again later.")
            if url in old_pages:
                new_pages[url] = old_pages[url]
            if url in old_lists:  # keep a course's lesson list, so new lessons still show up next time
                new_lists[url] = old_lists[url]
            continue

        if is_course_page(url):
            lessons = course_lessons(url, page)
            new_lists[url] = lessons
            if url in old_lists:
                new_links += [(url, l, "") for l in lessons if l not in old_lists[url]]
            continue

        text = main_text(page)
        if len(text) < 200:
            report["FAILED"].append(f"{url} (only {len(text)} characters of text found; the page may need a browser)")
            if url in old_pages:
                new_pages[url] = old_pages[url]
            continue

        fp = fingerprint(text)
        snap = snapshot_path(url)
        previous = old_pages.get(url)
        new_pages[url] = {"fingerprint": fp, "checked": date.today().isoformat()}
        if previous is None:
            report["FIRST_CHECK"].append(url)
        elif previous["fingerprint"] == fp:
            report["UNCHANGED"].append(url)
        else:
            diff = short_diff(snap.read_text(encoding="utf-8"), text) if snap.exists() else []
            report["CHANGED"].append((url, previous.get("checked", "?"), diff))
        if save:
            SNAPSHOTS.mkdir(parents=True, exist_ok=True)
            snap.write_text(text, encoding="utf-8")

    for feed in WATCH_FEEDS:
        try:
            items = feed_items(fetch(feed))
        except Exception as err:
            report["FAILED"].append(f"{feed} ({err}). Kept the last saved version; try again later.")
            new_lists[feed] = old_lists.get(feed, [])
            continue
        new_lists[feed] = [i["link"] for i in items]
        if feed in old_lists:
            new_links += [(feed, i["link"], f'{i["title"]} ({i["date"]})')
                          for i in items if i["link"] not in old_lists[feed]]

    # ---- report ----
    print(f"SOURCES_CHECKED: {len(links)} links in sources.md, plus {len(WATCH_FEEDS)} blog feed")
    if first_run:
        print("FIRST_RUN: yes. No earlier fingerprints, so nothing can be compared yet. "
              "Saving today's fingerprints sets the starting point.")
    print(f"\nCHANGED ({len(report['CHANGED'])}):")
    for url, since, diff in report["CHANGED"]:
        print(f"- {url} (last checked {since})")
        if diff:
            print("  Changed lines (- old, + new):")
            for line in diff:
                print(f"    {line}")
        else:
            print("  (no saved copy to compare; read the page)")
    print(f"\nNEW_LINKS ({len(new_links)}): links on course pages or the blog feed that weren't there last time")
    for where, link, note in new_links:
        print(f"- {link} {note}  [from {where}]")
    print(f"\nFIRST_CHECK ({len(report['FIRST_CHECK'])}):")
    for url in report["FIRST_CHECK"]:
        print(f"- {url}")
    print(f"\nUNCHANGED ({len(report['UNCHANGED'])})")
    print(f"\nFAILED ({len(report['FAILED'])}):")
    for line in report["FAILED"]:
        print(f"- {line}")

    if save:
        FINGERPRINTS.write_text(json.dumps(
            {"saved": date.today().isoformat(), "pages": new_pages, "lists": new_lists},
            indent=2) + "\n")
        print(f"\nSAVED: fingerprints recorded in {FINGERPRINTS.relative_to(REPO)}")
    else:
        print("\nNOT_SAVED: run again with --save after Bella has reviewed this.")


if __name__ == "__main__":
    main()
