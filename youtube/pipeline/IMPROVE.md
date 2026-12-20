# Weekly improvement loop (for Claude, every weekly run)

Based on "How self-improving agents work": an agent does the work, sees where it fell short,
proposes **one** change, and an **eval** decides whether the change stays. Four things can change;
the eval is the ceiling, and the agent that made a change never grades it alone.

| Layer | What it is here | Where it lives |
| --- | --- | --- |
| Memory | what we learned: Shuhei's feedback, numbers from YouTube Studio, past fixes | `LESSONS.md` |
| Skills | how we write and review an episode | `SCRIPTING.md`, `REVIEW.md`, this file |
| Code | the pipeline: voice, music, studio, slides, edit | `pipeline/*.py`, `*.js`, `*.html` |
| Model | not changed: we use Claude and Kokoro as they are | – |

## The loop, once a week

1. **Collect signals** (before writing the new episode)
   - Shuhei's comments on last week's video in the project thread.
   - YouTube Studio numbers for the last episode, if Shuhei shares them (views, average view
     duration, % from suggested videos). Later, read them via the API once uploads are set up.
   - `out/eval.json` of last week's episode.
2. **Write lessons**: add a dated entry to `LESSONS.md`: what happened, what it suggests.
3. **Propose one change**: pick the single most useful change for one layer (memory, skills or
   code). Small and testable. Write it in LESSONS.md as "Change" with the check that should improve.
4. **Make the episode** as usual (SCRIPTING.md → REVIEW.md → voice.py → show.py → show.js).
5. **Eval**
   - Run `python3 pipeline/eval.py episodes/<new> episodes/<last>`: no check may get worse,
     and the targeted check should improve.
   - The REVIEW.md pass is done as a separate pass with fresh eyes (a different session or at
     least a full re-read after the work), not by "looking back over my own edits".
   - Shuhei watches the result. His OK is the final gate.
6. **Keep or revert**: if the eval or Shuhei says it's worse, revert the change and note why
   in LESSONS.md. If it's better, keep it and note the numbers.

Rules: one change per week (so we know what caused what), never weaken a check in `eval.py`
to make a change pass, and never upload Public automatically.
