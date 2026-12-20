# Behind the Headlines (ニュースの裏側): YouTube pipeline

Short explainer videos (3–5 min) for the MK Production Lab YouTube channel.
English narration (two synthetic voices), Japanese subtitles burned in, every
visual drawn by our own template. Policy, series rules and schedule live in Notion:
"MK Production YouTube: content policy, series and pipeline" (Documents database).

This folder is not part of the website. `.vercelignore` keeps it out of deploys.

## Make an episode

1. **Pick and script** (Claude): follow `pipeline/SCRIPTING.md`, write
   `episodes/epNNN-slug/episode.json` (copy ep001 as a starting point).
2. **Review** (Claude, separate pass): follow `pipeline/REVIEW.md`, fix the script,
   write notes into `review` in episode.json.
3. **Render** (any computer with Python 3, Node, ffmpeg):

   ```bash
   pip install kokoro-onnx soundfile numpy
   cd youtube && npm i --no-save playwright && npx playwright install chromium && cd ..   # one time
   # fonts are included: Noto Sans JP (SIL Open Font License) in pipeline/fonts
   cd youtube
   python3 pipeline/voice.py episodes/ep001-mcp     # voice, music, subtitles (~1 min)
   node pipeline/render.js episodes/ep001-mcp       # frames → MP4 (~10 min)
   ```

   The first run downloads the Kokoro voice model (~350 MB, Apache-2.0) into `.models/`.
   News-show format (studio with anchors + the same slides), used from episode 2 on:

   ```bash
   npm i --no-save --prefix . three@0.170.0        # one time, next to playwright
   python3 pipeline/show.py episodes/ep001-mcp     # decides studio shot vs slide for each line
   node pipeline/show.js episodes/ep001-mcp        # renders out/show.mp4 (~15 min in the cloud)
   ```

   `show.py` follows simple broadcast rules: headline promo, logo sting, an anchor on camera
   to open each segment, explanation as voice-over on the slide, short reactions back at the
   desk, closing wide shot with the next-episode card. `studio.html` draws the set and the
   two vector anchors; only their mouths follow the voice, every other move is a smooth curve.
   Anchors v4 (Dec 2026): simple modern anime faces (eyes below the middle of the head, tapered
   lash lines, hair built from clumps with a forehead shadow and a highlight band), natural sloped
   shoulders and arms, and forearms/hands on a second card lying on the desk so they sit at it.

   Music v2 (Dec 2026, `music.py`): 80 BPM. `voice.py` starts the first line after one bar of music,
   every line on the half-beat grid and every scene on beat 1 or 3. Each scene gets its own colour
   (marimba arpeggio, warm pad or e-piano), a four-note signature tune plays only in the gaps, the
   piece ends on a closing chord, and the music sits about 20 dB under the voice while someone speaks.
   Based on the Notion research "Narration in tempo with background music: a YouTube playbook".

4. **Outputs** in `episodes/<ep>/out/`: `video.mp4`, `thumbnail.png`, `en.srt`
   (upload as English captions), `ja.srt` (Japanese text, already in the picture).
5. **Check**: `python3 pipeline/eval.py episodes/<ep> episodes/<last ep>` (see `pipeline/IMPROVE.md` for the weekly improvement loop and `LESSONS.md`).
6. **Shuhei approves**, then uploads (description must name the sources and say
   "Voices are synthetic").

## Scene types (template.html)

`headline`, `title`, `matrix` (many-to-many → hub), `analogy` (plug and socket),
`flow` (nodes + 3 items), `switches` (allowed / not allowed), `cards` (2–3 cards,
optional numbers and footer), `end`. Elements appear when the line with the matching
`at` index starts, so the picture follows the voice. Icons are drawn in `ICON`.
