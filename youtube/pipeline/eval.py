"""Automatic quality check for a rendered episode: the "eval" in the weekly improvement loop (IMPROVE.md).

Usage: python3 pipeline/eval.py episodes/ep004-website-down [episodes/ep003-resin-printing]
Reads <ep>/episode.json and <ep>/out/ (timings.json, show.json, voice.wav, music.wav, show.mp4 if present).
Writes <ep>/out/eval.json and prints a table. With a second episode, prints the change against it.

Every check is a measurement, so a change can be judged by numbers and not by the same agent
that made it. The targets come from the Notion playbook "Narration in tempo with background music"
and from SCRIPTING.md / REVIEW.md.
"""
import json, math, re, subprocess, sys
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from music import BEAT, BAR

# name: (low, high, unit, why)
TARGETS = {
    "length_min":        (3.0, 5.0, "min", "series format: 3-5 minutes"),
    "words":             (500, 700, "words", "SCRIPTING.md: 500-650 words (a little slack)"),
    "speech_wpm":        (135, 175, "wpm", "about 150 words per minute reads well on YouTube"),
    "line_words_max":    (0, 30, "words", "SCRIPTING.md: lines under ~25 words"),
    "ja_chars_max":      (0, 60, "chars", "REVIEW.md: Japanese subtitles up to 60 characters"),
    "lines_on_grid_pct": (95, 100, "%", "every line starts on the half-beat grid"),
    "scenes_on_beat_pct": (95, 100, "%", "every scene starts on beat 1 or 3"),
    "music_under_voice_db": (17, 25, "dB", "music 18-24 dB under the voice while someone speaks"),
    "first_studio_s":    (0, 15, "s", "an anchor appears in the first 15 seconds"),
    "longest_shot_s":    (0, 22, "s", "no single picture held too long"),
    "studio_share_pct":  (30, 60, "%", "balance of anchors and slides"),
    "loudness_lufs":     (-15.0, -13.0, "LUFS", "about -14 LUFS integrated for YouTube"),
    "true_peak_db":      (-9.0, -1.0, "dBTP", "true peak below -1 dBTP"),
}


def db(x):
    return 20 * math.log10(float(np.sqrt(np.mean(np.square(x)))) + 1e-12)


def on_grid(t, step, tol=0.02):
    r = (t / step) % 1
    return min(r, 1 - r) * step <= tol


def loudness(mp4):
    if not mp4.exists():
        return None, None
    out = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(mp4), "-af", "ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", out)
    p = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", out)
    return (float(i[-1]) if i else None), (float(p[-1]) if p else None)


def measure(ep_dir):
    ep_dir = Path(ep_dir)
    out = ep_dir / "out"
    ep = json.loads((ep_dir / "episode.json").read_text())
    tm = json.loads((out / "timings.json").read_text())
    lines = [(l, tl) for sc, st in zip(ep["scenes"], tm["scenes"]) for l, tl in zip(sc["lines"], st["lines"])]
    words = sum(len(l["en"].split()) for l, _ in lines)
    spoken = sum(tl["end"] - tl["start"] for _, tl in lines)
    starts = [tl["start"] for _, tl in lines]
    scene_starts = [st["lines"][0]["start"] for st in tm["scenes"] if st["lines"]]
    m = {
        "length_min": tm["total"] / 60,
        "words": words,
        "speech_wpm": words / (spoken / 60) if spoken else 0,
        "line_words_max": max(len(l["en"].split()) for l, _ in lines),
        "ja_chars_max": max(len(l.get("ja", "")) for l, _ in lines),
        "lines_on_grid_pct": 100 * sum(on_grid(t, BEAT / 2) for t in starts) / len(starts),
        "scenes_on_beat_pct": 100 * sum(on_grid(t, BAR / 2) for t in scene_starts) / len(scene_starts),
    }
    v, sr = sf.read(out / "voice.wav")
    mu, _ = sf.read(out / "music.wav")
    n = min(len(v), len(mu))
    mask = np.zeros(n, bool)
    for _, tl in lines:
        mask[int(tl["start"] * sr):int(tl["end"] * sr)] = True
    m["music_under_voice_db"] = db(v[:n][mask]) - db(mu[:n][mask])
    show = out / "show.json"
    if show.exists():
        sh = json.loads(show.read_text())["shots"]
        studio = [s for s in sh if s["src"] == "studio" and s["shot"] not in ("promo", "sting")]
        m["first_studio_s"] = min((s["a"] for s in studio), default=99)
        m["longest_shot_s"] = max(s["b"] - s["a"] for s in sh[:-1])
        m["studio_share_pct"] = 100 * sum(s["b"] - s["a"] for s in studio) / tm["total"]
    lufs, peak = loudness(out / "show.mp4")
    if lufs is not None:
        m["loudness_lufs"], m["true_peak_db"] = lufs, peak
    return m


def score(m):
    rows, passed = [], 0
    for k, (lo, hi, unit, why) in TARGETS.items():
        if k not in m:
            continue
        ok = lo <= m[k] <= hi
        passed += ok
        rows.append({"check": k, "value": round(m[k], 2), "target": f"{lo}-{hi} {unit}", "ok": ok, "why": why})
    return rows, passed


def main(ep_dir, base_dir=None):
    m = measure(ep_dir)
    rows, passed = score(m)
    base = None
    if base_dir and (Path(base_dir) / "out" / "timings.json").exists():
        base = measure(base_dir)
    print(f"{'check':22} {'value':>9}  {'target':16} ok   {'vs base' if base else ''}")
    for r in rows:
        d = ""
        if base and r["check"] in base:
            d = f"{r['value'] - base[r['check']]:+.2f}"
        print(f"{r['check']:22} {r['value']:>9}  {r['target']:16} {'yes' if r['ok'] else 'NO ':3}  {d}")
    print(f"passed {passed}/{len(rows)}")
    res = {"passed": passed, "total": len(rows), "checks": rows}
    (Path(ep_dir) / "out" / "eval.json").write_text(json.dumps(res, indent=1))
    return res


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
