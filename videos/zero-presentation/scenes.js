// ================== TIMELINE ==================
SK.push([0, 960, 540, 0, 0], [.4, 960, 540, 16, .9], [2.55, 960, 540, 44, 1], [2.9, 960, 560, 5, 1], [3.3, 960, 610, 250, 1], [5.85, 960, 610, 262, 1],
  [6.55, 540, 600, 215, 1], [10.75, 540, 600, 222, 1], [11.35, 960, 470, 165, 1], [15.9, 960, 470, 172, 1], [16.5, 960, 335, 118, 1], [20.45, 960, 335, 122, 1],
  [21.0, 960, 600, 150, .3], [27.0, 960, 600, 150, .3], [27.6, 1785, 115, 52, .95], [35.6, 1785, 115, 52, .95], [36.25, 960, 560, 160, 1], [40.85, 960, 560, 168, 1],
  [41.4, 960, 600, 210, .2], [45.2, 960, 600, 210, .2], [45.8, 960, 315, 112, 1], [52.75, 960, 315, 118, 1], [53.35, 960, 560, 92, .85], [60.45, 960, 560, 95, .85],
  [61.05, 960, 575, 225, 1], [66.6, 960, 575, 236, 1]);

const END = CUES.end;
function header(sc, t0, t1, num, title, sub) {
  const h = el(sc, 'abs hdr', { left: '90px', top: '58px' }, `<div class="num">${num}</div><div><div class="htitle grad">${title}</div><div class="hsub">${sub}</div></div>`);
  anim(h, t0, t1, 'left', { dist: 90, sfx: 'whoosh' });
}
function wave(parent, n, w, h, colorA, colorB) {
  const box = el(parent, 'abs', { width: w + 'px', height: h + 'px' }); const bars = [];
  for (let i = 0; i < n; i++) { const b = el(box, 'abs', { left: (i * w / n) + 'px', width: (w / n * .55) + 'px', top: '50%', borderRadius: '4px', background: `linear-gradient(180deg,${colorA},${colorB})`, boxShadow: `0 0 8px ${colorA}` }); bars.push(b); }
  box.update = (t, amp = 1) => bars.forEach((b, i) => { const v = (.15 + .85 * Math.abs(Math.sin(i * .55 + t * 7) * Math.sin(i * .21 - t * 3.3))) * amp * Math.sin(Math.PI * (i + .5) / n); const hh = Math.max(3, v * h); b.style.height = hh + 'px'; b.style.marginTop = (-hh / 2) + 'px'; });
  return box;
}
function typeText(e, txt, t, t0, t1) { const n = Math.round(txt.length * P(t, t0, t1)); e.textContent = txt.slice(0, n); }

// ---------- S1 : hook ----------
{
  const s = scene(0, 3.0, .06);
  const words = [['Et', 0], ['si', .5], ['une', .64, 1], ['seule', .9, 1], ['phrase', 1.08, 1], ['suffisait', 1.4], ['pour', 1.84], ['tout', 2.0, 1], ['faire', 2.14, 1], ['?', 2.3]];
  const box = el(s, 'abs', { left: '0', right: '0', top: '360px', textAlign: 'center', fontWeight: 900, fontSize: '96px', lineHeight: '124px', letterSpacing: '-1px' });
  words.forEach(([w, tt, hl], i) => {
    const sp = document.createElement('span'); sp.style.display = 'inline-block'; sp.style.margin = '0 14px'; sp.textContent = w;
    if (hl) { sp.className = 'gradc'; }
    else sp.style.textShadow = '0 0 30px rgba(168,85,247,.6)';
    box.appendChild(sp); if (i === 4) box.appendChild(document.createElement('br'));
    anim(sp, Math.max(0.05, tt + .32), 2.95, 'up', { dist: 40, d: .35, od: .25 });
  });
  const wv = wave(s, 70, 900, 90, '#f0abfc', '#7c3aed'); wv.style.left = '510px'; wv.style.top = '680px';
  anim(wv, .3, 2.95, 'fade', { d: .5 });
  hook(0, 3, t => wv.update(t, .4 + .6 * Math.abs(Math.sin(t * 3))));
  sfx(0, 'rise_long');
}
FLASHES.push({ t0: 2.86, up: .1, down: .55, c: '255,240,255', a: .95 });
sfx(2.9, 'impact', 1.2);

// ---------- S2 : ZERO reveal ----------
{
  const s = scene(2.95, 5.95, .05);
  const ttl = el(s, 'abs orb', { left: '0', right: '0', top: '40px', textAlign: 'center', fontWeight: 900, fontSize: '170px', letterSpacing: '38px', paddingLeft: '38px' });
  'ZERO'.split('').forEach((ch, i) => { const sp = document.createElement('span'); sp.className = 'grad'; sp.style.display = 'inline-block'; sp.style.filter = 'drop-shadow(0 0 22px rgba(192,132,252,.85))'; sp.textContent = ch; ttl.appendChild(sp); anim(sp, 3.2 + i * .09, 5.95, 'zoom', { d: .45 }); });
  const sub = el(s, 'abs orb', { left: '0', right: '0', top: '250px', textAlign: 'center', fontWeight: 500, fontSize: '36px', letterSpacing: '16px', color: '#e9d5ff', textShadow: '0 0 18px rgba(168,85,247,.9)' });
  anim(sub, 4.1, 5.95, 'up', { d: .5 });
  hook(4.1, 5.95, t => typeText(sub, "L'ASSISTANT IA ULTIME", t, 4.1, 4.9));
  const pill = el(s, 'abs glass chip', { left: '50%', top: '930px', fontSize: '28px', fontWeight: 600, padding: '14px 34px' }, `${ic('sparkles', 30, '#f0abfc')} <span>Une seule IA. Toutes tes tâches.</span>`);
  anim(pill, 4.6, 5.95, 'up', { base: 'translateX(-50%)', d: .5 });
}

// ---------- S3 : Intelligence ----------
{
  const t0 = 5.95, t1 = 10.85, s = scene(t0, t1);
  header(s, t0, t1, '01', 'INTELLIGENCE & RAISONNEMENT', 'Il pense comme toi… en beaucoup plus rapide.');
  const rows = [['search', 'ANALYSE', 'Il lit, observe et récupère les bonnes infos', 6.38], ['brain-circuit', 'COMPREND', 'Il saisit le contexte et ton intention', 7.16], ['list-checks', 'PLANIFIE', 'Il découpe la mission en étapes claires', 7.94], ['circle-check', 'RÉSOUT', 'Il exécute et te livre le résultat', 8.86]];
  const R = rows.map(([icn, ttl, desc, tt], i) => {
    const y = 228 + i * 150;
    const r = el(s, 'abs glass', { left: '960px', top: y + 'px', width: '840px', height: '128px', display: 'flex', alignItems: 'center', gap: '26px', padding: '0 28px', boxSizing: 'border-box' },
      `<div class="ibox" style="width:84px;height:84px;flex:none">${ic(icn, 46)}</div><div style="flex:1"><div class="orb" style="font-size:34px;font-weight:800;letter-spacing:3px">${ttl}</div><div style="font-size:23px;color:#d4c6ff;margin-top:6px">${desc}</div></div><div class="ok" style="width:54px;height:54px;border-radius:50%;display:flex;align-items:center;justify-content:center;background:rgba(34,197,94,.2);border:2px solid #4ade80;box-shadow:0 0 18px rgba(74,222,128,.7);opacity:0">${ic('check', 32, '#bbf7d0', 3)}</div>`);
    anim(r, tt, t1, 'right', { dist: 120, sfx: 'pop' });
    return { r, y, tt, ok: r.querySelector('.ok') };
  });
  const cx = el(s, 'abs chip glass gr', { left: '960px', top: '842px', fontSize: '24px' }, `${ic('zap', 28, '#bbf7d0')}<span>Même les tâches les plus complexes</span>`);
  anim(cx, 9.4, t1, 'up', { sfx: 'ding' });
  hook(t0, t1, t => {
    R.forEach((o, i) => {
      const nxt = R[i + 1] ? R[i + 1].tt : 9.3;
      const active = t >= o.tt && t < nxt + .05;
      o.r.style.borderColor = active ? 'rgba(240,171,252,1)' : 'rgba(168,85,247,.5)';
      o.r.style.boxShadow = active ? '0 0 46px rgba(217,70,239,.65), inset 0 0 30px rgba(217,70,239,.25)' : '';
      o.ok.style.opacity = t > nxt - .05 ? 1 : 0;
      if (t >= o.tt) { const [sx, sy, sr] = sphereAt(t); BEAMS.push({ x1: sx + sr * .9, y1: sy, x2: 960, y2: o.y + 64, a: active ? 1 : .35, bend: .3, grow: eo(P(t, o.tt, o.tt + .4)), c: active ? '240,171,252' : '139,92,246' }); }
    });
  });
}

// ---------- S4 : Voice ----------
{
  const t0 = 10.85, t1 = 16.0, s = scene(t0, t1);
  header(s, t0, t1, '02', 'VOIX & INTERACTION NATURELLE', 'Tu parles. Il comprend. Il agit.');
  const pill = el(s, 'abs glass', { left: '50%', top: '700px', width: '1000px', height: '130px', borderRadius: '999px', display: 'flex', alignItems: 'center', gap: '28px', padding: '0 36px', boxSizing: 'border-box' },
    `<div class="ibox" style="width:82px;height:82px;border-radius:50%;flex:none">${ic('mic', 44)}</div><div style="font-size:46px;font-weight:600;white-space:nowrap">Dis simplement : « <span class="zw orb" style="font-weight:900;display:inline-block">ZERO</span> … »</div>`);
  const pw = wave(pill, 26, 210, 70, '#f472b6', '#a855f7'); pw.style.right = '40px'; pw.style.top = '30px';
  anim(pill, 11.0, t1, 'up', { base: 'translateX(-50%)', sfx: 'whoosh' });
  const zw = pill.querySelector('.zw');
  const ub = el(s, 'abs glass cy', { left: '120px', top: '300px', width: '600px', padding: '26px 30px', boxSizing: 'border-box', borderRadius: '26px 26px 26px 6px' },
    `<div style="display:flex;gap:12px;align-items:center;color:#a5f3fc;font-size:20px;font-weight:700;letter-spacing:1px">${ic('mic', 24, '#a5f3fc')} TOI</div><div style="font-size:30px;font-weight:600;margin-top:10px;line-height:40px">« ZERO, résume mes mails et organise ma journée. »</div>`);
  anim(ub, 12.5, t1, 'left', { dist: 80, sfx: 'blip' });
  const zb = el(s, 'abs glass', { left: '1200px', top: '400px', width: '600px', padding: '26px 30px', boxSizing: 'border-box', borderRadius: '26px 26px 6px 26px' },
    `<div style="display:flex;gap:12px;align-items:center;color:#f0abfc;font-size:20px;font-weight:700;letter-spacing:1px">${ic('sparkles', 24, '#f0abfc')} ZERO</div><div class="zt" style="font-size:30px;font-weight:600;margin-top:10px;line-height:40px;min-height:80px"></div>`);
  anim(zb, 13.9, t1, 'right', { dist: 80, sfx: 'blip' });
  const zt = zb.querySelector('.zt');
  const rt = el(s, 'abs chip glass gr', { left: '1200px', top: '600px', fontSize: '26px' }, `${ic('zap', 30, '#bbf7d0')}<span>Réponse en temps réel</span>`);
  anim(rt, 15.1, t1, 'pop', { sfx: 'ding' });
  hook(t0, t1, t => {
    pw.update(t, t > 11 ? .9 : .2);
    const k = P(t, 11.6, 11.8) * (1 - P(t, 12.2, 12.6));
    zw.style.transform = `scale(${1 + .25 * k})`; zw.style.color = k > .05 ? '#f0abfc' : '#fff'; zw.style.textShadow = `0 0 ${30 * k}px #e879f9`;
    if (t < 14.35) zt.innerHTML = '<span style="color:#c4b5fd;letter-spacing:6px">● ● ●</span>'.replace(/●/g, (m, i) => `<span style="opacity:${.3 + .7 * Math.abs(Math.sin(t * 6 + i))}">●</span>`);
    else typeText(zt, "C'est fait ✓ 3 mails urgents, ta journée est planifiée.", t, 14.35, 15.2);
    const [sx, sy, sr] = sphereAt(t);
    if (t > 12.6) BEAMS.push({ x1: 720, y1: 380, x2: sx - sr, y2: sy, a: .8, bend: -.2, c: '103,232,249', grow: eo(P(t, 12.6, 13)) });
    if (t > 14.0) BEAMS.push({ x1: sx + sr, y1: sy, x2: 1200, y2: 480, a: .9, bend: -.2, grow: eo(P(t, 14, 14.4)) });
  });
}

// ---------- S5 : Remote control ----------
{
  const t0 = 16.0, t1 = 20.55, s = scene(t0, t1);
  header(s, t0, t1, '03', 'REMOTE CONTROL COMPLET', 'Ton PC, ton téléphone, tes applis — à distance.');
  // monitor
  const mon = el(s, 'abs', { left: '200px', top: '500px', width: '560px', height: '400px' });
  el(mon, 'abs', { left: '0', top: '0', width: '560px', height: '330px', borderRadius: '16px', border: '10px solid #1b1640', boxSizing: 'border-box', background: 'linear-gradient(135deg,#1e3a8a,#312e81 50%,#581c87)', boxShadow: '0 0 40px rgba(99,102,241,.6)', overflow: 'hidden' },
    `<div style="position:absolute;left:30px;top:26px;width:250px;height:150px;border-radius:10px;background:rgba(15,10,40,.85);border:1px solid rgba(168,85,247,.6)"><div style="height:22px;background:rgba(124,58,237,.5);border-radius:10px 10px 0 0"></div><div style="margin:14px;height:10px;width:70%;background:#a78bfa;border-radius:5px;opacity:.6"></div><div style="margin:14px;height:10px;width:50%;background:#67e8f9;border-radius:5px;opacity:.6"></div></div><div style="position:absolute;right:30px;top:60px;width:200px;height:170px;border-radius:10px;background:rgba(15,10,40,.85);border:1px solid rgba(34,211,238,.6)"><div style="height:22px;background:rgba(8,145,178,.5);border-radius:10px 10px 0 0"></div></div><div style="position:absolute;left:0;right:0;bottom:0;height:30px;background:rgba(10,8,30,.85);display:flex;align-items:center;justify-content:center;gap:12px">${winlogo(16)}<span style="width:16px;height:16px;border-radius:4px;background:#a855f7"></span><span style="width:16px;height:16px;border-radius:4px;background:#22d3ee"></span></div><div class="cur" style="position:absolute;left:100px;top:100px">${ic('mouse-pointer-2', 34, '#fff', 2)}</div><div class="rip" style="position:absolute;width:40px;height:40px;border-radius:50%;border:3px solid #f0abfc;opacity:0"></div>`);
  el(mon, 'abs', { left: '250px', top: '330px', width: '60px', height: '44px', background: 'linear-gradient(#2a2360,#151133)' });
  el(mon, 'abs', { left: '180px', top: '370px', width: '200px', height: '14px', borderRadius: '8px', background: '#2a2360', boxShadow: '0 0 20px rgba(139,92,246,.5)' });
  const ml = el(mon, 'abs chip glass', { left: '50%', top: '400px', transform: 'translateX(-50%)', fontSize: '24px', whiteSpace: 'nowrap' }, `${winlogo(26)} PC`);
  anim(mon, 16.75, t1, 'up', { dist: 80, sfx: 'pop' });
  const cur = mon.querySelector('.cur'), rip = mon.querySelector('.rip');
  // phone
  const ph = el(s, 'abs', { left: '900px', top: '470px', width: '200px', height: '380px', borderRadius: '30px', border: '8px solid #1b1640', boxSizing: 'border-box', background: 'radial-gradient(circle at 50% 38%,rgba(232,121,249,.8),rgba(76,29,149,.6) 30%,#0b0820 65%)', boxShadow: '0 0 40px rgba(168,85,247,.6)', overflow: 'hidden' },
    `<div class="orb" style="position:absolute;bottom:90px;width:100%;text-align:center;font-size:22px;font-weight:800;letter-spacing:5px">ZERO</div><div class="nt" style="position:absolute;left:10px;right:10px;top:16px;padding:8px 10px;border-radius:12px;background:rgba(255,255,255,.14);font-size:13px;font-weight:600">✓ Tâche lancée à distance</div>`);
  const pl = el(s, 'abs chip glass', { left: '1000px', top: '868px', fontSize: '24px', whiteSpace: 'nowrap' }, `${br('android', 26, '#4ade80')} Téléphone`);
  anim(ph, 17.45, t1, 'up', { dist: 80, sfx: 'pop' }); anim(pl, 17.55, t1, 'up', { base: 'translateX(-50%)' });
  const nt = ph.querySelector('.nt');
  // apps grid
  const apps = [[br('tiktok', 50, '#fff'), '#111'], [ic('clapperboard', 50, '#fff'), '#0f172a'], [br('github', 50, '#fff'), '#1f2937'], [br('docker', 50, '#60a5fa'), '#0c1a3a'], [ic('folder', 50, '#fde68a'), '#3b2a06'], [ic('code', 50, '#a5f3fc'), '#082f49']];
  const AP = apps.map(([svg, bgc], i) => { const a = el(s, 'abs', { left: (1260 + (i % 3) * 150) + 'px', top: (530 + Math.floor(i / 3) * 150) + 'px', width: '124px', height: '124px', borderRadius: '30px', background: bgc, border: '1.5px solid rgba(168,85,247,.7)', boxShadow: '0 0 26px rgba(139,92,246,.5)', display: 'flex', alignItems: 'center', justifyContent: 'center' }, svg); anim(a, 18.5 + i * .08, t1, 'pop', { d: .45 }); return a; });
  sfx(18.5, 'pop');
  const al = el(s, 'abs chip glass', { left: '1485px', top: '868px', fontSize: '24px', whiteSpace: 'nowrap' }, `${ic('layers', 26)} Toutes tes applis`);
  anim(al, 18.7, t1, 'up', { base: 'translateX(-50%)' });
  const rd = el(s, 'abs chip glass cy', { left: '1160px', top: '300px', fontSize: '28px' }, `${ic('wifi', 32, '#a5f3fc')}<span class="orb" style="letter-spacing:4px;font-size:24px">À DISTANCE</span>`);
  anim(rd, 19.3, t1, 'pop', { sfx: 'ding' });
  hook(t0, t1, t => {
    const u = (t - 16.8) * .9, x = 100 + 300 * (.5 + .5 * Math.sin(u * 1.6)), y = 100 + 120 * (.5 + .5 * Math.sin(u * 2.3 + 1));
    cur.style.left = x + 'px'; cur.style.top = y + 'px';
    const ck = ((t - 16.8) % 1.1) / 1.1; rip.style.left = (x - 14) + 'px'; rip.style.top = (y - 14) + 'px'; rip.style.opacity = ck < .4 ? 1 - ck / .4 : 0; rip.style.transform = `scale(${.4 + ck * 2})`;
    nt.style.transform = `translateY(${-60 * (1 - eo(P(t, 18, 18.5)))}px)`;
    const [sx, sy, sr] = sphereAt(t);
    if (t > 16.8) BEAMS.push({ x1: sx - sr * .7, y1: sy + sr * .7, x2: 480, y2: 505, a: 1, bend: .25, grow: eo(P(t, 16.8, 17.3)) });
    if (t > 17.5) BEAMS.push({ x1: sx, y1: sy + sr, x2: 1000, y2: 475, a: 1, grow: eo(P(t, 17.5, 17.9)), c: '103,232,249' });
    if (t > 18.5) BEAMS.push({ x1: sx + sr * .7, y1: sy + sr * .7, x2: 1410, y2: 525, a: 1, bend: -.25, grow: eo(P(t, 18.5, 18.9)), c: '244,114,182' });
  });
}

// ---------- S6 : Creation ----------
{
  const t0 = 20.55, t1 = 27.1, s = scene(t0, t1);
  header(s, t0, t1, '04', 'CRÉATION & PRODUCTION', 'Il crée tes contenus. Toi, tu publies.');
  const items = [['file-text', 'Scripts', 20.78], ['image', 'Images', 21.38], ['video', 'Vidéos', 22.12], ['audio-waveform', 'Voix off', 22.82], ['scissors', 'Montages CapCut', 23.68]];
  const C = items.map(([icn, ttl, tt], i) => {
    const c = el(s, 'abs glass', { left: (121 + i * 340) + 'px', top: '235px', width: '318px', height: '300px', padding: '22px', boxSizing: 'border-box' },
      `<div style="display:flex;align-items:center;gap:14px"><div class="ibox" style="width:58px;height:58px;border-radius:14px">${ic(icn, 32)}</div><div style="font-size:27px;font-weight:800">${ttl}</div></div><div class="ct" style="position:absolute;left:22px;right:22px;top:104px;bottom:22px;border-radius:14px;overflow:hidden;background:rgba(5,3,20,.7);border:1px solid rgba(168,85,247,.35)"></div>`);
    anim(c, tt, t1, 'up', { dist: 90, sfx: 'pop' }); return c.querySelector('.ct');
  });
  // content 1: script
  C[0].innerHTML = `<div class="mono st" style="padding:14px;font-size:16px;line-height:24px;color:#e9d5ff;white-space:pre-wrap"></div>`;
  const st = C[0].querySelector('.st');
  // 2: image
  C[1].innerHTML = `<div style="position:absolute;inset:0;background:linear-gradient(180deg,#f472b6 0%,#a855f7 45%,#1e1b4b 100%)"></div><div style="position:absolute;left:50%;top:30%;width:60px;height:60px;margin-left:-30px;border-radius:50%;background:#fde68a;box-shadow:0 0 40px #fde68a"></div><svg style="position:absolute;bottom:0;left:0" width="274" height="110" viewBox="0 0 274 110"><path d="M0 110 L60 40 L110 85 L170 20 L274 110Z" fill="#1e1b4b"/><path d="M0 110 L80 70 L140 100 L210 60 L274 110Z" fill="#0b0820"/></svg><div style="position:absolute;right:10px;top:10px">${ic('sparkles', 30, '#fff')}</div>`;
  // 3: video
  C[2].innerHTML = `<div style="position:absolute;inset:0;background:linear-gradient(135deg,#0e7490,#4c1d95)"></div><div style="position:absolute;left:50%;top:42%;transform:translate(-50%,-50%);width:70px;height:70px;border-radius:50%;background:rgba(255,255,255,.2);border:2px solid #fff;display:flex;align-items:center;justify-content:center">${ic('play', 34, '#fff', 2.4)}</div><div style="position:absolute;left:14px;right:14px;bottom:16px;height:6px;border-radius:3px;background:rgba(255,255,255,.25)"><div class="vp" style="height:100%;width:0;border-radius:3px;background:#f0abfc"></div></div>`;
  const vp = C[2].querySelector('.vp');
  // 4: voice
  const vw = wave(C[3], 22, 250, 120, '#67e8f9', '#a855f7'); vw.style.left = '12px'; vw.style.top = '24px';
  // 5: timeline
  C[4].innerHTML = [0, 1, 2].map(r => `<div style="position:absolute;left:10px;right:10px;top:${18 + r * 52}px;height:38px;display:flex;gap:5px">${[...Array(4)].map((_, k) => `<div style="flex:${1 + ((r + k) % 3)};border-radius:6px;background:${['#a855f7', '#22d3ee', '#f472b6'][r]};opacity:${.55 + .15 * k}"></div>`).join('')}</div>`).join('') + `<div class="ph" style="position:absolute;top:8px;bottom:8px;width:3px;background:#fff;box-shadow:0 0 10px #fff"></div>`;
  const phd = C[4].querySelector('.ph');
  // viral panel
  const vr = el(s, 'abs glass', { left: '310px', top: '590px', width: '1300px', height: '320px', boxSizing: 'border-box', padding: '34px 44px', borderColor: 'rgba(244,114,182,.8)', boxShadow: '0 0 50px rgba(236,72,153,.45), inset 0 0 30px rgba(236,72,153,.15)' },
    `<div style="display:flex;align-items:center;gap:20px"><div class="ibox" style="width:76px;height:76px;border-color:#f472b6">${br('tiktok', 40, '#fff')}</div><div class="orb" style="font-size:52px;font-weight:900;letter-spacing:4px;background:linear-gradient(90deg,#fbcfe8,#f472b6,#a855f7);-webkit-background-clip:text;color:transparent">CONTENUS VIRAUX</div></div>
     <div style="display:flex;gap:60px;margin-top:38px;font-size:22px;color:#e9d5ff">
       <div><div style="display:flex;gap:12px;align-items:center">${ic('eye', 30, '#f9a8d4')} vues</div><div class="c1 orb" style="font-size:60px;font-weight:800;margin-top:6px">0</div></div>
       <div><div style="display:flex;gap:12px;align-items:center">${ic('heart', 30, '#f9a8d4')} likes</div><div class="c2 orb" style="font-size:60px;font-weight:800;margin-top:6px">0</div></div>
       <div><div style="display:flex;gap:12px;align-items:center">${ic('trending-up', 30, '#f9a8d4')} abonnés</div><div class="c3 orb" style="font-size:60px;font-weight:800;margin-top:6px">0</div></div>
     </div>
     <svg style="position:absolute;right:44px;bottom:40px" width="380" height="190" viewBox="0 0 380 190"><defs><linearGradient id="vg" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#f472b6" stop-opacity=".5"/><stop offset="1" stop-color="#f472b6" stop-opacity="0"/></linearGradient></defs><path class="va" d="M0 180 C60 175 100 168 150 150 S240 110 280 70 S350 20 380 8 L380 190 L0 190Z" fill="url(#vg)"/><path class="vl" d="M0 180 C60 175 100 168 150 150 S240 110 280 70 S350 20 380 8" fill="none" stroke="#f9a8d4" stroke-width="5" stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1" style="filter:drop-shadow(0 0 8px #f472b6)"/></svg>`);
  anim(vr, 24.85, t1, 'up', { dist: 90, sfx: 'whoosh' });
  sfx(25.0, 'riser_short');
  const [c1, c2, c3] = ['.c1', '.c2', '.c3'].map(q => vr.querySelector(q)); const vl = vr.querySelector('.vl'), va = vr.querySelector('.va');
  const fmt = (v, d) => v >= 1e6 ? (v / 1e6).toFixed(1).replace('.', ',') + ' M' : v >= 1e3 ? Math.round(v / 1e3) + ' K' : Math.round(v) + '';
  hook(t0, t1, t => {
    typeText(st, 'HOOK :\n« Personne ne te dit\nça sur l\'argent… »\n\nCTA : abonne-toi ✓', t, 20.9, 22.3);
    vp.style.width = (100 * ((t - 22.1) % 2.5) / 2.5) + '%';
    vw.update(t, .9);
    phd.style.left = (12 + 240 * (((t - 23.6) / 2.2) % 1)) + 'px';
    const k = eo(P(t, 25.0, 26.8));
    c1.textContent = fmt(2.4e6 * k); c2.textContent = fmt(318e3 * k); c3.textContent = '+' + fmt(52e3 * k);
    vl.style.strokeDashoffset = 1 - k; va.style.opacity = k;
  });
}

// ---------- S7/S8 : Example in action ----------
{
  const t0 = 27.1, t1 = 35.75, s = scene(t0, t1, .025);
  const hd = el(s, 'abs glass chip', { left: '70px', top: '60px', fontSize: '30px', padding: '14px 28px' }, `${ic('square-play', 36, '#f0abfc')}<span class="orb" style="font-weight:800;letter-spacing:3px">EXEMPLE EN ACTION</span>`);
  anim(hd, 27.15, t1, 'left', { dist: 80, sfx: 'whoosh' });
  const vb = el(s, 'abs glass cy', { left: '650px', top: '48px', width: '1060px', height: '96px', borderRadius: '999px', display: 'flex', alignItems: 'center', gap: '20px', padding: '0 30px', boxSizing: 'border-box' },
    `<div class="ibox" style="width:62px;height:62px;border-radius:50%;flex:none;border-color:#67e8f9">${ic('mic', 34, '#cffafe')}</div><div class="qt" style="font-size:26px;font-weight:600;white-space:nowrap;overflow:hidden"></div>`);
  anim(vb, 28.3, t1, 'down', { dist: 40, sfx: 'blip' });
  const qt = vb.querySelector('.qt');
  // CapCut-like window
  const win = el(s, 'abs', { left: '230px', top: '190px', width: '1460px', height: '760px', borderRadius: '20px', background: 'linear-gradient(180deg,#120f26,#0a0818)', border: '1.5px solid rgba(168,85,247,.7)', boxShadow: '0 0 60px rgba(124,58,237,.5)', overflow: 'hidden' });
  el(win, 'abs', { left: '0', right: '0', top: '0', height: '58px', background: '#16122e', borderBottom: '1px solid rgba(168,85,247,.35)', display: 'flex', alignItems: 'center', gap: '14px', padding: '0 22px', fontWeight: 800, fontSize: '24px' },
    `${ic('clapperboard', 30, '#fff', 2)}<span>CapCut</span><span style="margin-left:auto;display:flex;gap:10px"><i style="width:14px;height:14px;border-radius:50%;background:#64748b;display:block"></i><i style="width:14px;height:14px;border-radius:50%;background:#64748b;display:block"></i><i style="width:14px;height:14px;border-radius:50%;background:#64748b;display:block"></i></span>`);
  el(win, 'abs', { left: '0', top: '58px', bottom: '0', width: '230px', background: '#0e0b20', borderRight: '1px solid rgba(168,85,247,.25)', padding: '24px 20px', boxSizing: 'border-box', fontSize: '20px', color: '#a1a1c2', lineHeight: '54px' },
    `<div style="color:#fff;font-weight:700">▣ Accueil</div><div style="color:#f0abfc;font-weight:700">▣ Mes projets</div><div>▣ Modèles</div><div>▣ Espace cloud</div><div style="position:absolute;bottom:24px" class="trw">${ic('trash-2', 26, '#a1a1c2')} Corbeille <b class="tc" style="color:#4ade80"></b></div>`);
  const tc = win.querySelector('.tc'), trw = win.querySelector('.trw');
  el(win, 'abs', { left: '270px', top: '84px', fontSize: '28px', fontWeight: 800 }, `Mes projets <span class="pc" style="color:#a78bfa">(12)</span>`);
  const pc = win.querySelector('.pc');
  const empty = el(win, 'abs', { left: '230px', right: '0', top: '330px', textAlign: 'center', fontSize: '28px', color: '#6b6b8f', fontWeight: 600, opacity: 0 }, 'Aucun projet — tout est rangé ✓');
  const cols = ['#a855f7,#ec4899', '#06b6d4,#3b82f6', '#f59e0b,#ef4444', '#10b981,#06b6d4', '#8b5cf6,#3b82f6', '#ec4899,#f59e0b'];
  const TH = [...Array(12)].map((_, i) => {
    const x = 270 + (i % 6) * 192, y = 150 + Math.floor(i / 6) * 230;
    const th = el(win, 'abs', { left: x + 'px', top: y + 'px', width: '172px' },
      `<div style="height:112px;border-radius:12px;background:linear-gradient(135deg,${cols[i % 6]});position:relative;box-shadow:0 6px 20px rgba(0,0,0,.4)"><div class="ck" style="position:absolute;right:8px;top:8px;width:36px;height:36px;border-radius:9px;background:#22c55e;display:flex;align-items:center;justify-content:center;box-shadow:0 0 14px #4ade80;opacity:0">${ic('check', 26, '#fff', 3.2)}</div></div><div style="font-size:17px;color:#d4d4f0;margin-top:8px;font-weight:600">Projet ${String(i + 1).padStart(2, '0')}</div><div style="font-size:14px;color:#6b6b8f">Vidéo · 0:${15 + i * 3}</div>`);
    return { th, x, y, ck: th.querySelector('.ck') };
  });
  // timeline strip
  el(win, 'abs', { left: '270px', right: '40px', bottom: '40px', height: '150px', borderRadius: '14px', background: 'rgba(30,24,64,.6)', border: '1px solid rgba(168,85,247,.25)' },
    [0, 1, 2].map(r => `<div style="position:absolute;left:20px;right:20px;top:${18 + r * 42}px;height:30px;display:flex;gap:6px">${[...Array(7)].map((_, k) => `<div style="flex:${1 + ((r * 3 + k) % 4)};border-radius:6px;background:${['#7c3aed', '#0891b2', '#db2777'][r]};opacity:.55"></div>`).join('')}</div>`).join(''));
  anim(win, 28.95, t1, 'zoom', { d: .55, sfx: 'whoosh' });
  // analysis modal
  const md = el(s, 'abs glass', { left: '50%', top: '430px', width: '560px', height: '200px', boxSizing: 'border-box', padding: '30px', textAlign: 'center', background: 'rgba(16,12,40,.92)' },
    `<div style="display:flex;align-items:center;justify-content:center;gap:18px"><svg class="sp" width="54" height="54" viewBox="0 0 50 50"><circle cx="25" cy="25" r="20" fill="none" stroke="rgba(168,85,247,.25)" stroke-width="5"/><path d="M25 5 A20 20 0 0 1 45 25" fill="none" stroke="#e879f9" stroke-width="5" stroke-linecap="round"/></svg><div class="mt" style="font-size:32px;font-weight:800">Analyse des projets…</div></div><div style="margin:26px auto 0;width:440px;height:10px;border-radius:5px;background:rgba(255,255,255,.12)"><div class="mb" style="height:100%;width:0;border-radius:5px;background:linear-gradient(90deg,#a855f7,#22d3ee);box-shadow:0 0 12px #a855f7"></div></div><div class="ms" style="margin-top:16px;font-size:22px;color:#c4b5fd">0 projet détecté</div>`);
  anim(md, 31.35, 33.0, 'pop', { base: 'translateX(-50%)', d: .4, od: .25, sfx: 'blip' });
  const sp = md.querySelector('.sp'), mt = md.querySelector('.mt'), mb = md.querySelector('.mb'), ms = md.querySelector('.ms');
  // success
  const ok = el(s, 'abs glass gr', { left: '50%', top: '390px', width: '760px', height: '250px', boxSizing: 'border-box', padding: '34px 40px', display: 'flex', alignItems: 'center', gap: '34px' },
    `<div style="width:130px;height:130px;flex:none;border-radius:50%;background:radial-gradient(circle,#4ade80,#16a34a);display:flex;align-items:center;justify-content:center;box-shadow:0 0 50px #4ade80">${ic('check', 84, '#fff', 3.4)}</div><div><div style="font-size:52px;font-weight:900;color:#dcfce7">Mission terminée</div><div style="font-size:28px;color:#bbf7d0;margin-top:10px;font-weight:600">12 projets déplacés dans la corbeille.</div></div>`);
  anim(ok, 33.45, t1, 'pop', { base: 'translateX(-50%)', d: .5 });
  sfx(33.45, 'success', 1.1);
  BURSTS.push({ x: 960, y: 515, t0: 33.45, dur: 1.3, c: '74,222,128', n: 80, r0: 150 });
  FLASHES.push({ t0: 33.42, up: .06, down: .4, c: '180,255,200', a: .35 });
  const tm = el(s, 'abs chip glass', { left: '50%', top: '680px', fontSize: '28px' }, `${ic('timer', 32, '#f0abfc')}<span>En quelques secondes — sans toucher ta souris</span>`);
  anim(tm, 34.5, t1, 'up', { base: 'translateX(-50%)', sfx: 'ding' });
  const trash = { x: 230 + 60, y: 190 + 700 }; // window-relative to sidebar trash
  hook(t0, t1, t => {
    typeText(qt, '« ZERO, ouvre CapCut et mets tous mes projets dans la corbeille. »', t, 28.4, 31.3);
    sp.style.transform = `rotate(${t * 520}deg)`;
    mb.style.width = (100 * eo(P(t, 31.4, 32.4))) + '%';
    const det = Math.round(12 * P(t, 31.6, 32.4));
    if (t < 32.0) { mt.textContent = 'Analyse des projets…'; ms.textContent = det + (det > 1 ? ' projets détectés' : ' projet détecté'); }
    else { mt.textContent = '12 projets détectés'; ms.textContent = 'Déplacement vers la corbeille…'; }
    TH.forEach((o, i) => {
      o.ck.style.opacity = t > 32.0 + i * .06 ? 1 : 0;
      o.ck.style.transform = `scale(${t > 32.0 + i * .06 ? lerp(.3, 1, eb(P(t, 32.0 + i * .06, 32.25 + i * .06))) : .3})`;
      const k = eio(P(t, 32.85 + i * .035, 33.35 + i * .035));
      const dx = (20 - o.x) * k, dy = (690 - o.y) * k;
      o.th.style.transform = `translate(${dx}px,${dy}px) scale(${1 - .85 * k}) rotate(${k * (i % 2 ? 25 : -25)}deg)`;
      o.th.style.opacity = 1 - P(t, 33.2 + i * .035, 33.4 + i * .035);
    });
    const n = Math.round(12 * P(t, 32.9, 33.75)); tc.textContent = n ? '(' + n + ')' : ''; pc.textContent = '(' + (12 - n) + ')';
    trw.style.transform = `scale(${1 + .25 * Math.sin(Math.PI * P(t, 32.9, 33.8)) })`; trw.style.color = n ? '#4ade80' : '';
    empty.style.opacity = P(t, 33.6, 34.0);
  });
  [32.0, 32.24, 32.48, 32.72].forEach(x => sfx(x, 'tick', .7));
  sfx(32.9, 'swoosh_down');
}

// ---------- S9 : Multi-IA ----------
{
  const t0 = 35.75, t1 = 40.95, s = scene(t0, t1);
  header(s, t0, t1, '05', 'MULTI-IA & AGENTS', 'Les meilleures IA du monde… dans une seule équipe.');
  const nodes = [
    [br('claude', 70, '#D97757'), 'Claude', 520, 345, 36.9, '217,119,87'],
    [br('openai', 70, '#fff'), 'ChatGPT', 960, 255, 37.8, '16,163,127'],
    [gemini(70), 'Gemini', 1400, 345, 38.78, '96,140,255'],
    [ic('search', 48, '#cffafe'), 'Agent Recherche', 440, 760, 39.6, '103,232,249'],
    [ic('code', 48, '#cffafe'), 'Agent Code', 760, 850, 39.72, '103,232,249'],
    [ic('film', 48, '#cffafe'), 'Agent Montage', 1160, 850, 39.84, '103,232,249'],
    [ic('database', 48, '#cffafe'), 'Agent Data', 1480, 760, 39.96, '103,232,249']];
  const N = nodes.map(([svg, lab, x, y, tt, col], i) => {
    const big = i < 3, sz = big ? 136 : 100;
    const n = el(s, 'abs', { left: x + 'px', top: y + 'px', width: '0', height: '0' },
      `<div style="position:absolute;left:${-sz / 2}px;top:${-sz / 2}px;width:${sz}px;height:${sz}px;border-radius:50%;display:flex;align-items:center;justify-content:center;background:radial-gradient(circle,rgba(${col},.28),rgba(10,8,30,.85) 70%);border:2px solid rgba(${col},.95);box-shadow:0 0 34px rgba(${col},.7)">${svg}</div><div style="position:absolute;left:-160px;width:320px;text-align:center;top:${sz / 2 + 10}px;font-size:${big ? 30 : 22}px;font-weight:800;text-shadow:0 0 12px rgba(0,0,0,.9)">${lab}</div>`);
    anim(n, tt, t1, 'pop', { d: .5, sfx: big ? 'pop' : undefined });
    return { n, x, y, tt, col };
  });
  sfx(39.6, 'blip');
  hook(t0, t1, t => {
    const [sx, sy, sr] = sphereAt(t);
    N.forEach((o, i) => {
      if (t < o.tt) return;
      const dx = o.x - sx, dy = o.y - sy, d = Math.hypot(dx, dy);
      const fx = 6 * Math.sin(t * 1.3 + i), fy = 6 * Math.cos(t * 1.1 + i);
      o.n.querySelector('div').style.transform = `translate(${fx}px,${fy}px)`;
      BEAMS.push({ x1: sx + dx / d * sr, y1: sy + dy / d * sr, x2: o.x - dx / d * (i < 3 ? 70 : 52), y2: o.y - dy / d * (i < 3 ? 70 : 52), a: 1, c: o.col, grow: eo(P(t, o.tt, o.tt + .4)), rev: i % 2 === 1, speed: .9, pulses: 2 });
    });
    // inter-AI links
    if (t > 38.9) { const k = eo(P(t, 38.9, 39.4)); BEAMS.push({ x1: 590, y1: 330, x2: 890, y2: 262, a: .5 * k, bend: .3, c: '192,132,252', pulses: 1 }); BEAMS.push({ x1: 1030, y1: 262, x2: 1330, y2: 330, a: .5 * k, bend: .3, c: '192,132,252', pulses: 1 }); }
  });
}

// ---------- S10 : Projects / files / automation ----------
{
  const t0 = 40.95, t1 = 45.3, s = scene(t0, t1);
  header(s, t0, t1, '06', 'GESTION & AUTOMATISATION', 'Ton business tourne… même quand tu dors.');
  const mk = (x, icn, ttl, tt, col) => { const p = el(s, 'abs glass' + (col || ''), { left: x + 'px', top: '240px', width: '540px', height: '640px', padding: '30px', boxSizing: 'border-box' }, `<div style="display:flex;align-items:center;gap:16px"><div class="ibox" style="width:66px;height:66px">${ic(icn, 38)}</div><div class="orb" style="font-size:30px;font-weight:800;letter-spacing:2px">${ttl}</div></div><div class="bd" style="position:absolute;left:30px;right:30px;top:130px;bottom:30px"></div>`); anim(p, tt, t1, 'up', { dist: 100, sfx: 'pop' }); return p.querySelector('.bd'); };
  const b1 = mk(110, 'calendar-check', 'PROJETS', 41.35), b2 = mk(690, 'folder-open', 'FICHIERS', 42.5, ' cy'), b3 = mk(1270, 'workflow', 'AUTOMATISATION', 43.6);
  const tasks = ['Script de la vidéo TikTok', 'Montage CapCut', 'Publication à 18 h', 'Réponses aux clients', 'Rapport de la semaine'];
  b1.innerHTML = tasks.map((x, i) => `<div style="display:flex;align-items:center;gap:16px;height:70px;font-size:24px;font-weight:600;border-bottom:1px solid rgba(168,85,247,.2)"><div class="tb" style="width:34px;height:34px;border-radius:9px;border:2px solid #a78bfa;display:flex;align-items:center;justify-content:center;flex:none"></div><span class="tl">${x}</span></div>`).join('') + `<div style="margin-top:30px;font-size:20px;color:#c4b5fd">Progression <b class="pp" style="float:right;color:#fff">0 %</b></div><div style="margin-top:10px;height:12px;border-radius:6px;background:rgba(255,255,255,.1)"><div class="pb" style="height:100%;width:0;border-radius:6px;background:linear-gradient(90deg,#a855f7,#4ade80)"></div></div>`;
  const TB = [...b1.querySelectorAll('.tb')], TL = [...b1.querySelectorAll('.tl')], pp = b1.querySelector('.pp'), pb = b1.querySelector('.pb');
  const folders = [['Vidéos', '#a855f7'], ['Factures', '#22d3ee'], ['Clients', '#f472b6']];
  b2.innerHTML = folders.map(([n, c], i) => `<div style="position:absolute;left:${i * 165}px;top:250px;width:140px;text-align:center"><div style="height:110px;display:flex;align-items:center;justify-content:center">${ic('folder', 100, c, 1.4)}</div><div style="font-size:22px;font-weight:700">${n}</div><div class="fc" style="font-size:18px;color:#a5f3fc">0 fichier</div></div>`).join('') +
    [...Array(9)].map((_, i) => `<div class="fl" style="position:absolute;left:${20 + (i % 3) * 150}px;top:${10 + Math.floor(i / 3) * 70}px;width:120px;height:52px;border-radius:10px;background:rgba(255,255,255,.08);border:1px solid ${folders[i % 3][1]};display:flex;align-items:center;gap:8px;padding:0 10px;box-sizing:border-box;font-size:15px;color:#e2e8f0">${ic('file-text', 22, folders[i % 3][1])}${['clip', 'fact', 'client'][i % 3]}_${i + 1}</div>`).join('') +
    `<div style="position:absolute;left:0;right:0;bottom:0;text-align:center;font-size:22px;color:#a5f3fc;font-weight:600" class="fs"></div>`;
  const FL = [...b2.querySelectorAll('.fl')], FC = [...b2.querySelectorAll('.fc')], fs = b2.querySelector('.fs');
  const steps = [['user-plus', 'Nouveau client'], ['file-text', 'Facture envoyée'], ['message-square', 'Email de bienvenue'], ['database', 'CRM mis à jour']];
  b3.innerHTML = steps.map(([i_, n], k) => `<div class="ws" style="display:flex;align-items:center;gap:14px;height:62px;margin-bottom:${k < 3 ? 14 : 0}px;padding:0 16px;border-radius:14px;background:rgba(255,255,255,.05);border:1px solid rgba(168,85,247,.35);font-size:22px;font-weight:600">${ic(ICONS.lucide[i_] ? i_ : 'zap', 28, '#e9d5ff')}<span style="flex:1">${n}</span><div class="tg" style="width:58px;height:30px;border-radius:15px;background:#334155;position:relative"><div class="kn" style="position:absolute;top:3px;left:3px;width:24px;height:24px;border-radius:50%;background:#fff"></div></div></div>`).join('') +
    `<svg style="position:absolute;left:0;bottom:0" width="480" height="150" viewBox="0 0 480 150"><path class="bl" d="M0 140 L80 120 L160 125 L240 90 L320 70 L400 40 L480 10" fill="none" stroke="#4ade80" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1" style="filter:drop-shadow(0 0 8px #4ade80)"/></svg><div class="orb bt" style="position:absolute;right:0;bottom:110px;font-size:30px;font-weight:800;color:#86efac;opacity:0">AUTO ✓</div>`;
  const WS = [...b3.querySelectorAll('.ws')], TG = [...b3.querySelectorAll('.tg')], KN = [...b3.querySelectorAll('.kn')], bl = b3.querySelector('.bl'), bt = b3.querySelector('.bt');
  [41.9, 42.15, 42.4, 42.65, 42.9, 43.9, 44.1, 44.3, 44.5].forEach(x => sfx(x, 'tick', .6));
  hook(t0, t1, t => {
    TB.forEach((b, i) => { const on = t > 41.9 + i * .25; b.style.background = on ? '#22c55e' : ''; b.style.borderColor = on ? '#4ade80' : '#a78bfa'; b.innerHTML = on ? ic('check', 24, '#fff', 3.2) : ''; TL[i].style.opacity = on ? .55 : 1; TL[i].style.textDecoration = on ? 'line-through' : ''; });
    const pr = clamp(Math.floor((t - 41.9) / .25) + 1, 0, 5) / 5; pp.textContent = Math.round(pr * 100) + ' %'; pb.style.width = pr * 100 + '%';
    let cnt = [0, 0, 0];
    FL.forEach((f, i) => { const k = eio(P(t, 42.8 + i * .12, 43.25 + i * .12)); const fx0 = 20 + (i % 3) * 150, fy0 = 10 + Math.floor(i / 3) * 70; const tx = (i % 3) * 165 + 10, ty = 270; f.style.transform = `translate(${(tx - fx0) * k}px,${(ty - fy0) * k}px) scale(${1 - .7 * k})`; f.style.opacity = 1 - P(t, 43.1 + i * .12, 43.3 + i * .12); if (k > .95) cnt[i % 3]++; });
    FC.forEach((c, i) => c.textContent = cnt[i] + (cnt[i] > 1 ? ' fichiers' : ' fichier'));
    fs.textContent = t > 44.2 ? '✓ Tout est rangé automatiquement' : '';
    WS.forEach((w, i) => { const on = t > 43.9 + i * .2; TG[i].style.background = on ? '#22c55e' : '#334155'; KN[i].style.left = on ? '31px' : '3px'; w.style.borderColor = on ? 'rgba(74,222,128,.8)' : ''; });
    bl.style.strokeDashoffset = 1 - eo(P(t, 44.0, 45.0)); bt.style.opacity = P(t, 44.6, 44.9);
  });
}

// ---------- S11 : Devices 24/7 ----------
{
  const t0 = 45.3, t1 = 52.85, s = scene(t0, t1);
  header(s, t0, t1, '07', 'PARTOUT, 24 H / 24', 'PC · Téléphone · Cloud — toujours connecté.');
  const pc = el(s, 'abs', { left: '190px', top: '500px', width: '480px', height: '420px' });
  el(pc, 'abs', { left: '0', top: '0', width: '480px', height: '290px', borderRadius: '14px', border: '10px solid #1b1640', boxSizing: 'border-box', background: 'radial-gradient(circle at 50% 45%,#38bdf8,#1d4ed8 45%,#0b1d5c)', boxShadow: '0 0 40px rgba(56,189,248,.55)', overflow: 'hidden' },
    `<div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center">${winlogo(110, 'rgba(255,255,255,.9)')}</div><div class="off" style="position:absolute;inset:0;background:#020108;opacity:0;display:flex;align-items:center;justify-content:center;flex-direction:column;gap:10px">${ic('power', 54, '#f87171', 2)}<div style="font-size:24px;color:#fca5a5;font-weight:700">PC éteint</div></div><div class="crt" style="position:absolute;left:0;right:0;top:50%;height:0;background:#fff;box-shadow:0 0 30px #fff;opacity:0"></div>`);
  el(pc, 'abs', { left: '210px', top: '290px', width: '60px', height: '40px', background: 'linear-gradient(#2a2360,#151133)' });
  el(pc, 'abs', { left: '150px', top: '326px', width: '180px', height: '14px', borderRadius: '8px', background: '#2a2360' });
  el(pc, 'abs chip glass', { left: '50%', top: '362px', transform: 'translateX(-50%)', whiteSpace: 'nowrap', fontSize: '24px' }, `${winlogo(26)} PC (Windows)`);
  anim(pc, 45.75, t1, 'up', { dist: 80, sfx: 'pop' });
  const off = pc.querySelector('.off'), crt = pc.querySelector('.crt');
  const ph = el(s, 'abs', { left: '870px', top: '480px', width: '180px', height: '340px', borderRadius: '28px', border: '8px solid #1b1640', boxSizing: 'border-box', background: 'radial-gradient(circle at 50% 40%,rgba(232,121,249,.85),rgba(76,29,149,.6) 30%,#0b0820 65%)', boxShadow: '0 0 40px rgba(168,85,247,.6)' }, `<div class="orb" style="position:absolute;bottom:70px;width:100%;text-align:center;font-size:20px;font-weight:800;letter-spacing:4px">ZERO</div>`);
  const pl = el(s, 'abs chip glass', { left: '960px', top: '842px', whiteSpace: 'nowrap', fontSize: '24px' }, `${br('android', 26, '#4ade80')} Téléphone (Android)`);
  anim(ph, 46.6, t1, 'up', { dist: 80, sfx: 'pop' }); anim(pl, 46.65, t1, 'up', { base: 'translateX(-50%)' });
  const cl = el(s, 'abs', { left: '1270px', top: '470px', width: '460px', height: '420px' },
    `<div class="cg" style="position:absolute;left:0;top:0;filter:drop-shadow(0 0 20px #38bdf8)">${ic('cloud', 460, '#7dd3fc', 1.1)}</div>${[0, 1, 2].map(k => `<div style="position:absolute;left:${140 + k * 66}px;top:${170}px;width:52px;height:110px;border-radius:8px;background:linear-gradient(#1e3a8a,#0b1d5c);border:1.5px solid #38bdf8;box-shadow:0 0 14px rgba(56,189,248,.7)">${[0, 1, 2, 3].map(r => `<div class="led" style="margin:10px 8px 0;height:12px;border-radius:3px;background:#22d3ee;opacity:.5"></div>`).join('')}</div>`).join('')}<div class="chip glass" style="position:absolute;left:50%;top:372px;transform:translateX(-50%);white-space:nowrap;font-size:24px">${ic('cloud', 28, '#7dd3fc')} Cloud (24/7)</div>`);
  anim(cl, 47.85, t1, 'up', { dist: 80, sfx: 'pop' });
  const LED = [...cl.querySelectorAll('.led')];
  const b247 = el(s, 'abs orb', { left: '1610px', top: '420px', fontSize: '64px', fontWeight: 900, color: '#e0f2fe', textShadow: '0 0 24px #38bdf8, 0 0 50px #0ea5e9' }, '24/7');
  anim(b247, 48.15, t1, 'pop', { sfx: 'ding' });
  const job = el(s, 'abs glass cy', { left: '1180px', top: '250px', width: '560px', padding: '22px 26px', boxSizing: 'border-box' },
    `<div style="display:flex;align-items:center;gap:12px;font-size:24px;font-weight:800"><span class="dot" style="width:16px;height:16px;border-radius:50%;background:#4ade80;box-shadow:0 0 12px #4ade80"></span>ZERO travaille dans le cloud</div><div class="jt" style="font-size:20px;color:#a5f3fc;margin-top:10px">Montage des vidéos de demain…</div><div style="margin-top:12px;height:10px;border-radius:5px;background:rgba(255,255,255,.1)"><div class="jb" style="height:100%;width:0;border-radius:5px;background:linear-gradient(90deg,#22d3ee,#4ade80)"></div></div>`);
  anim(job, 51.0, t1, 'right', { dist: 80, sfx: 'blip' });
  const dot = job.querySelector('.dot'), jb = job.querySelector('.jb'), jt = job.querySelector('.jt');
  sfx(50.3, 'power_off');
  hook(t0, t1, t => {
    const k = P(t, 50.3, 50.6); crt.style.opacity = k > 0 && k < 1 ? 1 : 0; crt.style.height = (k < 1 ? 290 * (1 - k) : 0) + 'px'; crt.style.marginTop = -(290 * (1 - k)) / 2 + 'px';
    off.style.opacity = P(t, 50.45, 50.7);
    const pcOn = t < 50.4;
    const [sx, sy, sr] = sphereAt(t);
    if (t > 45.8) BEAMS.push({ x1: sx - sr * .7, y1: sy + sr * .7, x2: 430, y2: 505, a: pcOn ? 1 : .15, bend: .25, grow: eo(P(t, 45.8, 46.2)), c: '56,189,248' });
    if (t > 46.65) BEAMS.push({ x1: sx, y1: sy + sr, x2: 960, y2: 482, a: 1, grow: eo(P(t, 46.65, 47)) });
    if (t > 47.9) BEAMS.push({ x1: sx + sr * .7, y1: sy + sr * .7, x2: 1480, y2: 560, a: 1, bend: -.25, grow: eo(P(t, 47.9, 48.3)), c: '103,232,249', speed: t > 50.4 ? 1.6 : .7, pulses: t > 50.4 ? 5 : 3 });
    if (t > 46.8) BEAMS.push({ x1: 680, y1: 660, x2: 860, y2: 660, a: pcOn ? .8 : .1, c: '192,132,252', pulses: 2 });
    if (t > 48.0) BEAMS.push({ x1: 1060, y1: 660, x2: 1290, y2: 660, a: .9, c: '192,132,252', pulses: 2, rev: true });
    LED.forEach((l, i) => l.style.opacity = .35 + .65 * (Math.sin(t * (t > 50.4 ? 18 : 6) + i * 1.7) > .2 ? 1 : 0));
    dot.style.opacity = .5 + .5 * Math.sin(t * 8);
    jb.style.width = 100 * P(t, 51.1, 52.6) + '%'; if (t > 52.5) jt.textContent = '✓ 3 vidéos prêtes pour demain';
  });
}

// ---------- S12 : Security + J-Research Lab ----------
{
  const t0 = 52.85, t1 = 60.6, s = scene(t0, t1);
  header(s, t0, t1, '08', 'SÉCURITÉ & ÉVOLUTION', 'Sous ton contrôle. Et chaque jour plus fort.');
  const L = el(s, 'abs glass', { left: '100px', top: '220px', width: '740px', height: '700px', padding: '34px', boxSizing: 'border-box' },
    `<div style="display:flex;align-items:center;gap:24px"><div class="ibox" style="width:110px;height:110px;border-radius:28px">${ic('shield-check', 66)}</div><div><div class="orb" style="font-size:34px;font-weight:800;letter-spacing:2px">SÉCURITÉ</div><div style="font-size:22px;color:#c4b5fd;margin-top:6px">Rien ne se fait sans ton accord.</div></div></div>`);
  anim(L, 53.05, t1, 'left', { dist: 100, sfx: 'whoosh' });
  const secs = [['key-round', 'Permissions', 53.1], ['badge-check', 'Validations', 53.8], ['hard-drive', 'Sauvegardes', 54.6], ['rotate-ccw', 'Retour en arrière (rollback)', 55.25], ['box', 'Environnement isolé', 55.75]];
  const SR = secs.map(([icn, n, tt], i) => { const r = el(L, 'abs', { left: '34px', right: '34px', top: (190 + i * 96) + 'px', height: '80px', display: 'flex', alignItems: 'center', gap: '20px', padding: '0 22px', borderRadius: '16px', background: 'rgba(255,255,255,.05)', border: '1px solid rgba(168,85,247,.35)', fontSize: '27px', fontWeight: 700 }, `${ic(icn, 36, '#e9d5ff')}<span style="flex:1">${n}</span><div class="ok" style="width:44px;height:44px;border-radius:50%;background:#22c55e;display:flex;align-items:center;justify-content:center;box-shadow:0 0 16px #4ade80">${ic('check', 28, '#fff', 3.2)}</div>`); anim(r, tt, t1, 'right', { dist: 60, d: .4, sfx: 'tick' }); return r; });
  const Rt = el(s, 'abs glass', { left: '1080px', top: '220px', width: '740px', height: '700px', padding: '34px', boxSizing: 'border-box', borderColor: 'rgba(34,211,238,.7)' },
    `<div style="display:flex;align-items:center;gap:24px"><div class="ibox" style="width:110px;height:110px;border-radius:28px;border-color:#67e8f9;position:relative;overflow:hidden">${ic('flask-conical', 66, '#cffafe')}${[0, 1, 2, 3].map(k => `<div class="bb" style="position:absolute;width:${8 + k * 2}px;height:${8 + k * 2}px;border-radius:50%;background:#a5f3fc;left:${40 + k * 9}px;opacity:.8"></div>`).join('')}</div><div><div class="orb" style="font-size:34px;font-weight:800;letter-spacing:2px">J-RESEARCH LAB</div><div style="font-size:22px;color:#a5f3fc;margin-top:6px">Il teste et crée ses propres outils.</div></div></div>`);
  anim(Rt, 56.4, t1, 'right', { dist: 100, sfx: 'whoosh' });
  const BB = [...Rt.querySelectorAll('.bb')];
  const caps = [['wand-sparkles', 'Montage automatique v2', 57.9], ['smartphone', 'Contrôle Android avancé', 58.4], ['bot', 'Nouvel agent : Data', 58.9]];
  caps.forEach(([icn, n, tt], i) => { const r = el(Rt, 'abs', { left: '34px', right: '34px', top: (190 + i * 96) + 'px', height: '80px', display: 'flex', alignItems: 'center', gap: '18px', padding: '0 22px', borderRadius: '16px', background: 'rgba(34,211,238,.07)', border: '1px solid rgba(34,211,238,.45)', fontSize: '25px', fontWeight: 700 }, `${ic(icn, 34, '#cffafe')}<span style="flex:1">${n}</span><span style="font-size:16px;font-weight:800;letter-spacing:1px;padding:7px 12px;border-radius:8px;background:rgba(74,222,128,.2);color:#86efac;border:1px solid #4ade80">+ INSTALLÉ</span>`); anim(r, tt, t1, 'pop', { d: .45, sfx: 'ding' }); });
  const ev = el(Rt, 'abs', { left: '34px', right: '34px', top: '500px', height: '150px', borderRadius: '18px', background: 'linear-gradient(90deg,rgba(124,58,237,.3),rgba(34,211,238,.25))', border: '1.5px solid rgba(192,132,252,.7)', display: 'flex', alignItems: 'center', gap: '24px', padding: '0 28px', boxSizing: 'border-box' },
    `<div class="inf" style="flex:none">${ic('infinity', 90, '#f0abfc', 2)}</div><div style="flex:1"><div class="orb" style="font-size:28px;font-weight:800;letter-spacing:2px">ÉVOLUTION CONTINUE</div><div style="margin-top:14px;height:12px;border-radius:6px;background:rgba(255,255,255,.12)"><div class="eb" style="height:100%;width:0;border-radius:6px;background:linear-gradient(90deg,#a855f7,#22d3ee);box-shadow:0 0 12px #a855f7"></div></div><div class="ev" style="margin-top:10px;font-size:20px;color:#e9d5ff;font-weight:700">Version 1.0</div></div>`);
  anim(ev, 59.5, t1, 'up', { d: .45, sfx: 'riser_short' });
  const ebar = ev.querySelector('.eb'), evv = ev.querySelector('.ev'), inf = ev.querySelector('.inf');
  hook(t0, t1, t => {
    BB.forEach((b, k) => { const u = ((t * .8 + k * .27) % 1); b.style.top = (90 - u * 70) + 'px'; b.style.opacity = .8 * (1 - u); });
    const k = P(t, 59.6, 60.5); ebar.style.width = 100 * eo(k) + '%'; evv.textContent = 'Version ' + (1 + 1.6 * eo(k)).toFixed(1) + (k > .98 ? '  →  ∞' : '');
    inf.style.transform = `rotate(${4 * Math.sin(t * 3)}deg) scale(${1 + .06 * Math.sin(t * 5)})`;
    const [sx, sy, sr] = sphereAt(t);
    if (t > 53.2) BEAMS.push({ x1: sx - sr, y1: sy, x2: 842, y2: 560, a: .8, grow: eo(P(t, 53.2, 53.6)), pulses: 2, rev: true });
    if (t > 56.5) BEAMS.push({ x1: sx + sr, y1: sy, x2: 1078, y2: 560, a: .9, grow: eo(P(t, 56.5, 56.9)), c: '103,232,249', pulses: 2 });
  });
}

// ---------- S13 : Finale ----------
FLASHES.push({ t0: 60.5, up: .08, down: .5, c: '240,200,255', a: .55 });
sfx(60.55, 'impact', 1.0);
{
  const t0 = 60.6, t1 = END + .1, s = scene(t0, t1, .04);
  const ttl = el(s, 'abs orb grad', { left: '0', right: '0', top: '22px', textAlign: 'center', fontWeight: 900, fontSize: '120px', letterSpacing: '30px', paddingLeft: '30px', filter: 'drop-shadow(0 0 22px rgba(192,132,252,.85))' }, 'ZERO');
  anim(ttl, 60.62, t1, 'zoom', { d: .5, od: .01 });
  const sub = el(s, 'abs orb', { left: '0', right: '0', top: '176px', textAlign: 'center', fontWeight: 500, fontSize: '28px', letterSpacing: '13px', color: '#e9d5ff', textShadow: '0 0 18px rgba(168,85,247,.9)' }, "L'ASSISTANT IA ULTIME");
  anim(sub, 60.8, t1, 'up', { d: .5, od: .01 });
  const F = [['brain-circuit', 'Intelligence & Raisonnement', 'Analyse, comprend, planifie, résout'], ['mic', 'Voix & Interaction', 'Tu dis « ZERO », il t\'écoute'], ['monitor', 'Remote Control', 'PC, téléphone, applis à distance'], ['clapperboard', 'Création & Production', 'Scripts, vidéos, voix, CapCut'], ['chart-column', 'Automatisation', 'Projets, fichiers, workflow'],
  ['layers', 'Multi-IA & Agents', 'Claude, ChatGPT, Gemini…'], ['flask-conical', 'J-Research Lab', 'Crée ses propres outils'], ['calendar-check', 'Gestion de projets', 'Planifie et suit tes objectifs'], ['shield-check', 'Sécurité & Protection', 'Validations, sauvegardes, rollback'], ['infinity', 'Évolution continue', 'S\'améliore en permanence']];
  F.forEach(([icn, tt, ss], i) => {
    const right = i >= 5, k = i % 5;
    const c = el(s, 'abs glass', { left: (right ? 1384 : 56) + 'px', top: (250 + k * 128) + 'px', width: '480px', height: '108px', display: 'flex', alignItems: 'center', gap: '18px', padding: '0 20px', boxSizing: 'border-box', borderRadius: '18px' },
      `<div class="ibox" style="width:66px;height:66px;flex:none;border-radius:16px">${ic(icn, 38)}</div><div><div style="font-size:24px;font-weight:800">${tt}</div><div style="font-size:18px;color:#c4b5fd;margin-top:4px">${ss}</div></div>`);
    anim(c, 60.75 + k * .1 + (right ? .05 : 0), t1, right ? 'right' : 'left', { dist: 120, d: .45, od: .01 });
  });
  sfx(60.75, 'pop'); sfx(61.0, 'pop', .7); sfx(61.25, 'pop', .6);
  const tg = el(s, 'abs', { left: '0', right: '0', top: '860px', textAlign: 'center', fontWeight: 900, fontSize: '66px', letterSpacing: '1px' },
    `<span class="w1" style="display:inline-block;text-shadow:0 0 24px rgba(168,85,247,.9)">Tu parles.</span>&nbsp;&nbsp;<span class="w2 gradc" style="display:inline-block;filter:drop-shadow(0 0 16px rgba(34,211,238,.7))">Il exécute.</span>`);
  anim(tg.querySelector('.w1'), 61.7, t1, 'up', { d: .4, od: .01, sfx: 'blip' }); anim(tg.querySelector('.w2'), 62.4, t1, 'zoom', { d: .45, od: .01 });
  sfx(62.4, 'impact', .8);
  const logos = [br('openai', 34, '#fff'), br('claude', 34, '#D97757'), gemini(34), ic('clapperboard', 34, '#fff'), br('tiktok', 34, '#fff'), br('github', 34, '#fff'), br('docker', 34, '#60a5fa'), br('android', 34, '#4ade80'), winlogo(32)];
  const lr = el(s, 'abs', { left: '50%', top: '968px', display: 'flex', gap: '22px' }, logos.map(l => `<div style="width:64px;height:64px;border-radius:16px;display:flex;align-items:center;justify-content:center;background:rgba(17,12,48,.75);border:1.5px solid rgba(168,85,247,.6);box-shadow:0 0 16px rgba(139,92,246,.4)">${l}</div>`).join(''));
  anim(lr, 63.2, t1, 'up', { base: 'translateX(-50%)', d: .5, od: .01, sfx: 'whoosh' });
}
FLASHES.push({ t0: END - .7, up: .7, down: 5, c: '0,0,0', a: 1 });

// ---------- captions ----------
{
  const CAPS = [[6.1, 'ZERO <b>analyse</b>, <b>comprend</b>,'], [7.95, '<b>planifie</b>… et <b>résout</b>'], [9.3, 'les tâches les plus complexes.'], [10.62, ''],
  [11.0, 'Tu dis simplement : « <b>ZERO…</b> »'], [12.44, 'et tu lui parles <b>naturellement</b>.'], [14.42, 'Il te répond en <b>temps réel</b>.'], [15.85, ''],
  [16.2, 'Il contrôle ton <b>PC</b>, ton <b>téléphone</b>'], [17.88, 'et toutes tes <b>applications</b>…'], [19.16, '<b>à distance</b>.'], [20.4, ''],
  [20.8, '<b>Scripts</b>, <b>images</b>, <b>vidéos</b>,'], [22.86, '<b>voix off</b>, <b>montages CapCut</b> :'], [24.92, 'il crée tes <b>contenus viraux</b> à ta place.'], [26.95, ''],
  [27.24, 'Un exemple ?'], [28.48, '« ZERO, ouvre <b>CapCut</b>'], [29.96, 'et mets tous mes projets dans la <b>corbeille</b>. »'], [31.8, ''],
  [32.0, '<b>12 projets</b> détectés…'], [33.5, '<b>Mission terminée.</b>'], [34.52, 'En quelques secondes.'], [35.5, ''],
  [36.0, 'Il fait travailler ensemble'], [36.98, '<b>Claude</b>, <b>ChatGPT</b>, <b>Gemini</b>'], [39.22, 'et des <b>agents spécialisés</b>.'], [40.8, ''],
  [41.2, 'Il gère tes <b>projets</b>,'], [42.6, 'organise tes <b>fichiers</b>'], [43.48, 'et <b>automatise</b> ton business.'], [45.1, ''],
  [45.52, 'Sur ton <b>PC</b>, sur ton <b>téléphone</b>'], [47.08, 'et dans le <b>cloud</b>, <b>24 h/24</b> :'], [50.12, 'même <b>PC éteint</b>,'], [51.22, 'ZERO <b>continue de travailler</b>.'], [52.65, ''],
  [53.1, '<b>Sécurisé</b> : validations,'], [54.66, 'sauvegardes, <b>retour en arrière</b>.'], [56.4, 'Grâce au <b>J-Research Lab</b>,'], [57.88, 'il <b>apprend</b> et gagne'], [58.72, 'de <b>nouvelles capacités</b> en permanence.'], [60.4, '']];
  const cap = el(UI, 'cap'); let last = -1;
  hook(0, END + 1, t => {
    let idx = -1; for (let i = 0; i < CAPS.length; i++) if (t >= CAPS[i][0]) idx = i;
    if (idx !== last) { cap.innerHTML = idx >= 0 ? CAPS[idx][1] : ''; last = idx; }
    if (idx >= 0) { const k = P(t, CAPS[idx][0], CAPS[idx][0] + .18); cap.style.transform = `scale(${lerp(.86, 1, eb(k))})`; cap.style.opacity = clamp(k * 3); }
  });
}
window.SFX = SFX; window.END = END;
