// Draws one clip per script line at 1080x1920. `node art.cjs art.json` renders; add --stills for one frame per clip.
const {chromium} = require('playwright'), fs = require('fs'), {spawn} = require('child_process');
const c = JSON.parse(fs.readFileSync(process.argv[2])), stills = process.argv.includes('--stills');
const b64 = f => fs.readFileSync(f).toString('base64');
const img = k => `data:image/png;base64,${b64(c.assets[k])}`;

const bg = (k, t, d, dim = 0) => `<img class=bg src="${img(k)}" style="transform:scale(${1.02 + 0.08 * t / d})"><div class=shade style="opacity:${dim}"></div>`;
const ease = x => (x = Math.max(0, Math.min(1, x)), x * x * (3 - 2 * x));
const big = (y, txt, size = 110, color = '#f6d77a') => `<div class=t style="top:${y}px;font-size:${size}px;color:${color}">${txt}</div>`;

// Ruler chart: one Earth diameter = 36 px on screen 2..5; ground at y 620.
const G = 640, D = 44, H = 11 * D;
const earth = (y, o = 1) => `<circle cx=250 cy=${y} r=${D / 2 - 1} fill="url(#e)" opacity=${o} />`;
const chart = (up, earths, down) => `<svg class=full viewBox="0 0 1080 1920"><defs><radialGradient id=e cx=".35" cy=".35"><stop offset="0" stop-color="#8fe3ff"/><stop offset=".6" stop-color="#2a7fd4"/><stop offset="1" stop-color="#0d2f66"/></radialGradient></defs>
<line x1=80 x2=1000 y1=${G} y2=${G} stroke="#f3d98a" stroke-width=4 />
<path d="M430 ${G} L560 ${G - H * up * .7} L620 ${G - H * up} L690 ${G - H * up * .72} L810 ${G} Z" fill="#8a6a4a" stroke="#f3d98a" stroke-width=4 />
<path d="M430 ${G} L560 ${G + H * down * .7} L620 ${G + H * down} L690 ${G + H * down * .72} L810 ${G} Z" fill="#4a3a52" stroke="#f3d98a" stroke-width=4 opacity=.9 />
${Array.from({length: earths}, (_, i) => earth(G - D / 2 - i * D)).join('')}</svg>`;

const VM = [
  (t, d) => bg('B', t, d, 0),
  (t, d) => `<svg class=full viewBox="0 0 1080 1920"><line x1=80 x2=1000 y1=900 y2=900 stroke="#f3d98a" stroke-width=4 />
    <path d="M300 900 L540 ${900 - 420 * ease(t / 1)} L780 900 Z" fill="#dfe8f5"/></svg>` + big(280, 'ఎవరెస్ట్', 90, '#fff') + big(940, '≈ 9 కి.మీ', 120),
  (t, d) => chart(ease(t / 2.2), 0, 0) + big(680, Math.round(11000 * ease(t / 2.2)).toLocaleString('en-IN'), 190) + big(900, 'యోజనాలు పైకి', 80, '#fff') +
    (t > 2.4 ? big(1040, 'ఈ స్కేలుపై ఎవరెస్ట్ కనిపించదు', 48, '#9fd8ff') : ''),
  (t, d) => chart(1, 0, 0) + big(660, '11,000 × 13', 110, '#fff') + big(810, '≈ ' + Math.round(143000 * ease(t / 2)).toLocaleString('en-IN') + ' కి.మీ', 118) +
    big(990, '1 యోజనం ≈ 13 కి.మీ (అంచనా)<br>లెక్కలు గ్రంథాన్ని బట్టి మారుతాయి', 42, '#9fd8ff'),
  (t, d) => { const k = Math.min(11, Math.floor(t / 2.4 * 11) + 1); return chart(1, k, 0) + big(700, `భూమి × ${k}`, 140) + big(900, 'భూమి వ్యాసం ≈ 12,700 కి.మీ', 46, '#9fd8ff'); },
  (t, d) => chart(1, 11, ease(t / 1.6)) + `<div class=t style="top:${G + 90}px;left:60px;right:700px;font-size:72px;color:#f6d77a">+11,000<br><span style="font-size:46px;color:#fff">నేల లోపలికి</span></div>`,
  (t, d) => bg('C', t, d, .25) + big(230, 'వాసుకి పొడవు', 90, '#fff') + big(360, '?', 280),
  (t, d) => bg('B', t, d, .55) + big(330, 'వాసుకి = ?', 150) + big(600, 'మీ ఊహ ఎంత?', 100, '#fff') + (t > 1.6 ? big(860, 'ఈ లెక్క నమ్మలేని<br>ఒకరికి పంపండి', 70) : ''),
];

const Q = [
  [['రాముడి తండ్రి ఎవరు?', 'దశరథుడు'], ['సముద్ర మథనంలో తాడు ఎవరు?', 'వాసుకి'], ['దేవకికి ఎనిమిదో బిడ్డ ఎవరు?', 'కృష్ణుడు'], ['మహాభారతం రచించినది?', 'వ్యాసుడు']],
  [['మందర పర్వతాన్ని మోసిన అవతారం?', 'కూర్మం'], ['ప్రహ్లాదుని తండ్రి?', 'హిరణ్యకశిపుడు'], ['హాలాహలం తాగింది ఎవరు?', 'శివుడు'], ['భూమిని నీటి నుంచి ఎత్తింది?', 'వరాహం']],
  [['వైకుంఠ ద్వారపాలకులు?', 'జయ, విజయులు'], ['ధ్రువుని తల్లి?', 'సునీతి'], ['వామనుడు ఎన్ని అడుగులు అడిగాడు?', 'మూడు'], ['అమృతం పంచిన రూపం?', 'మోహిని']],
  [['భూమిని గోవుగా పితికిన రాజు?', 'పృథువు'], ['పూలమాల వల్ల ఇంద్రుడిని శపించిన ముని?', 'దుర్వాసుడు'], ['ఏడు అధోలోకాల్లో మొదటిది?', 'అతలం'], ['ప్రహ్లాదుని తల్లి?', 'కయాధు']],
];
const head = '<div class=chip>Puranic IQ Test</div>';
const level = n => (t, d) => bg('B', t, d, .72) + head + big(300, `లెవెల్ ${n + 1}`, 96) +
  Q[n].map(([q, a], i) => `<div class=card style="top:${450 + i * 185}px"><b>${q}</b><i style="visibility:${t > 4.8 ? 'visible' : 'hidden'}">${a}</i></div>`).join('') +
  `<div class=bar style="width:${920 * Math.max(0, 1 - t / 4.8)}px"></div>`;
const IQ = [
  (t, d) => bg('B', t, d, .55) + head + big(420, 'మీరు పురాణ<br>నిపుణులా?', 130) + big(830, '4 లెవెల్స్ · 16 ప్రశ్నలు', 62, '#fff'),
  level(0), level(1), level(2), level(3),
  (t, d) => bg('B', t, d, .65) + head + big(520, 'మీరు ఏ లెవెల్?', 120) + big(820, 'అనాది', 120) + big(1000, 'మరిన్ని పురాణ కథల కోసం<br>Follow అవ్వండి', 58, '#fff'),
];

const css = `@font-face{font-family:R;src:url(data:font/ttf;base64,${b64(c.fonts + '/Ramabhadra.ttf')})}@font-face{font-family:M;src:url(data:font/ttf;base64,${b64(c.fonts + '/Mandali.ttf')})}
html,body{margin:0;width:1080px;height:1920px;overflow:hidden;background:radial-gradient(circle at 50% 30%,#1d1850,#07061a 70%)}
.bg,.shade,.full{position:absolute;left:0;top:0;width:1080px;height:1920px}.bg{object-fit:cover}.shade{background:#07061a}
.t{position:absolute;left:40px;right:40px;text-align:center;font-family:R;line-height:1.3;text-shadow:0 0 18px #000,0 4px 0 #1a1030}
.chip{position:absolute;left:250px;right:250px;top:200px;text-align:center;font-family:R;font-size:54px;color:#1a1030;background:#f6d77a;border-radius:40px;padding:8px 0}
.card{position:absolute;left:80px;width:880px;height:178px;line-height:1.25;padding:0 20px;background:rgba(14,11,44,.88);border:2px solid rgba(243,217,138,.6);border-radius:24px;text-align:center;font-family:M;color:#fff}
.card b{display:block;font-weight:400;font-size:46px;margin-top:14px}.card i{display:block;font-style:normal;font-family:R;font-size:52px;color:#f6d77a}
.bar{position:absolute;left:80px;top:1192px;height:14px;background:#f6d77a;border-radius:7px}`;

(async () => {
  const b = await chromium.launch(), p = await b.newPage({viewport: {width: 1080, height: 1920}});
  await p.setContent(`<style>${css}</style><div id=s></div>`);
  const scenes = c.name === 'puranic-iq' ? IQ : VM;
  for (let i = 0; i < c.durs.length; i++) {
    const d = c.durs[i];
    const frame = async t => {
      await p.evaluate(async h => { document.getElementById('s').innerHTML = h; await Promise.all([...document.images].map(x => x.decode())); await document.fonts.ready; }, scenes[i](t, d));
      return p.screenshot({type: 'jpeg', quality: 90});
    };
    if (stills) { fs.writeFileSync(`${c.out}/still-${i}.jpg`, await frame(Math.min(d - .1, c.name === 'puranic-iq' ? 5.5 : 3))); continue; }
    const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', `${c.out}/${i}.mp4`], {stdio: ['pipe', 'inherit', 'inherit']});
    for (let f = 0; f < Math.ceil(d * 30); f++) if (!ff.stdin.write(await frame(f / 30))) await new Promise(r => ff.stdin.once('drain', r));
    ff.stdin.end(); await new Promise((r, j) => ff.on('close', code => code ? j(new Error('ffmpeg ' + code)) : r()));
  }
  await b.close();
})();
