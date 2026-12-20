# Lessons (memory for the weekly improvement loop)

Newest first. Each entry: date, signal, lesson, change, result. See `pipeline/IMPROVE.md`.

## 2026-12-20: ep005 (passkeys), loudness
- **Signal:** eval.py on ep004 v4: `loudness_lufs` -15.3 against about -14. One-pass loudnorm can't add enough gain, because voice peaks are high compared with the average level (a true peak of -0.55 dB at -22.5 LUFS).
- **Change (code, show.js):** measure the mix, add gain with a soft limiter (limit 0.82, about -1.7 dB) to catch the peaks, measure again and correct once. loudnorm is gone from the final mix.
- **Check:** `loudness_lufs` gets closer to -14 and `true_peak_db` stays under -1.0.
- **Result (eval.py ep005 vs ep004):** loudness -15.3 → -14.8 LUFS (pass); true peak -1.3 dBTP (pass). A first try with a -1.7 dB ceiling gave a true peak of -0.4 after AAC, so the ceiling is now about -4 dBFS. 11/13 passed. Keep.
- **New open candidate:** `studio_share_pct` 28.3 (target 30-60): the long sign-in slide left less studio time. show.py could cut back to the desk once inside a slide longer than about 18 s.
- Also new for the episode content (not the weekly change): a `keys` slide kind that shows the passkey sign-in as a challenge the phone signs and the site checks.

## 2026-12-20: Shuhei's review of ep004 (anchors, stage, music)
- **Signal:** content good; the anchors looked strange (bell-shaped bodies, zigzag fringes, heavy eyes); hands on the desk looked broken; stage too dark; music too sleepy.
- **Lesson:** simple anime rules beat micro-detail (eye line below the middle of the head, one eye-width apart, clump hair with cast shadows); skip hands entirely; bright daytime-show sets (curved pastel bands, dot walls, light wood) suit the channel; 96 BPM with a walking bass is lively without fighting the voice.
- **Change:** anchors v4, bright studio v2, music v2 with beat-aligned narration (PR 16).
- **Result:** Shuhei: "this looks much better now". First eval of ep004 v4: 11/13 passed.

## Open candidates for next weeks (from eval.py on ep004)
- `speech_wpm` 176, target 135-175: voices slightly fast. Try speed 0.92 / 0.95 and see if it reads calmer.
