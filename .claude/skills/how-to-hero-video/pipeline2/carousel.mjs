// node carousel.mjs <page.json> <video.mp4> <out dir>
// Makes an Instagram carousel from a finished Short: up to 7 JPGs, 1080x1350 (4:5), <out dir>/slide-1.jpg ...
//   1      the hook frame (beat 1 fully drawn, with its headline) and "SWIPE"
//   2..6   up to 5 beats, the payoff always last: the beat's drawing under its spoken line
//   last   the end card and "FULL VIDEO ON OUR PROFILE"
// Frames come from the video itself, cut to the drawing box, so captions and the progress bar are left out.
// No new art and no new words: every line is one the video already says. When to make one: ../SKILL.md step 3.
import { createRequire } from 'module';
import { execFileSync } from 'child_process';
import fs from 'fs'; import os from 'os'; import path from 'path'; import { fileURLToPath } from 'url';

const here = path.dirname(fileURLToPath(import.meta.url));
const [pageFile, video, outDir] = process.argv.slice(2);
if (!outDir || !fs.existsSync(pageFile) || !fs.existsSync(video)) {
  console.error('usage: node carousel.mjs <page.json> <video.mp4> <out dir>'); process.exit(1);
}
const page = JSON.parse(fs.readFileSync(pageFile, 'utf8'));
if ((page.format || 'short') !== 'short') { console.error('carousels are made from Shorts only'); process.exit(1); }
const beats = page.beats; // spoken beats only: build.mjs leaves the end card out (it starts at page.endAt)
if (beats.length < 3) { console.error(`only ${beats.length} spoken beats; a carousel needs 3 or more`); process.exit(1); }

// Up to 5 beats after the hook, spread evenly, always ending on the payoff.
function pickBeats(n, most = 5) {
  const rest = Array.from({ length: n - 1 }, (_, i) => i + 1);
  if (rest.length <= most) return rest;
  return Array.from({ length: most }, (_, k) => rest[Math.round(k * (rest.length - 1) / (most - 1))]);
}

const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'carousel-'));
const frameAt = (t, name) => {
  const f = path.join(tmp, name + '.png');
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-ss', String(Math.max(0, t)), '-i', video, '-frames:v', '1', f]);
  return 'data:image/png;base64,' + fs.readFileSync(f).toString('base64');
};
// Labels finish at least 1.3 s before their beat ends (build.mjs) and kits slide a scene out in its last second,
// so 1.2 s before the end everything is drawn and nothing has left yet.
const settled = b => Math.max(b.start + 0.5, (b.b ?? b.end) - 1.2);
const dur = +execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', video]).toString();
const anton = 'data:font/woff2;base64,' + fs.readFileSync(path.join(here, '../pipeline/lib/anton.woff2')).toString('base64');
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');

const slides = [{ kind: 'hook', img: frameAt(settled(beats[0]), 'hook') }];
for (const i of pickBeats(beats.length)) slides.push({ kind: 'beat', img: frameAt(settled(beats[i]), 'b' + i), text: beats[i].say });
slides.push({ kind: 'end', img: frameAt(Math.min(dur - 0.1, page.endAt + 1.2), 'end') });

// Frame (1080x1920) placement per slide: the drawing box is y 200-1360; captions sit at y 1500.
const css = `@font-face { font-family: Anton; src: url(${anton}); }
html, body { margin: 0; width: 1080px; height: 1350px; overflow: hidden; }
.f { position: absolute; }
.band { position: absolute; left: 0; right: 0; display: flex; align-items: center; justify-content: center; text-align: center;
  background: #0d1530; color: #fff; font-family: Anton, Impact, sans-serif; letter-spacing: 1px; padding: 0 56px; box-sizing: border-box; }
.n { position: absolute; right: 28px; top: 24px; font: 34px Anton, sans-serif; color: #fff; background: rgba(13,21,48,.75); padding: 2px 14px; border-radius: 10px; }
.y { color: #FFC531; }`;
const body = (s, i) => {
  if (s.kind === 'hook') return `<img class=f src="${s.img}" style="left:0;top:-170px;width:1080px">
<div class=band style="top:1200px;height:150px;font-size:64px">SWIPE <span class=y>&nbsp;→</span></div>`;
  if (s.kind === 'end') return `<img class=f src="${s.img}" style="left:0;top:-285px;width:1080px">
<div class=band style="top:1190px;height:160px;font-size:58px">FULL VIDEO ON <span class=y>&nbsp;OUR PROFILE</span></div>`;
  // scale 0.88 puts the 1160 px box exactly under a 330 px text band
  return `<img class=f src="${s.img}" style="left:${1080 * 0.06}px;top:${330 - 200 * 0.88}px;width:${1080 * 0.88}px">
<div class=band id=t style="top:0;height:330px;font-size:60px;line-height:1.12">${esc(s.text)}</div>
<div class=n>${i + 1}/${slides.length}</div>`;
};

fs.mkdirSync(outDir, { recursive: true });
const { chromium } = createRequire(import.meta.url)('playwright');
const b = await chromium.launch(), pg = await b.newPage({ viewport: { width: 1080, height: 1350 } });
const out = [];
for (const [i, s] of slides.entries()) {
  await pg.setContent(`<!doctype html><html><head><style>${css}</style></head><body>${body(s, i)}</body></html>`);
  await pg.evaluate(async () => {
    await document.fonts.ready; await Promise.all([...document.images].map(im => im.decode()));
    // the slide's background is the video's own paper colour, read from an empty corner of the frame
    const im = document.images[0], c = document.createElement('canvas'); c.width = c.height = 1;
    const g = c.getContext('2d'); g.drawImage(im, 8, 8, 1, 1, 0, 0, 1, 1);
    const [r, gg, bb] = g.getImageData(0, 0, 1, 1).data; document.body.style.background = `rgb(${r},${gg},${bb})`;
    const t = document.getElementById('t'); let px = 60; // shrink a long line until it fits the band
    while (t && t.scrollHeight > t.clientHeight && px > 30) { px -= 2; t.style.fontSize = px + 'px'; }
  });
  const f = path.join(outDir, `slide-${i + 1}.jpg`);
  await pg.screenshot({ path: f, type: 'jpeg', quality: 88 });
  if (fs.statSync(f).size > 8 * 1024 * 1024) { console.error(`${f} is over Instagram's 8 MB`); process.exit(1); }
  out.push(f);
}
await b.close(); fs.rmSync(tmp, { recursive: true, force: true });
console.log(out.join('\n'));
