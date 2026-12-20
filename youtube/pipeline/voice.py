"""Step 1 of the render: make the narration, a soft music bed and the subtitle files.

Voices come from Kokoro (open model, Apache-2.0 licence, runs free on your own
computer). Music is generated from scratch by music.py (calm, ducks under the voice).

Timing follows the music (Notion playbook "Narration in tempo with background music"):
the first line starts after one bar of music alone, every line starts on the half-beat grid,
every scene starts on beat 1 or 3, and the music sits about 20 dB under the voice while someone speaks.

Usage: python3 voice.py <episode folder>
Writes into <episode folder>/out/: voice.wav, music.wav, timings.json, ja.srt, en.srt
"""
import json, math, os, sys, urllib.request
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from music import music_track, BEAT, BAR

SR = 24000
GAP_LINE = 0.25    # minimum pause between two lines in the same scene (seconds), then up to the next half beat
GAP_SCENE = 0.6    # minimum pause when the scene changes, then up to the next strong beat (beat 1 or 3)
LEAD_IN = BAR      # one bar of music alone before the first line
TAIL_BARS = 2      # after the last line: the closing chord on the next bar, then it rings out
MUSIC_UNDER_DB = 14  # music level where nobody speaks, below the voice; it ducks 6 dB more under speech

MODEL_DIR = Path(__file__).resolve().parent.parent / ".models"
MODEL_FILES = {
    "kokoro-v1.0.onnx": "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx",
    "voices-v1.0.bin": "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin",
}


def get_models():
    MODEL_DIR.mkdir(exist_ok=True)
    for name, url in MODEL_FILES.items():
        p = MODEL_DIR / name
        if not p.exists():
            print("downloading", name, "(one time, ~350 MB total)")
            urllib.request.urlretrieve(url, p)
    from kokoro_onnx import Kokoro
    return Kokoro(str(MODEL_DIR / "kokoro-v1.0.onnx"), str(MODEL_DIR / "voices-v1.0.bin"))


def srt_time(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def main(ep_dir):
    ep_dir = Path(ep_dir)
    ep = json.loads((ep_dir / "episode.json").read_text())
    out = ep_dir / "out"
    out.mkdir(exist_ok=True)
    kokoro = get_models()

    audio = [np.zeros(int(round(LEAD_IN * SR)), np.float32)]
    t = LEAD_IN
    prev_end = 0.0
    scenes, ja, en, n = [], [], [], 0
    for si, scene in enumerate(ep["scenes"]):
        if si > 0:
            prev_end = t
            t = math.ceil((t + GAP_SCENE) / (BAR / 2) - 1e-6) * (BAR / 2)   # a new scene starts on beat 1 or 3
            audio.append(np.zeros(int(round(t * SR)) - sum(len(a) for a in audio), np.float32))
        s_start = (prev_end + t) / 2 if si > 0 else 0.0
        lines = []
        for li, line in enumerate(scene["lines"]):
            if li > 0:
                t = math.ceil((t + GAP_LINE) / (BEAT / 2) - 1e-6) * (BEAT / 2)   # lines start on the half-beat grid
                audio.append(np.zeros(int(round(t * SR)) - sum(len(a) for a in audio), np.float32))
            spk = ep["speakers"][line["sp"]]
            samples, sr = kokoro.create(line["en"], voice=spk["voice"], speed=spk.get("speed", 1.0), lang="en-us")
            assert sr == SR
            samples = samples.astype(np.float32)
            dur = len(samples) / SR
            audio.append(samples)
            lines.append({"start": round(t, 3), "end": round(t + dur, 3), "sp": line["sp"]})
            n += 1
            ja.append(f"{n}\n{srt_time(t)} --> {srt_time(t + dur)}\n{line['ja']}\n")
            en.append(f"{n}\n{srt_time(t)} --> {srt_time(t + dur)}\n{line['en']}\n")
            t += dur
            print(f"  scene {si+1} line {li+1}: {dur:.1f}s")
        scenes.append({"start": round(s_start, 3), "lines": lines})
    total = math.ceil((t + 0.2) / BAR) * BAR + TAIL_BARS * BAR
    audio.append(np.zeros(int(round(total * SR)) - sum(len(a) for a in audio), np.float32))
    for i, s in enumerate(scenes):
        s["end"] = scenes[i + 1]["start"] if i + 1 < len(scenes) else round(total, 3)

    voice = np.concatenate(audio)
    sf.write(out / "voice.wav", voice, SR)
    timings = {"total": round(total, 3), "scenes": scenes}
    spoken = np.concatenate([voice[int(l["start"] * SR):int(l["end"] * SR)] for s in scenes for l in s["lines"]])
    voice_rms = float(np.sqrt(np.mean(spoken ** 2)))
    music = music_track(len(voice) / SR, timings, [s["kind"] for s in ep["scenes"]], SR, clear_rms=voice_rms * 10 ** (-MUSIC_UNDER_DB / 20))
    sf.write(out / "music.wav", music, SR)
    (out / "timings.json").write_text(json.dumps(timings, indent=1))
    (out / "ja.srt").write_text("\n".join(ja), encoding="utf-8")
    (out / "en.srt").write_text("\n".join(en), encoding="utf-8")
    print(f"total {total:.1f}s ({total/60:.1f} min)")


if __name__ == "__main__":
    main(sys.argv[1])
