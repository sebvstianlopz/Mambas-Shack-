// Finishes sitio/ after tools/build.py (needs Playwright):
//  1. writes the menu, locations, hours and structured data into index.html, so they are there without JavaScript
//  2. writes _headers (security headers for Cloudflare Pages, with the hash of the page's script)
//  3. makes the share image (og-image.jpg) and the phone icon (apple-touch-icon.png)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), crypto = require('crypto'), http = require('http');
const O = path.join(__dirname, '..', 'sitio') + '/';
const SCRIPT = /<script>([\s\S]*?)<\/script>/;  // the page's one inline script (the structured data is type="application/ld+json")

// pages load over a local web server (as on the real site), so fonts and photos behave as they will live
const TYPES = { '.html': 'text/html; charset=utf-8', '.webp': 'image/webp', '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.woff2': 'font/woff2' };
function serve() {
  return new Promise(ok => {
    const srv = http.createServer((req, res) => {
      const u = decodeURIComponent(req.url.split('?')[0]), f = path.join(O, u.endsWith('/') ? u + 'index.html' : u);
      if (!f.startsWith(O) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); return res.end(); }
      res.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream' }); res.end(fs.readFileSync(f));
    }).listen(0, '127.0.0.1', () => ok(srv));
  });
}

(async () => {
  const srv = await serve(), URL = `http://127.0.0.1:${srv.address().port}/`;
  const b = await chromium.launch();
  const errs = [];
  const html = fs.readFileSync(O + 'index.html', 'utf8');
  const script = html.match(SCRIPT)[1];

  // 1. render the content once (no clock, no motion), then put the original script back
  const boot = script.slice(script.lastIndexOf('/* ——— boot ——— */'));
  const contentOnly = script.replace(boot, '/* ——— boot ——— */\ndocument.documentElement.lang = "es-PR";\nrenderContent();\nsetupCall();\n');
  const p = await b.newPage({ viewport: { width: 390, height: 844 }, reducedMotion: 'reduce' });
  p.on('pageerror', e => errs.push(e.message));
  p.on('response', r => { if (r.status() >= 400) errs.push(r.status() + ' ' + r.url()); });
  const tmp = O + '.prerender.html';
  fs.writeFileSync(tmp, html.replace(script, () => contentOnly));
  await p.goto(URL + '.prerender.html', { waitUntil: 'networkidle' }); await p.waitForTimeout(300);
  fs.unlinkSync(tmp);
  const rendered = await p.evaluate(() => {
    document.querySelectorAll('.anat-arrows').forEach(s => { s.textContent = ''; s.removeAttribute('viewBox'); });  // arrows are measured live
    document.querySelectorAll('.anat-label').forEach(l => { l.style.removeProperty('left'); l.style.removeProperty('top'); });
    return '<!doctype html>\n' + document.documentElement.outerHTML + '\n';
  });
  await p.close();
  const out = rendered.replace(SCRIPT, () => '<script>' + script + '</script>');
  for (const must of ['id="dishes"><li', 'id="locs"><article', 'class="ph-item"', 'id="ld-restaurant"']) if (!out.includes(must)) errs.push('prerender missing ' + must);
  if (out.match(SCRIPT)[1] !== script) errs.push('script changed during prerender');
  fs.writeFileSync(O + 'index.html', out);

  // 2. security headers; the script hash must match the inline script exactly
  const hash = crypto.createHash('sha256').update(script, 'utf8').digest('base64');
  const csp = ["default-src 'self'", `script-src 'self' 'sha256-${hash}' https://static.cloudflareinsights.com`,
    "style-src 'self' 'unsafe-inline'", "img-src 'self' data:", "font-src 'self'", "connect-src 'self' https://cloudflareinsights.com",
    "base-uri 'self'", "form-action 'none'", "frame-ancestors 'none'", "object-src 'none'", 'upgrade-insecure-requests'].join('; ');
  fs.writeFileSync(O + '_headers', [
    '/*',
    `  Content-Security-Policy: ${csp}`,
    '  X-Content-Type-Options: nosniff',
    '  X-Frame-Options: DENY',
    '  Referrer-Policy: strict-origin-when-cross-origin',
    '  Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=(), usb=()',
    '  Strict-Transport-Security: max-age=31536000',
    // a build without a domain is only a preview (e.g. on pages.dev): keep it out of search results
    ...(/<link rel="canonical"/.test(out) ? [] : ['  X-Robots-Tag: noindex']),
    '',
    '/fonts/*',
    '  Cache-Control: public, max-age=31536000, immutable',
    '',
    '/img/*',
    '  Cache-Control: public, max-age=604800',
    ''].join('\n'));

  // 3. share image: the hero at 1200x630, without the open/closed badges (they would freeze one moment)
  const q = await b.newPage({ viewport: { width: 1200, height: 630 }, reducedMotion: 'reduce' });
  q.on('pageerror', e => errs.push(e.message));
  q.on('response', r => { if (r.status() >= 400) errs.push(r.status() + ' ' + r.url()); });
  await q.goto(URL, { waitUntil: 'networkidle' }); await q.evaluate(() => document.fonts.ready); await q.waitForTimeout(1000);
  await q.evaluate(() => { const st = document.querySelector('#status'); if (st) st.style.display = 'none'; scrollTo(0, 0); });
  await q.screenshot({ path: O + 'og-image.jpg', type: 'jpeg', quality: 86 });
  await q.close();
  // apple touch icon from the favicon
  const r = await b.newPage({ viewport: { width: 180, height: 180 } });
  const svg = fs.readFileSync(O + 'favicon.svg', 'utf8').replace('<svg ', '<svg width="180" height="180" ').replace('rx="12"', 'rx="0"');
  await r.setContent('<html><body style="margin:0">' + svg + '</body></html>');
  await r.waitForTimeout(300); await r.screenshot({ path: O + 'apple-touch-icon.png' });
  await b.close(); srv.close();
  console.log(errs.length ? 'errors: ' + errs.join(' | ') : 'ok: prerendered, _headers, og-image.jpg, apple-touch-icon.png');
  if (errs.length) process.exitCode = 1;
})();
