// usage: node render.js out.mp4 scale fps [t0 t1]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
(async () => {
  const [out, scaleS, fpsS, a0, a1] = process.argv.slice(2);
  const scale = +scaleS || 1, fps = +fpsS || 30;
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: scale });
  p.on('pageerror', e => console.log('PAGEERR', e.message));
  await p.goto('file://' + __dirname + '/index.html'); await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(400);
  const meta = await p.evaluate(() => ({ sfx: window.SFX, end: window.END }));
  fs.writeFileSync(__dirname + '/sfx.json', JSON.stringify(meta));
  const t0 = a0 ? +a0 : 0, t1 = a1 ? +a1 : meta.end;
  const n = Math.round((t1 - t0) * fps);
  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', scale > 1 ? '18' : '17', '-pix_fmt', 'yuv420p', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const st = Date.now();
  for (let i = 0; i < n; i++) {
    const t = t0 + i / fps;
    await p.evaluate(t => renderAt(t), t);
    const buf = await p.screenshot({ type: 'jpeg', quality: 93 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (i % 60 === 0) console.log(`frame ${i}/${n} t=${t.toFixed(2)} ${((Date.now() - st) / 1000).toFixed(0)}s`);
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r));
  await b.close(); console.log('done', out);
})();
