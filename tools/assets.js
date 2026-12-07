const { chromium } = require('playwright');
const O = require('path').join(__dirname, '..', 'sitio') + '/';
(async () => {
  const b = await chromium.launch();
  const errs = [];
  // share image: the hero at 1200x630
  const p = await b.newPage({ viewport: { width: 1200, height: 630 }, reducedMotion: 'reduce' });
  p.on('pageerror', e => errs.push(e.message));
  await p.goto('file://' + O + 'index.html'); await p.waitForTimeout(1500);
  await p.evaluate(() => { const st = document.querySelector('#status'); if (st) st.style.visibility = 'hidden'; scrollTo(0, 0); });
  await p.screenshot({ path: O + 'og-image.jpg', type: 'jpeg', quality: 86 });
  await p.close();
  // apple touch icon from the favicon
  const q = await b.newPage({ viewport: { width: 180, height: 180 } });
  const svg = require('fs').readFileSync(O + 'favicon.svg', 'utf8').replace('<svg ', '<svg width="180" height="180" ').replace('rx="12"', 'rx="0"');
  await q.setContent('<html><body style="margin:0">' + svg + '</body></html>');
  await q.waitForTimeout(300); await q.screenshot({ path: O + 'apple-touch-icon.png' });
  await b.close();
  console.log('errors', errs);
})();
