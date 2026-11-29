"""News-show edit: decide, line by line, whether the viewer sees the studio (anchors) or the explainer slide.
Usage: python3 pipeline/show.py episodes/ep001-mcp     (after voice.py)
Writes out/show.json, read by show.js and studio.html.

Broadcast rules we follow (see Notion "news-show style test"):
- Open with a headline promo read over bold graphics, then the logo sting.
- An anchor is on camera to set up each segment (the question that opens a scene).
- Detailed explanation runs as voice-over on a full-screen graphic (our slide), so the picture carries the idea.
- Short reactions cut back to the desk (two-shot), which keeps the conversation feel.
- Never cut to a shot shorter than ~1.5 s; cut just before the next voice starts.
- Close on the anchor, then a wide shot of the studio.
"""
import json, sys, os
import numpy as np, soundfile as sf

ep_dir = sys.argv[1]; out = os.path.join(ep_dir, 'out')
ep = json.load(open(os.path.join(ep_dir, 'episode.json')))
tm = json.load(open(os.path.join(out, 'timings.json')))
FPS = 30
v, SR = sf.read(os.path.join(out, 'voice.wav'))
if v.ndim > 1: v = v.mean(1)

lines = []
for si, (sc, st) in enumerate(zip(ep['scenes'], tm['scenes'])):
    k = sc['kind']; n = len(sc['lines'])
    for li, (ln, lt) in enumerate(zip(sc['lines'], st['lines'])):
        dur = lt['end'] - lt['start']; sp = ln.get('sp', lt.get('sp'))
        if k == 'headline':
            shot = ['promo', 'msB', 'slide', 'two'][min(li, 3)]
        elif k == 'title':
            shot = 'sting'
        elif k == 'end':
            shot = 'wide'
        elif li == 0:
            shot = ('msB' if sp == 'B' else 'msA') if si % 2 else 'two'
        elif sp == 'B' and dur < 3.5:
            shot = 'two'             # short reaction: back to the desk
        else:
            shot = 'slide'           # explanation: voice-over on the graphic
        lines.append(dict(sp=sp, shot=shot, start=lt['start'], end=lt['end'], ja=ln.get('ja', ''), en=ln.get('en', ''),
                          scene=si, slug=[sc.get('chapter', ''), sc.get('heading_ja', '')]))

# cut points: just before the next voice starts
for i, l in enumerate(lines):
    l['cut'] = (lines[i + 1]['start'] - .12) if i + 1 < len(lines) else tm['total']
# no studio shot shorter than 1.5 s: fold it into the slide
for i, l in enumerate(lines):
    seg = l['cut'] - (lines[i - 1]['cut'] if i else 0)
    if l['shot'] in ('two', 'msA', 'msB') and seg < 1.5 and ep['scenes'][l['scene']]['kind'] not in ('headline',):
        l['shot'] = 'slide'
# lower third the first time each anchor gets a single
seen = set()
for l in lines:
    if l['shot'] in ('msA', 'msB', 'two') and l['sp'] not in seen and l['shot'] != 'two':
        l['l3'] = True; seen.add(l['sp'])
end = next((s for s in ep['scenes'] if s['kind'] == 'end'), {})
# shots: one per line, except the first explanation line of each segment, where Mia starts on camera
# and the picture cuts to the slide after her first few seconds (anchor intro, then voice-over)
shots = []; prev = 0.0; mia_on = set()
for i, l in enumerate(lines):
    kind = ep['scenes'][l['scene']]['kind']
    if l['shot'] == 'slide' and l['sp'] == 'A' and l['scene'] not in mia_on and kind not in ('headline',) and l['cut'] - prev > 6:
        mia_on.add(l['scene']); mid = l['start'] + min(3.2, .4 * (l['end'] - l['start']))
        shots.append(dict(a=prev, b=mid, shot='msA', src='studio', slug=l['slug']))
        shots.append(dict(a=mid, b=l['cut'], shot='slide', src='slide'))
    else:
        sh = dict(a=prev, b=l['cut'], shot=l['shot'], src='slide' if l['shot'] == 'slide' else 'studio', slug=l['slug'])
        if l['shot'] == 'wide': sh['next'] = [end.get('next', ''), end.get('next_ja', '')]
        if l['shot'] == 'promo' and i == 0: sh['b'] = l['cut']
        shots.append(sh)
    prev = l['cut']
# lower third the first time each anchor gets a single shot
seen = set()
for sh in shots:
    if sh['shot'] in ('msA', 'msB'):
        sp = sh['shot'][-1]
        if sp not in seen: sh['l3'] = True; seen.add(sp)
# merge neighbouring shots that are the same
merged = []
for sh in shots:
    if merged and merged[-1]['shot'] == sh['shot'] and not sh.get('l3'): merged[-1]['b'] = sh['b']
    else: merged.append(sh)
shots = merged

# per-frame mouth envelope per speaker (for lip sync)
total = tm['total']; n = int(total * FPS) + 1; hop = SR // FPS
mouth = {'A': [0] * n, 'B': [0] * n}
for l in lines:
    for f in range(int(l['start'] * FPS), min(n, int(l['end'] * FPS))):
        seg = v[f * hop:(f + 1) * hop]; r = float(np.sqrt(np.mean(seg ** 2))) if len(seg) else 0
        mouth[l['sp']][f] = round(min(1, r * 9), 3)

h = ep['scenes'][0]
show = dict(total=total, fps=FPS, lines=lines, shots=shots, mouth=mouth,
            promo=dict(kicker="THIS WEEK · 今週のトピック", head=h.get('headline', ep['title']), q=h.get('twist', '')),
            ticker='　｜　'.join([h.get('headline_ja', ''), 'ニュースの裏側は毎週更新', 'mkproductionlab.com', '@mkproductionlab']) + '　｜　',
            names={k: s['name'] for k, s in ep['speakers'].items()})
json.dump(show, open(os.path.join(out, 'show.json'), 'w'), ensure_ascii=False)
print('studio %.0fs, slides %.0fs, %d shots' % (sum(x['b']-x['a'] for x in shots if x['src']=='studio'), sum(x['b']-x['a'] for x in shots if x['src']=='slide'), len(shots)))
for x in shots: print('%6.1f-%6.1f %-6s' % (x['a'], x['b'], x['shot']))
