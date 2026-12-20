"""Background music for Behind the Headlines, made from scratch (no samples, nobody else's recordings).

v2 (Dec 2026), following the Notion playbook "Narration in tempo with background music":
- one steady tempo (96 BPM, so 1 beat = 0.625 s and 1 bar = 2.5 s; raised from 80 on 2026-12-20 because
  Shuhei found it too sleepy); voice.py starts every line on a beat
  and every scene on beat 1 or 3, so the narration sits in the music's pulse
- the music gets moments "in the clear": a bar alone before the first word, a short gap between
  scenes, and the end card. A small signature tune (four soft bell notes) plays only in those gaps,
  never under a voice
- each scene gets its own colour (chord loop + one texture: soft marimba arpeggio, warm pad or
  electric-piano chords), so consecutive scenes don't sound the same
- the piece ends on a closing chord ("button") instead of fading out mid-phrase
- a light, bouncy groove: kick on 1 and 3 with a soft pickup, a wooden "tok" on 2 and 4, a walking
  bass in eighths and short off-beat chord stabs, mostly major chords
- it stays out of the way: no hi-hats or noise, everything above ~2.5 kHz rolled off and the
  1-4 kHz speech band dipped, about 20 dB under the voice while someone speaks (voice.py sets the level)

Used by voice.py: music_track(total_seconds, timings, scene_kinds, sr)
"""
import math
import numpy as np

BPM = 96
BEAT = 60 / BPM
BAR = 4 * BEAT

# Chord loops (MIDI note numbers, 4 bars each) in F major / D minor, soft jazz voicings.
LOOPS = {
    "warm":    [[53, 57, 60, 64, 67], [48, 52, 55, 62, 64], [50, 53, 57, 60, 64], [46, 50, 53, 57, 62]],  # Fmaj9 Cadd9 Dm9 Bbmaj7
    "curious": [[50, 53, 57, 60, 64], [55, 59, 62, 65, 69], [48, 52, 55, 59, 62], [53, 57, 60, 64, 67]],  # Dm9 G13 Cmaj9 Fmaj9
    "open":    [[46, 50, 53, 57, 60], [48, 52, 55, 58, 62], [53, 57, 60, 64, 67], [50, 53, 57, 60, 65]],  # Bbmaj7 C9 Fmaj9 Dm11
    "lift":    [[46, 50, 53, 57, 62], [48, 52, 55, 60, 64], [53, 57, 60, 64, 67], [53, 57, 60, 63, 67]],  # Bbmaj7 C Fmaj9 F7
    "home":    [[53, 57, 60, 64, 67], [46, 50, 53, 57, 62], [48, 52, 55, 58, 62], [53, 57, 60, 64, 69]],  # Fmaj9 Bbmaj9 C9 Fmaj13
}
# The opening and closing always sound the same (the show's identity); the scenes in between rotate.
FIXED = {"headline": ("lift", "keys", True), "title": ("warm", "keys", False), "end": ("home", "keys", True)}
ROTATION = [("lift", "pluck", True), ("warm", "pad", True), ("open", "keys", True), ("curious", "pluck", True)]
MOTIF = [(0.0, 69), (0.5, 72), (1.0, 77), (2.5, 76)]   # beat offset, MIDI note: A4 C5 F5 E5


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def _t(dur, sr):
    return np.arange(int(dur * sr)) / sr


def epiano(f, dur, sr, vel=1.0):
    """Soft Rhodes-like note: a sine with a little FM 'tine' that fades quickly."""
    t = _t(dur, sr)
    env = np.exp(-t / 1.6) * np.clip(t / 0.008, 0, 1)
    tine = 1.6 * np.exp(-t / 0.25)
    x = np.sin(2 * math.pi * f * t + tine * np.sin(2 * math.pi * f * t))
    x += 0.25 * np.sin(2 * math.pi * 2 * f * t) * np.exp(-t / 0.6)
    return vel * env * x


def marimba(f, dur, sr, vel=1.0):
    """Wooden mallet: fundamental plus the 4th partial, both decaying fast."""
    t = _t(dur, sr)
    att = np.clip(t / 0.003, 0, 1)
    x = np.sin(2 * math.pi * f * t) * np.exp(-t / 0.42) + 0.22 * np.sin(2 * math.pi * 4 * f * t) * np.exp(-t / 0.06)
    return vel * att * x


def pad(f, dur, sr, vel=1.0):
    """Warm pad: three slightly detuned sines with a slow swell and release."""
    t = _t(dur, sr)
    env = np.clip(t / 0.9, 0, 1) * np.clip((dur - t) / 0.8, 0, 1)
    x = sum(np.sin(2 * math.pi * f * d * t + p) for d, p in ((1, 0), (1.003, 1.3), (0.997, 2.1))) / 3
    return vel * env * x


def bell(f, dur, sr, vel=1.0):
    """Soft bell for the signature tune: sine plus an inharmonic partial."""
    t = _t(dur, sr)
    att = np.clip(t / 0.004, 0, 1)
    x = np.sin(2 * math.pi * f * t) * np.exp(-t / 1.1) + 0.3 * np.sin(2 * math.pi * 2.76 * f * t) * np.exp(-t / 0.3)
    return vel * att * x


def bass(f, dur, sr):
    t = _t(dur, sr)
    env = np.clip(t / 0.03, 0, 1) * np.exp(-t / 1.2)
    return env * (np.sin(2 * math.pi * f * t) + 0.15 * np.sin(2 * math.pi * 2 * f * t))


def tok(sr):
    """Soft wooden 'tok' (two short tonal partials, no noise), for beats 2 and 4."""
    t = _t(0.12, sr)
    x = np.sin(2 * math.pi * 820 * t) * np.exp(-t / 0.025) + 0.5 * np.sin(2 * math.pi * 1250 * t) * np.exp(-t / 0.015)
    return x * np.clip(t / 0.001, 0, 1)


def kick(sr):
    t = _t(0.35, sr)
    f = 48 + 70 * np.exp(-t / 0.03)
    return np.sin(2 * math.pi * np.cumsum(f) / sr) * np.exp(-t / 0.12)


def add(buf, x, at, sr):
    i = int(at * sr)
    if i < 0 or i >= len(buf):
        return
    n = min(len(x), len(buf) - i)
    buf[i:i + n] += x[:n]


def spectral_shape(x, sr):
    """Roll off above 2.5 kHz and dip the 1-4 kHz speech band, so voices stay clear."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / sr)
    lp = 1 / np.sqrt(1 + (f / 2500) ** 4)
    dip = 1 - 0.4 * np.exp(-((np.log2(np.maximum(f, 1) / 2000)) ** 2) / 0.8)
    hp = 1 / np.sqrt(1 + (40 / np.maximum(f, 1)) ** 4)   # remove rumble under 40 Hz
    return np.fft.irfft(X * lp * dip * hp, n=len(x))


def reverb(x, sr, seconds=1.8, mix=0.25):
    rng = np.random.default_rng(7)
    t = _t(seconds, sr)
    ir = rng.standard_normal(len(t)) * np.exp(-t / (seconds / 5))
    ir[0] = 0
    n = len(x) + len(ir)
    wet = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(ir, n), n)[:len(x)]
    wet *= np.abs(x).max() / (np.abs(wet).max() + 1e-9)
    return (1 - mix) * x + mix * wet


def speech_mask(total, timings, sr):
    n = int(total * sr)
    m = np.zeros(n, np.float32)
    for s in timings["scenes"]:
        for l in s["lines"]:
            m[int(l["start"] * sr):int(l["end"] * sr)] = 1
    return m


def duck_curve(mask, sr, depth_db=-6, attack=0.15, release=0.5):
    """1.0 in pauses, lower while a line is being spoken; smooth in and out."""
    step = sr // 100
    ctrl = mask[::step]
    out = np.zeros_like(ctrl)
    g = 0.0
    for i, v in enumerate(ctrl):
        k = 1 / (attack * 100) if v > g else 1 / (release * 100)
        g += (v - g) * min(1, k)
        out[i] = g
    curve = np.interp(np.arange(len(mask)), np.arange(len(out)) * step, out)
    return 10 ** (depth_db * curve / 20)


def scene_style(kinds):
    styles, r = [], 0
    for k in kinds:
        if k in FIXED:
            styles.append(FIXED[k])
        else:
            styles.append(ROTATION[r % len(ROTATION)])
            r += 1
    return styles


def music_track(total, timings, scene_kinds, sr, clear_rms=None):
    """clear_rms: the RMS the music should have where nobody speaks (voice.py sets it relative to the voice).
    While someone speaks it is 6 dB lower still."""
    n = int(total * sr)
    keys, plk, pads, low, drums, bells = (np.zeros(n) for _ in range(6))
    mask = speech_mask(total, timings, sr)
    k = kick(sr)
    tk = tok(sr)
    rng = np.random.default_rng(3)
    scenes = timings["scenes"]
    styles = scene_style(scene_kinds)
    last_line_end = scenes[-1]["lines"][-1]["end"] if scenes[-1]["lines"] else total - BAR
    button = math.ceil((last_line_end + 0.2) / BAR) * BAR          # the closing chord lands on a bar
    for si, s in enumerate(scenes):
        loop_name, texture, drums_on = styles[si]
        loop = LOOPS[loop_name]
        # a section starts on the bar where its first line starts (voice.py puts that line on beat 1 or 3);
        # the first section starts at 0 so the music plays one bar alone before the first word
        start = 0.0 if si == 0 else (s["lines"][0]["start"] if s["lines"] else s["start"])
        start = math.floor(start / BAR + 1e-6) * BAR
        nxt = scenes[si + 1] if si + 1 < len(scenes) else None
        end = (math.floor(nxt["lines"][0]["start"] / BAR + 1e-6) * BAR) if nxt and nxt["lines"] else button
        t, bar = start, 0
        while t < end - 1e-6:
            chord = loop[bar % 4]
            if texture == "keys":
                for j, m in enumerate(chord):
                    add(keys, epiano(hz(m), 3.0, sr, 0.22), t + j * 0.012 + rng.uniform(0, 0.006), sr)
                for m in chord[2:]:
                    add(keys, epiano(hz(m), 2.0, sr, 0.10), t + 2.5 * BEAT + rng.uniform(0, 0.01), sr)
            elif texture == "pluck":
                tones = sorted(set(m if m >= 57 else m + 12 for m in chord))
                for e, idx in enumerate([0, 2, 1, 3, 2, 4, 3, 1]):
                    m = tones[idx % len(tones)]
                    add(plk, marimba(hz(m), 1.2, sr, 0.16 if e % 2 == 0 else 0.11), t + e * BEAT / 2 + rng.uniform(0, 0.008), sr)
                for m in chord[1:4]:
                    add(pads, pad(hz(m), BAR + 0.4, sr, 0.05), t, sr)
            else:  # pad
                for m in chord:
                    add(pads, pad(hz(m), BAR + 0.6, sr, 0.09), t, sr)
                add(keys, epiano(hz(chord[-1] + 12), 2.0, sr, 0.07), t + 2 * BEAT, sr)
            # walking bass in eighths: root, octave, fifth, root ... (bouncier than whole notes)
            r = chord[0] - 12
            for e, (off, iv, v) in enumerate([(0, 0, .55), (1, 12, .3), (1.5, 7, .35), (2, 0, .5), (3, 12, .3), (3.5, 7, .35)]):
                add(low, v * bass(hz(r + iv), BEAT * .9, sr), t + off * BEAT, sr)
            if texture != "pad":   # short off-beat chord stabs
                for off in (1.5, 3.5):
                    for m in chord[2:]:
                        add(keys, epiano(hz(m + 12), 0.5, sr, 0.05), t + off * BEAT, sr)
            if drums_on:
                for beat, v in ((0, .34), (2, .34), (2.5, .16)):
                    add(drums, v * k, t + beat * BEAT, sr)
                for beat in (1, 3):
                    add(drums, 0.09 * tk, t + beat * BEAT, sr)
            t += BAR
            bar += 1
    # closing chord ("button"), let it ring out
    for j, m in enumerate(LOOPS["home"][0] + [72]):
        add(keys, epiano(hz(m), 4.0, sr, 0.24), button + j * 0.03, sr)
    add(low, 0.6 * bass(hz(41), 3.0, sr), button, sr)
    # the signature tune: only where nobody is speaking (intro, gaps between scenes, end card)
    def motif_at(t0, vel=0.2):
        if t0 < 0 or t0 + 2.5 * BEAT + 0.6 > total:
            return
        a, b = int(t0 * sr), int((t0 + 2.5 * BEAT + 0.6) * sr)
        if mask[a:b].any():
            return
        for off, m in MOTIF:
            add(bells, bell(hz(m), 1.8, sr, vel), t0 + off * BEAT, sr)
    motif_at(0.0 + BEAT * 0)            # intro bar
    for si in range(1, len(scenes)):
        prev_end = scenes[si - 1]["lines"][-1]["end"] if scenes[si - 1]["lines"] else None
        first = scenes[si]["lines"][0]["start"] if scenes[si]["lines"] else None
        if prev_end is not None and first is not None:
            t0 = math.ceil((prev_end + 0.1) / (BEAT / 2)) * (BEAT / 2)
            motif_at(t0, 0.16)
    motif_at(button + BAR, 0.14)        # an echo over the end card
    mix = reverb(keys + plk + 0.8 * bells, sr) + reverb(pads, sr, 2.6, 0.35) + low + drums
    mix = spectral_shape(mix, sr)
    duck = duck_curve(mask, sr)
    # gentle fade at the very start, and a long one only after the closing chord has rung
    f = int(0.4 * sr)
    mix[:f] *= np.linspace(0, 1, f)
    fe = int(max(1.0, total - button - 0.5) * sr)
    mix[-fe:] *= np.linspace(1, 0, fe) ** 1.5
    clear = mask < 0.5
    rms = np.sqrt(np.mean(mix[clear] ** 2)) + 1e-9 if clear.any() else np.sqrt(np.mean(mix ** 2)) + 1e-9
    mix *= (clear_rms if clear_rms else 10 ** (-30 / 20)) / rms
    mix *= duck
    return mix.astype(np.float32)
