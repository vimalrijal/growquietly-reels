// The growquietly reel template: draws every frame of a reel from scene.json.
// House style: STYLE.md. Scene types: hook, story, chart, quote, end.
// The page contract the toolkit expects: window.READY, window.DUR, window.render(t), window.TEXTS(t).

const W = 1080, H = 1920;
const C = { forest: '#1F3A2E', cream: '#F3EEE3', sage: '#A9C3A0', gold: '#D6B25E' };
// Instagram's buttons and caption sit over the edges: nothing readable goes there.
const SAFE = { l: 96, r: 120, t: 250, b: 400 };
const BOX = { x0: SAFE.l, x1: W - SAFE.r, y0: SAFE.t, y1: H - SAFE.b };
const MID = (BOX.x0 + BOX.x1) / 2;                 // 492: the optical centre inside the safe zone
const CONTENT = { y0: 310, y1: 1180 };             // scene content
const CAPS = { y0: 1250, y1: 1490 };               // burned-in captions
const DARK = { bg: C.forest, ink: C.cream, soft: C.sage, key: C.gold };
const LIGHT = { bg: C.cream, ink: C.forest, soft: '#6E8A66', key: '#B08A2B' };

const cv = document.getElementById('c');
const ctx = cv.getContext('2d', { alpha: false });
const q = new URLSearchParams(location.search);
const DEBUG_SAFE = q.get('debug') === 'safe';

// —— small helpers (deterministic: every frame draws the same way every time) ——
const clamp = (x, a, b) => x < a ? a : x > b ? b : x;
const lerp = (a, b, t) => a + (b - a) * t;
const seg = (t, a, b) => clamp((t - a) / (b - a || 1e-6), 0, 1);     // 0 before a, 1 after b
const eo = t => 1 - Math.pow(1 - t, 3);                              // ease out
const eio = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
const hash = i => { let x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const rgb = h => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];
const mixc = (a, b, t) => { const p = rgb(a), r = rgb(b); return `rgb(${p.map((v, i) => Math.round(lerp(v, r[i], t))).join(',')})`; };
const alpha = (h, a) => { const [r, g, b] = rgb(h); return `rgba(${r},${g},${b},${a})`; };

const font = (size, { family = 'Inter', weight = 600, italic = false } = {}) =>
  `${italic ? 'italic ' : ''}${weight} ${size}px ${family}`;

// Text is kept as word runs so one word can be gold while the rest is not.
function runs(text, highlight) {
  const lo = (text || '').toLowerCase(), hl = (highlight || '').toLowerCase();
  const at = hl ? lo.indexOf(hl) : -1;
  const out = []; let i = 0;
  for (const w of (text || '').split(/\s+/).filter(Boolean)) {
    const k = (text || '').indexOf(w, i); i = k + w.length;
    out.push({ text: w, gold: at >= 0 && k < at + hl.length && k + w.length > at });
  }
  return out;
}
const goldNumbers = text => runs(text).map(r => ({ ...r, gold: /[0-9]/.test(r.text) }));

// Lay word runs out into centred lines that fit maxw; returns null when a word is too wide.
function wrap(items, maxw, f) {
  ctx.font = f;
  const space = ctx.measureText(' ').width;
  const lines = []; let line = [], w = 0;
  for (const it of items) {
    const iw = ctx.measureText(it.text).width;
    if (iw > maxw) return null;
    if (line.length && w + space + iw > maxw) { lines.push({ items: line, w }); line = []; w = 0; }
    w += (line.length ? space : 0) + iw;
    line.push({ ...it, w: iw });
  }
  if (line.length) lines.push({ items: line, w });
  return lines;
}

// Shrink the type until the block fits the space it was given: text never leaves the safe zone.
function fit(items, { maxw, maxh, max, min, lh = 1.18, lines: maxLines = 4, ...fo }) {
  for (let s = max; s >= min; s -= 2) {
    const ls = wrap(items, maxw, font(s, fo));
    if (ls && ls.length <= maxLines && ls.length * s * lh <= maxh) return { size: s, lines: ls, lh: s * lh };
  }
  const ls = wrap(items, maxw, font(min, fo)) || [{ items: items.map(i => ({ ...i, w: maxw })), w: maxw }];
  console.warn('text does not fit its space, drawn at the smallest size:', items.map(i => i.text).join(' '));
  return { size: min, lines: ls, lh: min * 1.18 };
}

// Draw laid-out lines centred on cx, the first line's top at y. Returns the box it covered.
function draw(block, cx, y, pal, { opacity = 1, fo = {}, ink = pal.ink, key = pal.key, id = '' } = {}) {
  ctx.save(); ctx.globalAlpha *= opacity; ctx.font = font(block.size, fo);
  ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
  let x0 = W, x1 = 0;
  block.lines.forEach((line, i) => {
    let x = cx - line.w / 2;
    x0 = Math.min(x0, x); x1 = Math.max(x1, x + line.w);
    const base = y + i * block.lh + block.size * 0.78;
    for (const it of line.items) {
      ctx.fillStyle = it.gold ? key : ink;
      ctx.fillText(it.text, x, base);
      x += it.w + ctx.measureText(' ').width;
    }
  });
  const a = ctx.globalAlpha;
  ctx.restore();
  return { id, a, x0, y0: y, x1, y1: y + block.lines.length * block.lh, text: block.lines.map(l => l.items.map(i => i.text).join(' ')).join(' ') };
}

function roundRect(x, y, w, h, r) {
  ctx.beginPath();
  ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r);
  ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath();
}

// —— the reel ——
const scene = await (await fetch('scene.json')).json();
const pal = s => (s.tone === 'light' ? LIGHT : DARK);
window.DUR = scene.dur;

const mark = new Image();
const markReady = new Promise(res => { mark.onload = res; mark.onerror = res; mark.src = 'mark.svg'; });
const faces = [
  new FontFace('Fraunces', 'url(fonts/Fraunces.ttf)', { weight: '100 900', variationSettings: '"opsz" 96, "SOFT" 20, "WONK" 0' }),
  new FontFace('Fraunces', 'url(fonts/Fraunces-Italic.ttf)', { style: 'italic', weight: '100 900', variationSettings: '"opsz" 96, "SOFT" 20, "WONK" 0' }),
  new FontFace('Inter', 'url(fonts/Inter.ttf)', { weight: '100 900' })
];
await Promise.all([markReady, ...faces.map(f => f.load().then(ff => document.fonts.add(ff)))]);
await document.fonts.ready;

const at = t => {                                   // the scene on screen at t, and how far into it we are
  const i = Math.max(0, scene.scenes.findIndex((s, k) => t < s.end || k === scene.scenes.length - 1));
  const s = scene.scenes[i];
  return { i, s, lt: t - s.start, len: s.end - s.start };
};

let texts = [];                                     // filled while drawing, read by window.TEXTS

function background(t, cur, i) {
  const prev = i > 0 ? scene.scenes[i - 1] : cur;
  const k = seg(t, cur.start, cur.start + 0.5);
  ctx.fillStyle = mixc(pal(prev).bg, pal(cur).bg, i > 0 ? k : 1);
  ctx.fillRect(0, 0, W, H);
  const g = ctx.createRadialGradient(MID, 760, 60, MID, 760, 1100);   // a breath of light, so the frame isn't dead flat
  g.addColorStop(0, alpha(pal(cur).soft, 0.06)); g.addColorStop(1, alpha(pal(cur).soft, 0));
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
}

// Scenes fade and rise gently into place; the hook is fully there on frame one.
const entry = (s, lt, i) => i === 0 ? { o: 1, dy: 0 } : { o: seg(lt, 0, 0.45), dy: (1 - eo(seg(lt, 0, 0.7))) * 16 };

function hook(s, lt) {
  const p = pal(s);
  const b = fit(runs(s.text, s.highlight), { maxw: BOX.x1 - BOX.x0, maxh: 520, max: 118, min: 64, lines: 3, family: 'Fraunces', weight: 600, lh: 1.14 });
  const top = 420 - b.lines.length * b.lh / 2 + 120;
  texts.push(draw(b, MID, top, p, { fo: { family: 'Fraunces', weight: 600 }, id: 'hook' }));
  const u = eio(seg(lt, 0.35, 1.5));                                   // a sage line grows out under it
  if (u > 0) {
    ctx.save(); ctx.globalAlpha = 0.9; ctx.strokeStyle = p.soft; ctx.lineWidth = 6; ctx.lineCap = 'round';
    const y = top + b.lines.length * b.lh + 54, half = 130 * u;
    ctx.beginPath(); ctx.moveTo(MID - half, y); ctx.lineTo(MID + half, y); ctx.stroke(); ctx.restore();
  }
}

function dotsGroup(g, cx, cy, labelY, t, p, big) {
  const a0 = ctx.globalAlpha;
  const n = Math.min(g.count || 1, 240);
  const col = C[g.colour] || p.ink;
  const cols = big ? 1 : Math.min(16, Math.ceil(Math.sqrt(n * 1.3)));
  const rows = Math.ceil(n / cols);
  const r = big ? 40 : 9.5, gap = r * (big ? 1 : 2.9);
  const x0 = cx - (cols - 1) * gap / 2, y0 = cy - (rows - 1) * gap / 2;
  const t0 = g.at - 0.9, span = big ? 0.45 : 1.9;
  for (let k = 0; k < n; k++) {
    const cxx = x0 + (k % cols) * gap, cyy = y0 + Math.floor(k / cols) * gap;
    const order = (Math.floor(k / cols) + (k % cols)) / (rows + cols);  // a calm diagonal, never a flicker
    const a = seg(t, t0 + order * span, t0 + order * span + 0.45);
    if (a <= 0) continue;
    ctx.globalAlpha = a0 * a; ctx.fillStyle = col;
    ctx.beginPath(); ctx.arc(cxx, cyy, r * (0.75 + 0.25 * eo(a)), 0, 7); ctx.fill();
  }
  ctx.globalAlpha = a0;
  if (g.label) {
    const b = fit(runs(g.label), { maxw: 420, maxh: 170, max: 42, min: 28, lines: 3, weight: 600 });
    texts.push(draw(b, cx, labelY, p, { ink: col, opacity: seg(t, t0 + 0.5, t0 + 1.2), id: 'group-' + (big ? 'right' : 'left') }));
  }
}

function story(s, lt, t) {
  const p = pal(s), v = s.visual || { kind: 'plain' };
  let y = CONTENT.y0 + 40;
  if (s.text) {
    const b = fit(runs(s.text, s.highlight), { maxw: BOX.x1 - BOX.x0, maxh: 230, max: 62, min: 40, lines: 3, family: 'Fraunces', weight: 600 });
    texts.push(draw(b, MID, y, p, { fo: { family: 'Fraunces', weight: 600 }, opacity: seg(lt, 0, 0.5), id: 'story' }));
    y += b.lines.length * b.lh + 60;
  }
  if (v.kind === 'dots') {
    const cy = y + 370, labelY = cy + 250;                      // the two groups share a baseline
    dotsGroup(v.left || {}, 330, cy, labelY, t, p, false);
    ctx.save();                                                  // the quiet line between the two sides
    ctx.globalAlpha *= 0.4 * seg(lt, 0.6, 1.4); ctx.strokeStyle = p.soft; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.moveTo(648, cy - 190); ctx.lineTo(648, cy + 190); ctx.stroke(); ctx.restore();
    dotsGroup(v.right || {}, 790, cy, labelY, t, p, true);
  }
}

function chart(s, lt, t) {
  const p = pal(s), c = s.chart;
  // the label slot: the scene's label, replaced in turn by each note as the voice reaches it
  let shown = s.label ? { text: s.label, at: s.start } : null;
  for (const an of c.annotations || []) if (t >= an.at - 0.25) shown = an;
  if (shown) {
    const b = fit(goldNumbers(shown.text), { maxw: BOX.x1 - BOX.x0, maxh: 150, max: 46, min: 32, lines: 2, weight: 500 });
    texts.push(draw(b, MID, CONTENT.y0 + 20, p, { ink: p.soft, opacity: seg(t, shown.at - 0.25, shown.at + 0.3), id: 'note' }));
  }
  const base = 1058, topY = 540, maxh = base - topY;   // room above the tallest bar for its number
  const vals = c.series.map(x => x.value || 0);
  const top = Math.max(...vals) * 1.12 || 1;
  ctx.save();
  ctx.globalAlpha = 0.35 * seg(lt, 0.15, 0.8); ctx.strokeStyle = p.soft; ctx.lineWidth = 3;
  ctx.beginPath(); ctx.moveTo(BOX.x0 + 10, base); ctx.lineTo(BOX.x1 - 10, base); ctx.stroke();
  ctx.restore();
  if (c.kind === 'bars') {
    const n = c.series.length, bw = n > 2 ? 140 : 190, gap = n > 2 ? 70 : 120;
    const x0 = MID - (n * bw + (n - 1) * gap) / 2;
    c.series.forEach((sr, k) => {
      const col = C[sr.colour] || p.soft;
      const x = x0 + k * (bw + gap);
      const there = seg(lt, 0.35 + k * 0.25, 1.1 + k * 0.25);        // the empty bar is there from the start
      ctx.save(); ctx.globalAlpha *= 0.12 * there; ctx.fillStyle = col;
      roundRect(x, base - maxh * (sr.value / top), bw, maxh * (sr.value / top), 12); ctx.fill(); ctx.restore();
      const grow = eo(seg(t, sr.at - 2.0, sr.at - 0.05));            // then fills in time with the voice
      const h = maxh * (sr.value / top) * grow;
      ctx.save(); ctx.globalAlpha *= 0.92; ctx.fillStyle = col;
      if (h > 2) { roundRect(x, base - h, bw, h, 12); ctx.fill(); }
      ctx.restore();
      if (sr.display) {                                              // the number lands as it is spoken
        const b = fit(runs(sr.display), { maxw: bw + gap - 20, maxh: 110, max: 84, min: 48, lines: 1, family: 'Fraunces', weight: 600 });
        texts.push(draw(b, x + bw / 2, base - h - 104, p, { ink: col, fo: { family: 'Fraunces', weight: 600 }, opacity: seg(t, sr.at - 0.1, sr.at + 0.35), id: 'value' + k }));
      }
      if (sr.label) {
        const b = fit(runs(sr.label), { maxw: bw + gap - 24, maxh: 130, max: 36, min: 26, lines: 3, weight: 500 });
        texts.push(draw(b, x + bw / 2, base + 30, p, { ink: p.ink, opacity: 0.8 * there, id: 'bar' + k }));
      }
    });
  } else {
    const pts = c.series[0].points.length;
    const all = c.series.flatMap(x => x.points);
    const lo = Math.min(0, ...all), hi = Math.max(...all);
    const X = i => lerp(BOX.x0 + 40, BOX.x1 - 150, pts === 1 ? 0.5 : i / (pts - 1));
    const Y = v => base - maxh * (v - lo) / ((hi - lo) || 1);
    c.series.forEach(sr => {
      const col = C[sr.colour] || p.soft;
      const grow = eo(seg(t, s.start + 0.5, sr.at));
      ctx.save(); ctx.strokeStyle = col; ctx.lineWidth = 8; ctx.lineJoin = 'round'; ctx.lineCap = 'round';
      ctx.beginPath();
      const last = grow * (pts - 1);
      for (let i = 0; i <= Math.floor(last); i++) i ? ctx.lineTo(X(i), Y(sr.points[i])) : ctx.moveTo(X(0), Y(sr.points[0]));
      const f = last - Math.floor(last), i0 = Math.floor(last);
      if (f > 0 && i0 + 1 < pts) ctx.lineTo(lerp(X(i0), X(i0 + 1), f), lerp(Y(sr.points[i0]), Y(sr.points[i0 + 1]), f));
      ctx.stroke(); ctx.restore();
      if (sr.display) {
        const b = fit(runs(sr.display), { maxw: 220, maxh: 90, max: 60, min: 40, lines: 1, family: 'Fraunces', weight: 600 });
        texts.push(draw(b, X(pts - 1) + 100, Y(sr.points[pts - 1]) - 34, p, { ink: col, fo: { family: 'Fraunces', weight: 600 }, opacity: seg(t, sr.at - 0.1, sr.at + 0.35), id: 'end' + sr.label }));
      }
      if (sr.label) {
        const b = fit(runs(sr.label), { maxw: 300, maxh: 90, max: 34, min: 26, lines: 2, weight: 500 });
        texts.push(draw(b, X(0) + 150, Y(sr.points[0]) - 70, p, { ink: p.ink, opacity: 0.8 * seg(t, s.start + 0.3, s.start + 0.9), id: 'line' + sr.label }));
      }
    });
    (c.x_labels || []).forEach((lab, k) => {
      const b = fit(runs(String(lab)), { maxw: 220, maxh: 60, max: 32, min: 24, lines: 1, weight: 500 });
      texts.push(draw(b, X(k === 0 ? 0 : pts - 1), base + 26, p, { ink: p.soft, opacity: 0.8 * seg(lt, 0.2, 0.9), id: 'x' + k }));
    });
  }
}

function quote(s, lt) {
  const p = pal(s);
  const b = fit(runs(s.text, s.highlight), { maxw: 800, maxh: 620, max: 124, min: 54, lines: 5, family: 'Fraunces', weight: 500, italic: true, lh: 1.25 });
  const top = 760 - b.lines.length * b.lh / 2;
  ctx.save();                                                       // one quiet sage rule above it
  ctx.globalAlpha = 0.7 * seg(lt, 0.1, 0.9); ctx.strokeStyle = p.soft; ctx.lineWidth = 5; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(MID - 60, top - 90); ctx.lineTo(MID + 60, top - 90); ctx.stroke(); ctx.restore();
  texts.push(draw(b, MID, top, p, { fo: { family: 'Fraunces', weight: 500, italic: true }, id: 'quote' }));
  if (s.attribution) {
    const a = fit(runs(s.attribution), { maxw: 600, maxh: 80, max: 36, min: 28, lines: 1, weight: 500 });
    texts.push(draw(a, MID, top + b.lines.length * b.lh + 50, p, { ink: p.soft, opacity: seg(lt, 0.6, 1.3), id: 'attribution' }));
  }
}

function endScreen(s, lt, t) {
  const p = pal(s);
  const o = seg(lt, 0, 0.7), rise = (1 - eo(seg(lt, 0, 1.1))) * 18;
  if (mark.width) {                                                  // the mark, small, only here, never as an intro
    const w = 168, h = 168 * (mark.height / mark.width || 1);
    ctx.save(); ctx.globalAlpha = o;
    ctx.drawImage(mark, MID - w / 2, 520 + rise, w, h);
    ctx.restore();
  }
  const name = fit(runs('growquietly'), { maxw: 700, maxh: 120, max: 82, min: 56, lines: 1, family: 'Fraunces', weight: 600 });
  texts.push(draw(name, MID, 712 + rise, p, { fo: { family: 'Fraunces', weight: 600 }, opacity: o, id: 'name' }));
  const cta = fit(runs(s.cta, s.highlight), { maxw: 760, maxh: 240, max: 48, min: 34, lines: 4, weight: 500, lh: 1.3 });
  texts.push(draw(cta, MID, 860 + rise, p, { opacity: 0.85 * seg(lt, 0.25, 1), ink: p.ink, id: 'cta' }));
  const sign = fit(runs(s.signoff, 'quietly.'), { maxw: 820, maxh: 180, max: 66, min: 44, lines: 2, family: 'Fraunces', weight: 600, lh: 1.25 });
  texts.push(draw(sign, MID, 1140, p, { fo: { family: 'Fraunces', weight: 600 }, opacity: seg(t, s.signoff_at - 0.3, s.signoff_at + 0.4), id: 'signoff' }));
}

function captions(t) {
  const cue = scene.captions.find(c => t >= c.t0 - 0.12 && t < c.t1);
  if (!cue) return;
  const p = pal(at(t).s);
  const b = fit(cue.words, { maxw: BOX.x1 - BOX.x0 - 40, maxh: CAPS.y1 - CAPS.y0, max: 56, min: 40, lines: 2, weight: 600, lh: 1.22 });
  const o = Math.min(seg(t, cue.t0 - 0.1, cue.t0 + 0.12), 1 - seg(t, cue.t1 - 0.1, cue.t1));
  const box = draw(b, MID, CAPS.y0 + (CAPS.y1 - CAPS.y0 - b.lines.length * b.lh) / 2, p, { opacity: o, id: 'caption' });
  texts.push({ ...box, pass: true });                                // subtitles are checked by the voice, not by reading time
}

window.render = t => {
  texts = [];
  const { s, lt, i } = at(t);
  background(t, s, i);
  const e = entry(s, lt, i);
  ctx.save(); ctx.globalAlpha = e.o; ctx.translate(0, e.dy);
  if (s.type === 'hook') hook(s, lt);
  else if (s.type === 'story') story(s, lt, t);
  else if (s.type === 'chart') chart(s, lt, t);
  else if (s.type === 'quote') quote(s, lt);
  else if (s.type === 'end') endScreen(s, lt, t);
  ctx.restore();
  captions(t);
  if (DEBUG_SAFE) {
    ctx.save(); ctx.strokeStyle = '#ff5a5a'; ctx.lineWidth = 2; ctx.setLineDash([12, 10]);
    ctx.strokeRect(BOX.x0, BOX.y0, BOX.x1 - BOX.x0, BOX.y1 - BOX.y0);
    ctx.strokeStyle = '#8ab4ff'; ctx.strokeRect(0, (H - W * 4 / 3) / 2, W, W * 4 / 3);   // how the 3:4 grid crops it
    ctx.restore();
  }
};

window.TEXTS = t => {
  window.render(t);
  return texts.filter(x => x && x.text && x.a >= 0.5)                 // text still fading in isn't readable yet
    .map((x, k) => ({ id: x.id || 'txt' + k, text: x.text, x0: x.x0, y0: x.y0, x1: x.x1, y1: x.y1, ...(x.pass ? { pass: true } : {}) }));
};

window.render(0);
window.READY = true;
