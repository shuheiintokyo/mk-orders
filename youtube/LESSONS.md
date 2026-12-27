# Lessons (memory for the weekly improvement loop)

Newest first. Each entry: date, signal, lesson, change, result. See `pipeline/IMPROVE.md`.

## 2026-12-27: ep006 (AI images from noise), speech pace
- **Signal:** no comments from Shuhei on ep005 in the thread and no new Studio numbers. ep005 eval: 11/13. `speech_wpm` 177 (target 135-175) and `studio_share_pct` 28.3 failed.
- **Change (memory/settings, episode.json):** voice speeds Mia 0.95 → 0.90, Ken 0.98 → 0.93. These are the new defaults for later episodes.
- **Check:** `speech_wpm` should drop under 175 with no other check getting worse.
- **Result (eval.py ep006 vs ep005):** `speech_wpm` 177.2 → 174.6 (pass). All 13/13 passed. `studio_share_pct` 31.6 also passed, because the slides were shorter this week, not because of a code change. The pace dropped less than the speed change, since narration is snapped to the music beat. If Shuhei finds it slow or flat, revert to 0.95 / 0.98. Keep for now.
- Also new for the content (not the weekly change): a `denoise` slide kind, where a picture comes out of random static over 20 steps.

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
- `speech_wpm` is now 174.6, just inside the target. If it creeps up, try less beat padding in voice.py rather than slowing the voices further.
- `studio_share_pct`: passed at 31.6 this week, but a long diagram slide can push it under 30 again. show.py could cut back to the desk inside a slide longer than about 18 s.
