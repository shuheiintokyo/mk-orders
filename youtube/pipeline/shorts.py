"""9:16 Shorts cut of an episode (ep004+), in the layout of the TikTok explainer reference:
a fixed title band on top, the 16:9 episode in the middle, big subtitles below.

Usage: python3 pipeline/shorts.py episodes/ep004-website-down [scenes=0,2]
Needs out/show.mp4, out/timings.json, out/ja.srt, out/en.srt (after show.js).
Writes out/short.mp4 (1080x1920, under 60 s) and out/short-cover.png.
Default scenes: the hook (0) + the first explainer (2); the title scene is skipped.
"""
import json, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

ep_dir = sys.argv[1]
picks = [int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else '0,2').split(',')]
out = os.path.join(ep_dir, 'out')
ep = json.load(open(os.path.join(ep_dir, 'episode.json')))
tm = json.load(open(os.path.join(out, 'timings.json')))
FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts')
W, H, NAVY, RED = 1080, 1920, (20, 33, 61), (215, 38, 61)
VID_Y = 600                      # 16:9 video sits at y 600..1208
SUB_Y = 1290                     # subtitles band

# segments in source time
segs = [(max(0, tm['scenes'][i]['start'] - 0.1), tm['scenes'][i]['end'] + 0.25) for i in picks]
total = sum(b - a for a, b in segs)
if total > 59.5:
    raise SystemExit(f'too long for a Short: {total:.1f}s (pick fewer scenes)')

def font(w, size): return ImageFont.truetype(os.path.join(FONTS, {'r': 'r.ttf', 'b': 'b.ttf', 'k': 'k.ttf'}[w]), size)

def wrap(d, text, f, maxw):
    """Wrap by words (English) or characters (Japanese)."""
    units = text.split(' ') if ' ' in text else list(text)
    sep = ' ' if ' ' in text else ''
    lines, cur = [], ''
    for u in units:
        t = (cur + sep + u) if cur else u
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = u
    return lines + [cur]

def frame_png(path):
    """Static layer: navy canvas, title band, footer. The video and subtitles go on top."""
    im = Image.new('RGB', (W, H), NAVY); d = ImageDraw.Draw(im)
    d.rounded_rectangle((60, 110, 132, 182), 18, fill=RED)
    d.text((96, 146), 'MK', font=font('k', 32), fill='white', anchor='mm')
    d.text((152, 146), f"{ep['series'].upper()} · #{ep['number']}", font=font('b', 34), fill=(200, 206, 220), anchor='lm')
    y = 225
    for ln in wrap(d, ep['title'], font('k', 66), W - 120):
        d.text((60, y), ln, font=font('k', 66), fill='white'); y += 84
    y += 8
    for ln in wrap(d, ep['title_ja'], font('b', 40), W - 120):
        d.text((60, y), ln, font=font('b', 40), fill=(200, 206, 220)); y += 56
    d.rectangle((60, VID_Y - 28, 180, VID_Y - 20), fill=RED)
    d.text((W // 2, H - 150), 'Full episode on YouTube · @mkproductionlab', font=font('b', 34), fill=(200, 206, 220), anchor='mm')
    d.text((W // 2, H - 98), '本編はチャンネルで公開中 · 音声は合成音声です', font=font('r', 28), fill=(150, 158, 178), anchor='mm')
    im.save(path)
    return im

def srt(path):
    cues = []
    for blk in open(path, encoding='utf-8').read().strip().split('\n\n'):
        ls = blk.strip().split('\n')
        if len(ls) < 3: continue
        a, b = [sum(float(x) * m for x, m in zip(re.split('[:,]', s.strip())[:3], (3600, 60, 1))) + int(s.strip()[-3:]) / 1000
                for s in ls[1].split('-->')]
        cues.append((a, b, ' '.join(ls[2:])))
    return cues

def remap(cues):
    """Source times -> Short timeline, dropping cues outside the picked segments."""
    res, off = [], 0.0
    for a0, b0 in segs:
        for a, b, t in cues:
            if b > a0 and a < b0: res.append((max(a, a0) - a0 + off, min(b, b0) - a0 + off, t))
        off += b0 - a0
    return res

def ts(x): h, r = divmod(x, 3600); m, s = divmod(r, 60); return f'{int(h)}:{int(m):02d}:{s:05.2f}'

def ass(path):
    ja, en = remap(srt(os.path.join(out, 'ja.srt'))), remap(srt(os.path.join(out, 'en.srt')))
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: JA,Noto Sans JP Black,62,&H00FFFFFF,&H00FFFFFF,&H003D2114,&H00000000,0,0,0,0,100,100,0,0,1,0,0,8,70,70,{SUB_Y},1
Style: EN,Noto Sans JP,38,&H00DCCEC8,&H00FFFFFF,&H003D2114,&H00000000,0,0,0,0,100,100,0,0,1,0,0,8,80,80,{SUB_Y + 250},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    d, fj = ImageDraw.Draw(Image.new('RGB', (8, 8))), font('k', 62)
    ja_wrapped = lambda t: r'\N'.join(wrap(d, t, fj, W - 160))   # libass won't break Japanese by itself
    ev = [f'Dialogue: 0,{ts(a)},{ts(b)},JA,,0,0,0,,{ja_wrapped(t)}' for a, b, t in ja]
    ev += [f'Dialogue: 0,{ts(a)},{ts(b)},EN,,0,0,0,,{t}' for a, b, t in en]
    open(path, 'w', encoding='utf-8').write(head + '\n'.join(ev) + '\n')

bg = os.path.join(out, 'short-frame.png'); cover = frame_png(bg)
sub = os.path.join(out, 'short.ass'); ass(sub)

# cut + join the picked scenes (video and audio), then lay them on the frame
parts = ''.join(f'[0:v]trim={a:.3f}:{b:.3f},setpts=PTS-STARTPTS[v{i}];[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS[a{i}];'
                for i, (a, b) in enumerate(segs))
join = ''.join(f'[v{i}][a{i}]' for i in range(len(segs))) + f'concat=n={len(segs)}:v=1:a=1[vc][ac];'
fc = (parts + join + f'[vc]scale={W}:-2,fade=t=out:st={total - 0.6:.2f}:d=0.6[vs];[1:v][vs]overlay=0:{VID_Y}[base];'
      f"[base]ass={sub}:fontsdir={FONTS}[vo];[ac]afade=t=out:st={total - 0.6:.2f}:d=0.6[ao]")
dst = os.path.join(out, 'short.mp4')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(out, 'show.mp4'), '-loop', '1', '-i', bg,
                '-filter_complex', fc, '-map', '[vo]', '-map', '[ao]', '-t', f'{total:.3f}', '-r', '30',
                '-c:v', 'libx264', '-preset', 'slow', '-crf', '22', '-tune', 'animation', '-pix_fmt', 'yuv420p',
                '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', dst], check=True)
print(f'done: {dst} ({total:.1f}s, scenes {picks})')
