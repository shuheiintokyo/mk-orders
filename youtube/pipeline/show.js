// News-show render: studio shots (studio.html, 3D set + vector anchors) cut together with the
// explainer slides (template.html), following out/show.json from show.py. Adds voice + music.
// Usage: node pipeline/show.js <episode folder> [fps=30] [workers=4]
// Needs: npm i --no-save playwright three (in youtube/), ffmpeg, and voice.py + show.py run first.
const { chromium } = require('playwright');
const { spawn, execFileSync } = require('child_process');
const fs = require('fs'), path = require('path'), http = require('http');

const epDir = path.resolve(process.argv[2]);
const fps = Number(process.argv[3] || 30), workers = Number(process.argv[4] || 4);
const out = path.join(epDir, 'out'), root = path.resolve(__dirname, '..');
const ep = JSON.parse(fs.readFileSync(path.join(epDir, 'episode.json'), 'utf8'));
const tm = JSON.parse(fs.readFileSync(path.join(out, 'timings.json'), 'utf8'));
const show = JSON.parse(fs.readFileSync(path.join(out, 'show.json'), 'utf8'));
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.ttf': 'font/ttf', '.json': 'application/json' };

// tiny local web server: the studio loads three.js as an ES module, which needs http
const server = http.createServer((q, r) => {
  const f = path.join(root, decodeURIComponent(q.url.split('?')[0]));
  if (!f.startsWith(root) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
});

async function pages(browser, port) {
  const st = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  st.on('pageerror', e => console.log('studio error:', e.message));
  await st.goto(`http://127.0.0.1:${port}/pipeline/studio.html`); await st.waitForFunction(() => window.ready === true);
  await st.evaluate(() => document.fonts.ready); await st.evaluate(s => init(s), show);
  const sl = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  await sl.goto('file://' + path.join(__dirname, 'template.html')); await sl.evaluate(() => document.fonts.ready);
  await sl.evaluate(([e, t]) => init(e, t), [ep, tm]);
  // chart sign (ep003+, explainer theme): the LED wall behind the desk shows the slide as it was at the cut
  if (ep.theme === 'explainer') {
    const boards = {}, panel = { x: 64, y: 118, width: 1792, height: 690 };
    for (const [i, s] of show.shots.entries()) {
      if (s.src !== 'studio' || s.shot !== 'two') continue;
      const si = tm.scenes.findIndex(x => s.a >= x.start - 0.01 && s.a < x.end); const sc = ep.scenes[si];
      if (!sc || ['headline', 'title', 'end'].includes(sc.kind)) continue;
      const tt = Math.max(s.a, tm.scenes[si].start + 1.2);
      await sl.evaluate(t => { render(t); document.getElementById('sub').style.visibility = 'hidden'; }, tt);
      boards[i] = 'data:image/jpeg;base64,' + (await sl.screenshot({ type: 'jpeg', quality: 85, clip: panel })).toString('base64');
      await sl.evaluate(() => { document.getElementById('sub').style.visibility = ''; });
    }
    await st.evaluate(m => setBoards(m), boards);
  }
  return { studio: st, slide: sl };
}

async function shotFile(pg, i, s) {
  const file = path.join(out, `shot${String(i).padStart(3, '0')}.mp4`);
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '19', '-preset', 'medium', '-r', String(fps), file], { stdio: ['pipe', 'ignore', 'inherit'] });
  const p = pg[s.src];
  for (let f = Math.round(s.a * fps); f < Math.round(s.b * fps); f++) {
    await p.evaluate(t => render(t), f / fps);
    const buf = await p.screenshot({ type: 'jpeg', quality: 92 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r));
  return file;
}

(async () => {
  const started = Date.now();
  await new Promise(r => server.listen(0, '127.0.0.1', r)); const port = server.address().port;
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const shots = show.shots.map((s, i) => ({ ...s, i, b: i === show.shots.length - 1 ? tm.total : s.b }));
  // spread the work: studio frames cost ~10x slide frames
  const cost = s => (s.b - s.a) * (s.src === 'studio' ? 10 : 1);
  const queues = [...Array(workers)].map(() => ({ load: 0, list: [] }));
  [...shots].sort((x, y) => cost(y) - cost(x)).forEach(s => { const q = queues.reduce((m, q) => q.load < m.load ? q : m); q.list.push(s); q.load += cost(s); });
  let done = 0; const files = [];
  await Promise.all(queues.map(async q => { const pg = await pages(browser, port);
    for (const s of q.list) { files[s.i] = await shotFile(pg, s.i, s); done++; console.log(`  shot ${done}/${shots.length} (${s.shot}, ${(s.b - s.a).toFixed(1)}s)`); } }));
  // thumbnail: the title card, without subtitles
  const tp = (await pages(browser, port)).slide; const ti = ep.scenes.findIndex(s => s.kind === 'title');
  await tp.evaluate(t => { render(t); document.getElementById('sub').style.display = 'none'; }, tm.scenes[ti].end - 0.6);
  await tp.screenshot({ path: path.join(out, 'thumbnail.png') });
  await browser.close(); server.close();
  fs.writeFileSync(path.join(out, 'shots.txt'), files.map(s => `file '${s}'`).join('\n'));
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', path.join(out, 'shots.txt'),
    '-i', path.join(out, 'voice.wav'), '-i', path.join(out, 'music.wav'),
    '-filter_complex', '[1:a]volume=1.0[v];[2:a]volume=1.0[m];[v][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]',
    '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', '-shortest',
    path.join(out, 'show.mp4')]);
  files.forEach(f => fs.unlinkSync(f)); fs.unlinkSync(path.join(out, 'shots.txt'));
  console.log(`done: ${path.join(out, 'show.mp4')} in ${Math.round((Date.now() - started) / 1000)}s`);
})();
