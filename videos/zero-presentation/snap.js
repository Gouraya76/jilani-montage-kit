const { chromium } = require('playwright');
(async () => {
  const times = process.argv.slice(2).map(Number);
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await p.goto('file://' + __dirname + '/index.html'); await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(300);
  for (const t of times) { await p.evaluate(t => renderAt(t), t); await p.screenshot({ path: `${__dirname}/snaps/t${t.toFixed(2)}.jpg`, type: 'jpeg', quality: 80 }); }
  if (errs.length) console.log('ERR', errs);
  await b.close();
})();
