#!/usr/bin/env python3
"""Fetch new items for the News Watch task. Free: RSS/Atom feeds + Hacker News search API.

Usage:
  python3 fetch_news.py            # items newer than the last commit (max 3 days back)
  python3 fetch_news.py --commit   # mark everything up to the last fetch as seen
  python3 fetch_news.py --check    # test every source, print OK / FAIL
  python3 fetch_news.py --hours 36 # cloud run: items from the last 36 hours, no state file needed
Sources live in news_sources.json next to this script.
"""
import email.utils
import html
import json
import os
import re
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCES = os.path.join(HERE, "news_sources.json")
STATE = os.path.join(HERE, "news_state.json")
UA = "Mozilla/5.0 (Macintosh) news-watch/1.0"
PER_SOURCE = 8
HN_MIN_POINTS = 80


def get(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = r.read()
    if data[:2] == b"\x1f\x8b":
        import gzip
        data = gzip.decompress(data)
    return data.lstrip(b"\xef\xbb\xbf \r\n\t")


def text_of(el, *names):
    for n in names:
        for child in el:
            if child.tag.split("}")[-1] == n:
                if n == "link" and child.get("href"):
                    return child.get("href")
                if child.text:
                    return child.text.strip()
    return ""


def parse_date(s):
    if not s:
        return None
    try:
        d = email.utils.parsedate_to_datetime(s)
    except (TypeError, ValueError):
        try:
            d = datetime.fromisoformat(s.replace("Z", "+00:00"))
        except ValueError:
            return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def clean(s, n=220):
    s = re.sub(r"<[^>]+>", " ", html.unescape(s or ""))
    s = re.sub(r"\s+", " ", s).strip()
    return s[:n] + ("…" if len(s) > n else "")


def feed_items(name, url):
    root = ET.fromstring(get(url))
    items = [e for e in root.iter() if e.tag.split("}")[-1] in ("item", "entry")]
    out = []
    for it in items:
        out.append({
            "source": name,
            "title": clean(text_of(it, "title"), 160),
            "link": text_of(it, "link"),
            "date": parse_date(text_of(it, "pubDate", "published", "updated", "date")),
            "summary": clean(text_of(it, "description", "summary", "content")),
        })
    return out


def hn_items(keywords, since):
    out = []
    for kw in keywords:
        q = urllib.parse.urlencode({"query": kw, "tags": "story",
                                    "numericFilters": f"created_at_i>{int(since.timestamp())},points>{HN_MIN_POINTS}"})
        data = json.loads(get("https://hn.algolia.com/api/v1/search?" + q))
        for h in data.get("hits", []):
            out.append({
                "source": f"Hacker News ({kw}, {h.get('points')} pts)",
                "title": clean(h.get("title"), 160),
                "link": h.get("url") or f"https://news.ycombinator.com/item?id={h['objectID']}",
                "date": datetime.fromtimestamp(h["created_at_i"], timezone.utc),
                "summary": "",
            })
    return out


def load(path, default):
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def main():
    sources = {k: v for k, v in load(SOURCES, {}).items() if not k.startswith("_")}
    state = load(STATE, {})
    now = datetime.now(timezone.utc)

    if "--commit" in sys.argv:
        if state.get("pending"):
            state["last_run"] = state.pop("pending")
            json.dump(state, open(STATE, "w"), indent=2)
            print(f"Committed. Next run shows items after {state['last_run']}.")
        else:
            print("Nothing pending.")
        return

    if "--check" in sys.argv:
        for subject, cfg in sources.items():
            for name, url in cfg.get("feeds", []):
                try:
                    n = len(feed_items(name, url))
                    print(f"OK   {n:3d}  {subject} / {name}")
                except Exception as e:  # noqa: BLE001
                    print(f"FAIL      {subject} / {name}: {e}")
        return

    hours = None
    if "--hours" in sys.argv:
        hours = float(sys.argv[sys.argv.index("--hours") + 1])
        since = now - timedelta(hours=hours)
    else:
        since = max(datetime.fromisoformat(state["last_run"]) if state.get("last_run") else now - timedelta(days=1),
                    now - timedelta(days=3))
    lines, total, failures = [f"# News since {since:%Y-%m-%d %H:%M} UTC", ""], 0, []
    for subject, cfg in sources.items():
        items, seen = [], set()
        for name, url in cfg.get("feeds", []):
            try:
                new = [i for i in feed_items(name, url) if i["date"] and i["date"] > since]
                items += sorted(new, key=lambda i: i["date"], reverse=True)[:PER_SOURCE]
            except Exception as e:  # noqa: BLE001
                failures.append(f"{name}: {e}")
        if cfg.get("hn_keywords"):
            try:
                items += hn_items(cfg["hn_keywords"], since)
            except Exception as e:  # noqa: BLE001
                failures.append(f"Hacker News: {e}")
        lines += [f"## {subject}", ""]
        for i in items:
            key = i["title"].lower()[:80]
            if key in seen:
                continue
            seen.add(key)
            total += 1
            lines.append(f"- [{i['source']}] {i['title']} ({i['date']:%m-%d}) {i['link']}")
            if i["summary"]:
                lines.append(f"  {i['summary']}")
        lines.append("")
    if failures:
        lines += ["## Sources that failed", *[f"- {f}" for f in failures], ""]
    if total == 0:
        print("NO NEW ITEMS")
        if failures:
            print("\n".join(["Sources that failed:", *failures]))
        return
    if hours is None:
        state["pending"] = now.isoformat()
        json.dump(state, open(STATE, "w"), indent=2)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
