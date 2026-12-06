# News Watch: deeper, better-sourced stories (added 2026-11-28)

Replaces "top 5 per day, Japanese one-liners". Applies to the subject pages
(3D printing & materials, AI × design engineering, Generative AI dev), not the weekly roundup.

1. Run `python3 news-watch/fetch_news.py --hours 36`. For each subject, pick up to **10 candidate stories**
   (skip near-duplicates of each other; keep the one from the most official source).
2. Write the candidates to a JSON file (`[{"title","url","source"}]`) and run
   `python3 news-watch/corroborate.py <file>`. It searches Google News (free, no key) for the same story
   in Japanese and English over the last 7 days and returns `outlets`, `solid` (outlets that are not
   blogs/SNS) and `keep`.
3. Keep only stories with `keep: true` (at least 3 outlets, at least 2 of them solid). Order by `score`.
   Post the top **3** per subject. If none pass, post the single best one with at least 2 outlets;
   if none has 2, post nothing new for that subject today.
4. For each kept story, open 2–3 of the matching articles and write a **short article in Japanese**
   (2–3 sentences, about 120–220 characters; changed from 3–5 on 2026-12-06 to match Shuhei's 2–3 sentence rule): what happened, who is involved, the key numbers or
   specs, and why it matters for makers / designers / developers. Use only facts the sources agree on.
5. Bullet format (the website and the SNS posts read it):
   `**Original headline, unchanged** — 日本語の短い記事。 · 📰 N · [Source name](url)`
   N = `outlets`. The single link is the most reliable original article (maker's own announcement or
   the most established outlet), not a blog.
6. Skip any story whose link or headline is already on that subject page in the last 7 days (the cloud run keeps no state file; the Notion page is the memory).
