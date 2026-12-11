// ---------- helpers ----------
const W = 1920, H = 1080;
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const P = (t, a, b) => clamp((t - a) / (b - a));
const eo = x => 1 - Math.pow(1 - x, 3);
const eio = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
const eb = x => { const c1 = 1.9, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
const lerp = (a, b, x) => a + (b - a) * x;
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;

const UI = document.getElementById('ui');
const CAM = document.getElementById('cam');
function el(parent, cls, style, html) {
  const d = document.createElement('div'); if (cls) d.className = cls;
  if (style) Object.assign(d.style, style); if (html != null) d.innerHTML = html;
  parent.appendChild(d); return d;
}
function ic(n, s = 40, c = '#f3e8ff', sw = 1.8) { return `<svg viewBox="0 0 24 24" width="${s}" height="${s}" fill="none" stroke="${c}" stroke-width="${sw}" stroke-linecap="round" stroke-linejoin="round">${ICONS.lucide[n]}</svg>`; }
function br(n, s = 40, c = '#fff') { return `<svg viewBox="0 0 24 24" width="${s}" height="${s}" fill="${c}"><path d="${ICONS.brand[n]}"/></svg>`; }
function winlogo(s, c = '#38bdf8') { return `<svg viewBox="0 0 24 24" width="${s}" height="${s}" fill="${c}"><rect x="1" y="1" width="10.5" height="10.5" rx=".6"/><rect x="12.5" y="1" width="10.5" height="10.5" rx=".6"/><rect x="1" y="12.5" width="10.5" height="10.5" rx=".6"/><rect x="12.5" y="12.5" width="10.5" height="10.5" rx=".6"/></svg>`; }
function gemini(s) { return `<svg viewBox="0 0 24 24" width="${s}" height="${s}"><defs><linearGradient id="gg${s}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#4f8cff"/><stop offset=".5" stop-color="#9b72ff"/><stop offset="1" stop-color="#ff7aa8"/></linearGradient></defs><path fill="url(#gg${s})" d="${ICONS.brand.googlegemini}"/></svg>`; }

// ---------- timeline registry ----------
const SCENES = [], ANIMS = [], HOOKS = [], SFX = [];
function scene(t0, t1, zoom = .03) { const s = el(UI, 'scene'); SCENES.push({ el: s, t0, t1, zoom }); return s; }
function anim(e, t0, t1, fx = 'up', o = {}) {
  ANIMS.push({ e, t0, t1, fx, d: o.d ?? .55, od: o.od ?? .35, base: o.base || '', dist: o.dist ?? 50 });
  e.style.opacity = 0; if (o.sfx) SFX.push({ t: t0, type: o.sfx }); return e;
}
function hook(t0, t1, f) { HOOKS.push({ t0, t1, f }); }
function sfx(t, type, v = 1) { SFX.push({ t, type, v }); }

// ---------- background state ----------
const bg = document.getElementById('bg').getContext('2d');
const fx = document.getElementById('fx').getContext('2d');
let BEAMS = [], BURSTS = [], FLASHES = [];
const SK = []; // sphere keyframes [t,x,y,r,a]
function sphereAt(t) {
  if (t <= SK[0][0]) return SK[0].slice(1);
  for (let i = 0; i < SK.length - 1; i++) {
    const a = SK[i], b = SK[i + 1];
    if (t >= a[0] && t <= b[0]) { const k = eio(P(t, a[0], b[0])); return [1, 2, 3, 4].map(j => lerp(a[j], b[j], k)); }
  }
  return SK[SK.length - 1].slice(1);
}

// stars / dust / sphere geometry
const STARS = [...Array(300)].map(() => ({ x: rnd() * W, y: rnd() * H * .8, s: rnd() * 1.6 + .3, p: rnd() * 6.28, f: .5 + rnd() * 2 }));
const DUST = [...Array(90)].map(() => ({ x: rnd() * W, y: rnd() * H, s: rnd() * 2.2 + .6, v: 8 + rnd() * 26, p: rnd() * 6.28, c: rnd() < .5 ? '196,132,252' : '103,232,249' }));
const NP = 360, SP = [];
for (let i = 0; i < NP; i++) { const y = 1 - (i / (NP - 1)) * 2, rr = Math.sqrt(1 - y * y), th = i * 2.39996; SP.push([Math.cos(th) * rr, y, Math.sin(th) * rr]); }
const EDGES = []; {
  const seen = new Set();
  for (let i = 0; i < NP; i++) {
    const d = []; for (let j = 0; j < NP; j++) if (j !== i) { const a = SP[i], b = SP[j]; d.push([(a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2, j]); }
    d.sort((a, b) => a[0] - b[0]);
    for (let k = 0; k < 3; k++) { const j = d[k][1], key = i < j ? i + '_' + j : j + '_' + i; if (!seen.has(key)) { seen.add(key); EDGES.push([i, j]); } }
  }
  // long "synapse" chords
  for (let k = 0; k < 70; k++) { const i = Math.floor(rnd() * NP), j = Math.floor(rnd() * NP); EDGES.push([i, j, 1]); }
}
const RAYS = [...Array(46)].map(() => ({ a: rnd() * 6.28, l: .35 + rnd() * .65, f: rnd() * 6.28, c: rnd() < .5 ? '255,220,255' : '190,160,255' }));
const TEND = [...Array(20)].map((_, i) => ({ a: i / 20 * 6.28 + rnd() * .3, l: 1.35 + rnd() * 1.1, f: rnd() * 10, c: ['192,132,252', '103,232,249', '244,114,182', '167,139,250'][i % 4] }));

function drawSphere(c, x, y, r, a, t) {
  if (a <= .01 || r < 1) return;
  c.save(); c.globalCompositeOperation = 'lighter';
  const pulse = 1 + .05 * Math.sin(t * 5.2) + .03 * Math.sin(t * 11.3);
  // outer glow
  let g = c.createRadialGradient(x, y, 0, x, y, r * 2.3);
  g.addColorStop(0, `rgba(168,85,247,${.42 * a})`); g.addColorStop(.35, `rgba(99,62,230,${.2 * a})`); g.addColorStop(1, 'rgba(30,20,80,0)');
  c.fillStyle = g; c.beginPath(); c.arc(x, y, r * 2.3, 0, 6.29); c.fill();
  // tendrils
  if (r > 25) for (const td of TEND) {
    const ang = td.a + t * .07 + .15 * Math.sin(t * .5 + td.f);
    const L = r * td.l * (0.9 + .1 * Math.sin(t * 1.7 + td.f));
    const pts = [];
    for (let k = 0; k <= 22; k++) {
      const u = k / 22, rad = r * .92 + (L - r * .9) * u;
      const off = Math.sin(u * 7 + t * 2.4 + td.f) * 0.11 * u + Math.sin(u * 15 - t * 3.1 + td.f) * .05 * u;
      pts.push([x + Math.cos(ang + off) * rad, y + Math.sin(ang + off) * rad]);
    }
    for (const [lw, al] of [[7, .07], [1.6, .75]]) {
      const gr = c.createLinearGradient(pts[0][0], pts[0][1], pts[22][0], pts[22][1]);
      gr.addColorStop(0, `rgba(${td.c},${al * a})`); gr.addColorStop(1, `rgba(${td.c},0)`);
      c.strokeStyle = gr; c.lineWidth = lw * Math.max(.5, r / 250); c.beginPath();
      pts.forEach((p, i) => i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1])); c.stroke();
    }
  }
  // rotate points
  const ry = t * .42, rx = .35 + .18 * Math.sin(t * .31);
  const cy = Math.cos(ry), sy = Math.sin(ry), cx = Math.cos(rx), sx = Math.sin(rx);
  const PR = SP.map(([px, py, pz]) => { let X = px * cy + pz * sy, Z = -px * sy + pz * cy; let Y = py * cx - Z * sx; Z = py * sx + Z * cx; const s = 1 + Z * .1; return [x + X * r * s * pulse, y + Y * r * s * pulse, Z]; });
  // edges in depth buckets
  if (r > 18) {
    const buckets = [[], [], [], []];
    for (const e of EDGES) { const z = (PR[e[0]][2] + PR[e[1]][2]) / 2; buckets[clamp(Math.floor((z + 1) / 2 * 4), 0, 3)].push(e); }
    const cols = ['120,90,255', '160,110,255', '210,140,255', '240,190,255'];
    buckets.forEach((b, bi) => {
      c.strokeStyle = `rgba(${cols[bi]},${(.1 + bi * .2) * a})`; c.lineWidth = (.6 + bi * .35) * Math.max(.6, r / 260);
      c.beginPath(); for (const e of b) { const p = PR[e[0]], q = PR[e[1]]; c.moveTo(p[0], p[1]); c.lineTo(q[0], q[1]); } c.stroke();
    });
    // nodes
    for (let i = 0; i < NP; i++) { const p = PR[i]; if (p[2] < -.2) continue; const tw = .5 + .5 * Math.sin(t * 4 + i); c.fillStyle = `rgba(${i % 3 ? '230,200,255' : '140,230,255'},${(.35 + .5 * tw) * a * (p[2] + 1) / 2})`; const s = (1.2 + p[2] * 1.4) * Math.max(.6, r / 250); c.fillRect(p[0] - s, p[1] - s, s * 2, s * 2); }
  }
  // inner rays
  for (const ry_ of RAYS) {
    const an = ry_.a + t * .2, l = r * ry_.l * (0.75 + .25 * Math.sin(t * 6 + ry_.f)) * pulse;
    const gr = c.createLinearGradient(x, y, x + Math.cos(an) * l, y + Math.sin(an) * l);
    gr.addColorStop(0, `rgba(${ry_.c},${.85 * a})`); gr.addColorStop(1, `rgba(${ry_.c},0)`);
    c.strokeStyle = gr; c.lineWidth = 1.4 * Math.max(.6, r / 250); c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.cos(an) * l, y + Math.sin(an) * l); c.stroke();
  }
  // core
  const cr = r * .62 * pulse;
  g = c.createRadialGradient(x, y, 0, x, y, cr);
  g.addColorStop(0, `rgba(255,255,255,${1 * a})`); g.addColorStop(.12, `rgba(255,214,255,${.9 * a})`); g.addColorStop(.35, `rgba(232,121,249,${.45 * a})`); g.addColorStop(.7, `rgba(139,92,246,${.18 * a})`); g.addColorStop(1, 'rgba(80,40,200,0)');
  c.fillStyle = g; c.beginPath(); c.arc(x, y, cr, 0, 6.29); c.fill();
  // rim
  c.strokeStyle = `rgba(200,160,255,${.35 * a})`; c.lineWidth = 2; c.beginPath(); c.arc(x, y, r * pulse * 1.02, 0, 6.29); c.stroke();
  // orbit ring
  c.save(); c.translate(x, y); c.rotate(-.35 + .1 * Math.sin(t * .4)); c.scale(1, .26);
  c.strokeStyle = `rgba(103,232,249,${.35 * a})`; c.lineWidth = 2.2; c.beginPath(); c.arc(0, 0, r * 1.35, 0, 6.29); c.stroke();
  for (let k = 0; k < 3; k++) { const an = t * 1.3 + k * 2.09; c.fillStyle = `rgba(200,250,255,${.9 * a})`; c.beginPath(); c.arc(Math.cos(an) * r * 1.35, Math.sin(an) * r * 1.35, 5, 0, 6.29); c.fill(); }
  c.restore();
  c.restore();
}

function drawBeam(c, b, t) {
  const { x1, y1, x2, y2 } = b, a = b.a ?? 1, col = b.c || '192,132,252';
  const mx = (x1 + x2) / 2 + (b.bend || 0) * (y2 - y1) * .25, my = (y1 + y2) / 2 - (b.bend || 0) * (x2 - x1) * .25;
  const at = u => [(1 - u) * (1 - u) * x1 + 2 * (1 - u) * u * mx + u * u * x2, (1 - u) * (1 - u) * y1 + 2 * (1 - u) * u * my + u * u * y2];
  const grow = b.grow ?? 1;
  c.save(); c.globalCompositeOperation = 'lighter';
  for (const [lw, al] of [[10, .08], [3.5, .25], [1.4, .9]]) {
    c.strokeStyle = `rgba(${col},${al * a})`; c.lineWidth = lw; c.beginPath();
    for (let k = 0; k <= 40 * grow; k++) { const p = at(k / 40); k ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1]); } c.stroke();
  }
  const n = b.pulses ?? 3, sp = b.speed ?? .7;
  for (let k = 0; k < n; k++) {
    let u = ((t * sp + k / n + (b.ph || 0)) % 1); if (b.rev) u = 1 - u; if (u > grow) continue;
    const p = at(u), g = c.createRadialGradient(p[0], p[1], 0, p[0], p[1], 16);
    g.addColorStop(0, `rgba(255,255,255,${a})`); g.addColorStop(.3, `rgba(${col},${.7 * a})`); g.addColorStop(1, `rgba(${col},0)`);
    c.fillStyle = g; c.beginPath(); c.arc(p[0], p[1], 16, 0, 6.29); c.fill();
  }
  c.restore();
}

function drawBG(t) {
  const c = bg;
  c.globalCompositeOperation = 'source-over';
  c.fillStyle = '#05040f'; c.fillRect(0, 0, W, H);
  // nebula
  const neb = [[300 + 60 * Math.sin(t * .1), 200, 760, '124,58,237', .3], [1650, 280 + 50 * Math.sin(t * .13), 820, '37,99,235', .24], [1000 + 80 * Math.sin(t * .08), 1050, 760, '192,38,211', .17], [960, 540, 600, '67,56,202', .12]];
  for (const [x, y, r, col, al] of neb) { const g = c.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, `rgba(${col},${al})`); g.addColorStop(1, `rgba(${col},0)`); c.fillStyle = g; c.fillRect(0, 0, W, H); }
  // stars
  for (const s of STARS) { const a = .25 + .55 * (.5 + .5 * Math.sin(t * s.f + s.p)); c.fillStyle = `rgba(220,215,255,${a})`; c.fillRect(s.x, s.y, s.s, s.s); }
  c.globalCompositeOperation = 'lighter';
  // ceiling light strips (sci-fi corridor feel)
  for (let k = 0; k < 4; k++) for (const side of [-1, 1]) {
    const x0 = 960 + side * (1100 + k * 120), y0 = -40 + k * 70, x1 = 960 + side * (560 + k * 60), y1 = 150 + k * 22;
    const g = c.createLinearGradient(x0, y0, x1, y1); g.addColorStop(0, 'rgba(200,210,255,.22)'); g.addColorStop(1, 'rgba(200,210,255,0)');
    c.strokeStyle = g; c.lineWidth = 7 - k; c.beginPath(); c.moveTo(x0, y0); c.lineTo(x1, y1); c.stroke();
  }
  // floor grid
  const hy = 770;
  c.save(); c.beginPath(); c.rect(0, hy, W, H - hy); c.clip();
  const fg = c.createLinearGradient(0, hy, 0, H); fg.addColorStop(0, 'rgba(0,0,0,0)'); fg.addColorStop(1, 'rgba(76,29,149,.22)'); c.fillStyle = fg; c.fillRect(0, hy, W, H - hy);
  c.lineWidth = 1.3;
  for (let k = -16; k <= 16; k++) { c.strokeStyle = `rgba(139,92,246,${.16 - Math.abs(k) * .004})`; c.beginPath(); c.moveTo(960 + k * 60, hy); c.lineTo(960 + k * 330, H); c.stroke(); }
  for (let i = 0; i < 12; i++) { const z = ((i + t * .5) % 12) / 12, y = hy + (H - hy) * z * z; c.strokeStyle = `rgba(103,232,249,${.22 * z})`; c.beginPath(); c.moveTo(0, y); c.lineTo(W, y); c.stroke(); }
  c.restore();
  // dust
  for (const d of DUST) { const y = ((d.y - t * d.v) % H + H) % H, x = d.x + 14 * Math.sin(t * .6 + d.p); const a = .25 + .35 * Math.sin(t * 2 + d.p); c.fillStyle = `rgba(${d.c},${Math.max(0, a)})`; c.beginPath(); c.arc(x, y, d.s, 0, 6.29); c.fill(); }
  // beams then sphere
  for (const b of BEAMS) drawBeam(c, b, t);
  const [sx, sy, sr, sa] = sphereAt(t);
  drawSphere(c, sx, sy, sr, sa, t);
}

function drawFX(t) {
  const c = fx; c.clearRect(0, 0, W, H);
  c.save(); c.globalCompositeOperation = 'lighter';
  for (const b of BURSTS) {
    const u = P(t, b.t0, b.t0 + (b.dur || 1.1)); if (u <= 0 || u >= 1) continue;
    const n = b.n || 64; seed = 99;
    for (let i = 0; i < n; i++) {
      const an = i / n * 6.283 + rnd() * .1, sp = .6 + rnd() * .7, r0 = (b.r0 || 120) + eo(u) * 520 * sp, len = 40 + 140 * sp * (1 - u);
      const al = (1 - u) * (.6 + .4 * rnd());
      const g = c.createLinearGradient(b.x + Math.cos(an) * r0, b.y + Math.sin(an) * r0, b.x + Math.cos(an) * (r0 + len), b.y + Math.sin(an) * (r0 + len));
      g.addColorStop(0, `rgba(${b.c},0)`); g.addColorStop(1, `rgba(${b.c},${al})`);
      c.strokeStyle = g; c.lineWidth = 2.5 + 2 * rnd(); c.beginPath(); c.moveTo(b.x + Math.cos(an) * r0, b.y + Math.sin(an) * r0); c.lineTo(b.x + Math.cos(an) * (r0 + len), b.y + Math.sin(an) * (r0 + len)); c.stroke();
    }
    const g = c.createRadialGradient(b.x, b.y, 0, b.x, b.y, 400); g.addColorStop(0, `rgba(${b.c},${.35 * (1 - u)})`); g.addColorStop(1, `rgba(${b.c},0)`); c.fillStyle = g; c.fillRect(0, 0, W, H);
  }
  c.restore();
  for (const f of FLASHES) {
    const u = t < f.t0 ? 0 : t < f.t0 + f.up ? P(t, f.t0, f.t0 + f.up) : 1 - P(t, f.t0 + f.up, f.t0 + f.up + f.down);
    if (u > 0) { c.fillStyle = `rgba(${f.c},${u * f.a})`; c.fillRect(0, 0, W, H); }
  }
  // vignette
  const g = c.createRadialGradient(960, 540, 500, 960, 540, 1250); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,.55)'); c.fillStyle = g; c.fillRect(0, 0, W, H);
}

function renderAt(t) {
  BEAMS = [];
  let zoom = 1;
  for (const s of SCENES) {
    const on = t >= s.t0 && t < s.t1; s.el.style.display = on ? 'block' : 'none';
    if (on) zoom = 1 + s.zoom * eio(P(t, s.t0, s.t1));
  }
  CAM.style.transform = `scale(${zoom})`;
  for (const a of ANIMS) {
    if (t < a.t0 || t > a.t1) { if (a.e.style.visibility !== 'hidden') a.e.style.visibility = 'hidden'; continue; }
    a.e.style.visibility = 'visible';
    const pi = P(t, a.t0, a.t0 + a.d), po = P(t, a.t1 - a.od, a.t1), ei = eo(pi);
    let tr = '', op = 1, bl = 0;
    switch (a.fx) {
      case 'up': tr = `translateY(${(1 - ei) * a.dist}px)`; op = ei; bl = (1 - ei) * 8; break;
      case 'down': tr = `translateY(${-(1 - ei) * a.dist}px)`; op = ei; bl = (1 - ei) * 8; break;
      case 'left': tr = `translateX(${-(1 - ei) * a.dist}px)`; op = ei; bl = (1 - ei) * 8; break;
      case 'right': tr = `translateX(${(1 - ei) * a.dist}px)`; op = ei; bl = (1 - ei) * 8; break;
      case 'pop': tr = `scale(${lerp(.4, 1, eb(pi))})`; op = clamp(pi * 2.5); break;
      case 'zoom': tr = `scale(${lerp(1.5, 1, ei)})`; op = ei; bl = (1 - ei) * 16; break;
      case 'fade': op = ei; break;
    }
    if (po > 0) { op *= 1 - po; tr += ` scale(${1 - po * .06})`; bl += po * 10; }
    a.e.style.opacity = op; a.e.style.transform = a.base + ' ' + tr; a.e.style.filter = bl > .3 ? `blur(${bl.toFixed(1)}px)` : 'none';
  }
  for (const h of HOOKS) if (t >= h.t0 && t <= h.t1) h.f(t);
  drawBG(t); drawFX(t);
}
window.renderAt = renderAt;
