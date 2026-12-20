# Lessons (memory for the weekly improvement loop)

Newest first. Each entry: date, signal, lesson, change, result. See `pipeline/IMPROVE.md`.

## 2026-12-20: Shuhei's review of ep004 (anchors, stage, music)
- **Signal:** content good; the anchors looked strange (bell-shaped bodies, zigzag fringes, heavy eyes); hands on the desk looked broken; stage too dark; music too sleepy.
- **Lesson:** simple anime rules beat micro-detail (eye line below the middle of the head, one eye-width apart, clump hair with cast shadows); skip hands entirely; bright daytime-show sets (curved pastel bands, dot walls, light wood) suit the channel; 96 BPM with a walking bass is lively without fighting the voice.
- **Change:** anchors v4, bright studio v2, music v2 with beat-aligned narration (PR 16).
- **Result:** Shuhei: "this looks much better now". First eval of ep004 v4: 11/13 passed.

## Open candidates for next weeks (from eval.py on ep004)
- `speech_wpm` 176, target 135-175: voices slightly fast. Try speed 0.92 / 0.95 and see if it reads calmer.
- `loudness_lufs` -15.3, target about -14: the one-pass loudnorm lands low. Try two-pass loudnorm in show.js.
