#!/usr/bin/env python3
"""Check how widely each candidate story was covered, using the free Google News RSS search.

News Watch runs this after fetch_news.py: it passes ~10 candidate stories per subject and gets
back, for each one, how many different outlets reported the same story in the last 7 days.
Stories covered by more (and more reliable) outlets go first; thin ones are dropped.

Usage:
  python3 news-watch/corroborate.py candidates.json            # [{"title": ..., "url": ..., "source": ...}, ...]
  python3 news-watch/corroborate.py --title "Formlabs launches Form 5"  --title "..."
Output: JSON list sorted by score (best first), one entry per candidate:
  {"title", "url", "source", "outlets": n, "solid": n, "keep": bool, "score", "matches": [{"outlet", "title", "url", "date"}]}
No API key, no cost. Stdlib only. About 1 request per second.
"""
import argparse, json, re, sys, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET

LOCALES = [("ja", "JP", "JP:ja"), ("en-US", "US", "US:en")]
# Outlets that are personal or user-posted: they count, but not as "solid" coverage.
BLOG_LIKE = re.compile(r"note\.com|medium|substack|qiita|zenn|hatena|ameblo|livedoor|blogspot|wordpress|youtube|reddit|x\.com|twitter|threads|facebook|linkedin|hacker news|ycombinator|個人|ブログ|blog", re.I)
STOP = set("the a an and or of to in on for with by from at is are was were be as its it this that new how why what launches launch announces unveils".split())
UA = "Mozilla/5.0 (news-watch corroborate; personal use)"


def tokens(text):
    """Word tokens for Latin text, character bigrams for Japanese/Chinese/Korean."""
    text = re.sub(r"\s+-\s+[^-]+$", "", text or "").lower()  # drop " - Outlet" suffix
    words = {w for w in re.findall(r"[a-z0-9][a-z0-9.+#-]*", text) if w not in STOP and len(w) > 1}
    cjk = re.sub(r"[^぀-ヿ㐀-鿿가-힯]", " ", text)
    grams = {c[i:i + 2] for c in cjk.split() for i in range(len(c) - 1)}
    return words | grams


def similar(a, b):
    ta, tb = tokens(a), tokens(b)
    return len(ta & tb) / max(1, min(len(ta), len(tb))) if ta and tb else 0.0


def query_for(title):
    """A short search query: the most distinctive words of the headline."""
    t = re.sub(r"\s+-\s+[^-]+$", "", title)
    t = re.sub(r"[【】\[\]「」『』（）()\"“”!?！？:：|｜、・,]", " ", t)
    words = [w for w in t.split() if w.lower() not in STOP]
    return " ".join(words[:8]) if len(words) > 1 else t[:40]


def search(q, hl, gl, ceid):
    url = "https://news.google.com/rss/search?" + urllib.parse.urlencode({"q": f"{q} when:7d", "hl": hl, "gl": gl, "ceid": ceid})
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=20) as r:
        root = ET.fromstring(r.read())
    for it in root.iter("item"):
        src = it.find("source")
        yield {"outlet": (src.text if src is not None else "").strip(), "title": it.findtext("title", ""),
               "url": it.findtext("link", ""), "date": it.findtext("pubDate", "")}


def check(c, threshold):
    seen, matches = set(), []
    own = (c.get("source") or "").strip().lower()
    for hl, gl, ceid in LOCALES:
        try:
            for m in search(query_for(c["title"]), hl, gl, ceid):
                key = m["outlet"].lower()
                if not key or key in seen or similar(c["title"], m["title"]) < threshold:
                    continue
                seen.add(key)
                matches.append(m)
        except Exception as e:  # one failed search should not stop the run
            print(f"warn: {c['title'][:50]}: {e}", file=sys.stderr)
        time.sleep(1)
    outlets = {m["outlet"] for m in matches} | ({c["source"]} if c.get("source") else set())
    solid = [o for o in outlets if not BLOG_LIKE.search(o)]
    own_blog = bool(own and BLOG_LIKE.search(own))
    score = len(solid) * 2 + (len(outlets) - len(solid)) - (1 if own_blog else 0)
    return {**c, "outlets": len(outlets), "solid": len(solid), "keep": len(outlets) >= 3 and len(solid) >= 2,
            "score": score, "matches": matches[:8]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file", nargs="?", help="JSON list of candidates")
    ap.add_argument("--title", action="append", default=[])
    ap.add_argument("--threshold", type=float, default=0.35, help="headline similarity needed to count as the same story")
    a = ap.parse_args()
    cands = json.load(open(a.file)) if a.file else []
    cands += [{"title": t} for t in a.title]
    out = sorted((check(c, a.threshold) for c in cands), key=lambda r: -r["score"])
    json.dump(out, sys.stdout, ensure_ascii=False, indent=1)
    print()


if __name__ == "__main__":
    main()
