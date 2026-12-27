# Writing an episode (for Claude)

## Pick the topic
- Read the last 7 days of the News Watch subject pages in Notion
  (Generative AI dev, AI × design engineering, 3D printing & materials, Weekly roundups).
- Choose a story that (a) several outlets covered, (b) teaches an idea that will
  still be true in a year, and (c) fits one of the five pillars:
  Code & AI tools · Servers & networks · Platforms & services · Generative AI in practice · Design & real printing.
- Skip stock prices, funding, gossip, health/legal/financial advice.
- Don't repeat last week's pillar.

## Structure (10 scenes, 500–650 words, 3–5 min)
1. `headline` — the news + the puzzle (Mia states it, Ken reacts, ends on a question)
2. `title` — "Welcome to Behind the Headlines…" one line
3. background / the problem
4. one analogy, drawn (`analogy` or `matrix`)
5. how it works (`flow`, max 4 nodes + 3 items)
6. back to the news: answer the puzzle (`switches` or `cards`)
7. for makers: design, printing, small shop ("could", unless it exists)
8. what's next: 2–3 things to watch (`cards`, numbered)
9. recap: 3 takeaways (`cards`, numbered)
10. `end` — next episode teaser

## Lines
- Mia (A) explains; Ken (B) asks what a viewer would ask. Ken's question opens each section.
- One or two sentences per line, under ~25 words. Spoken English, contractions, no jargon
  without a plain explanation right after it.
- `ja` is a natural Japanese subtitle, not word-for-word. Max ~60 characters (2 rows).
- Hedge single-source news: "there was a report", "most likely".
- No reading out articles. Our own words only.

## On-screen text
- Heading in English + `heading_ja`. Short labels (1–4 words). Max 3 cards per screen.
- Only icons from `ICON` in template.html; add new icons by drawing simple SVG paths.

## Next-episode promise
- The `end` scene teases the next episode. The next weekly run must make that episode
  (check the previous episode's `end.next`), unless the facts changed; then say so in the hook.
- Done: ep004 "What happens when a website goes down" (teased in ep003; pillar Servers & networks).
- Done: ep005 "How a passkey replaces your password" (teased in ep004; pillar Platforms & services).
- Done: ep006 "How an AI image generator turns noise into a picture" (teased in ep005; pillar Generative AI in practice).
- Planned: ep007 "How a slicer turns a 3D model into printer moves" (teased in ep006; pillar Design & real printing).

## Explainer slide style (from ep002, approved by Shuhei 2026-11-29)
- Set `"theme": "explainer"` in episode.json: navy frame, one white panel, red is the only highlight colour.
- One idea per slide. Numbers arrive one beat at a time (`*_at` = line index in the scene).
- `badge`: `"model"` (simplified picture, 模式) or `"real"` (real figures, 実データ; add a source `note`).
- `caption` + `caption_ja`: a short human-scale line; wrap the key words in `*stars*` to make them red.
- New kinds: `demand` (day curve vs capacity, optional `smooth_at`), `meter` (block meters that fill, cap, reset), `bars` (range bars + red span arrow).
- `layers` (ep003): a part growing slice by slice, one slice measured with a red span, and a count (`stack_at`, `zoom_at`, `count_at`).
- `keys` (ep005): phone with the private key, site with the padlock, a challenge travels over, gets signed, and is checked (`parts_at`, `challenge_at`, `sign_at`, `verify_at`).
- `denoise` (ep006): a self-drawn picture appears from random static over N steps, with a step counter (`noise_at`, `steps_at`, `done_at`, `steps`).
- Voice speeds from ep006: Mia 0.90, Ken 0.93 (were 0.95 / 0.98; see LESSONS.md).
- Chart sign (ep003): with the explainer theme, the LED wall behind the desk shows the slide as it was at the cut, on two-shots only (close-ups looked washed out; show.js snapshots the slide panel).

## Shorts cut (ep004+)
- After show.js: `python3 pipeline/shorts.py episodes/<ep> [scenes=0,2]` writes `out/short.mp4` (1080x1920, under 60 s).
- Layout from the TikTok reference: fixed title band on top, the 16:9 episode in the middle, big Japanese
  subtitles (wrapped by width) with English under them, and a "full episode on the channel" footer.
- Default picks the hook and the first explainer scene and skips the title card; it refuses anything over 59.5 s.
