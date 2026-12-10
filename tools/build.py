# Builds the upload-ready site in sitio/ from fuente/ (pagina.html is the page body; the rest are copied as-is).
# Usage: python3 tools/build.py [domain]   e.g. python3 tools/build.py mambasshack.com
# Then:  node tools/assets.js   (required: writes the menu into the HTML, the security headers, the share image and the phone icon)
import os, re, shutil, sys
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = ROOT + '/fuente'
OUT = ROOT + '/sitio'
domain = (sys.argv[1] if len(sys.argv) > 1 else '').strip().lower().removeprefix('https://').removeprefix('http://').strip('/')
base = f'https://{domain}/' if domain else ''

s = open(SRC + '/pagina.html').read()
s = s.replace('<meta name="claude:viewport-fit-sides" content="cover">\n', '')

# fonts: served from the site itself (no Google request, nothing render-blocking from a third party)
LATIN = ('U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, '
         'U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD')
faces = ''.join(f'@font-face {{ font-family: "{fam}"; font-style: normal; font-weight: {w}; font-display: swap; '
                f'src: url(fonts/{f}.woff2) format("woff2"); unicode-range: {LATIN}; }}\n'
                for fam, w, f in [('Archivo', '400 800', 'archivo'), ('Oswald', '500 700', 'oswald'), ('Syncopate', '700', 'syncopate')])
google = re.search(r'<link rel="preconnect" href="https://fonts.googleapis.com">\n.*?\n<link rel="stylesheet" href="https://fonts.googleapis.com/[^"]+">\n', s, re.S)
assert google, 'Google Fonts links not found'
s = s.replace(google.group(0), '<link rel="preload" href="fonts/oswald.woff2" as="font" type="font/woff2" crossorigin>\n'
                                '<link rel="preload" href="fonts/archivo.woff2" as="font" type="font/woff2" crossorigin>\n')
s = s.replace('<style>\n', '<style>\n' + faces, 1)

i = s.index('</style>') + len('</style>')
head, body = s[:i], s[i:]

extra = ['<link rel="icon" href="favicon.svg" type="image/svg+xml">',
         '<link rel="apple-touch-icon" href="apple-touch-icon.png">',
         f'<meta property="og:image" content="{base}og-image.jpg">',
         '<meta property="og:image:width" content="1200">', '<meta property="og:image:height" content="630">',
         '<meta name="twitter:card" content="summary_large_image">']
if base:  # the page's own address; the structured data reads it from the canonical link
    extra += [f'<link rel="canonical" href="{base}">', f'<meta property="og:url" content="{base}">']
head = head.replace('<meta name="theme-color" content="#DF1921">', '<meta name="theme-color" content="#DF1921">\n' + '\n'.join(extra), 1)

doc = ('<!doctype html>\n<html lang="es-PR">\n<head>\n<meta charset="utf-8">\n'
       '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
       + head + '\n</head>\n<body>' + body.rstrip() + '\n</body>\n</html>\n')

if os.path.isdir(OUT):
    shutil.rmtree(OUT)
os.makedirs(OUT + '/img')
os.makedirs(OUT + '/fonts')
open(OUT + '/index.html', 'w').write(doc)
# every photo the page names, plus its smaller copies (name-480.webp, name-800.webp)
for name in sorted(set(re.findall(r'img/([\w.-]+\.(?:webp|png|jpg|svg))', doc))):
    stem, ext = os.path.splitext(name)
    for f in os.listdir(SRC + '/img'):
        if f == name or re.fullmatch(re.escape(stem) + r'-\d+' + re.escape(ext), f):
            shutil.copy(f'{SRC}/img/{f}', f'{OUT}/img/{f}')
for f in ('archivo', 'oswald', 'syncopate'):
    shutil.copy(f'{SRC}/fonts/{f}.woff2', f'{OUT}/fonts/{f}.woff2')

# icons: the logo in cream on Mambas red
sym = re.search(r'<symbol id="logo" viewBox="0 0 661 398">(.*?)</symbol>', doc, re.S).group(1)
fav = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="12" fill="#DF1921"/>'
       '<svg x="5" y="10" width="54" height="44" viewBox="0 0 661 398" color="#FDF9EE" style="color:#FDF9EE">'
       + sym.replace('currentColor', '#FDF9EE') + '</svg></svg>')
open(OUT + '/favicon.svg', 'w').write(fav)

# branded "page not found" (Cloudflare Pages serves 404.html with a real 404 status)
logo = f'<svg viewBox="0 0 661 398" aria-hidden="true">{sym.replace("currentColor", "#DF1921")}</svg>'
open(OUT + '/404.html', 'w').write(open(SRC + '/404.html').read().replace('{{LOGO}}', logo))

robots = open(SRC + '/robots.txt').read()
robots = re.sub(r'\nSitemap: .*\n?', '\n', robots).rstrip() + '\n'
if base:
    robots += f'\nSitemap: {base}sitemap.xml\n'
    open(OUT + '/sitemap.xml', 'w').write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f'  <url><loc>{base}</loc><lastmod>{date.today().isoformat()}</lastmod></url>\n</urlset>\n')
open(OUT + '/robots.txt', 'w').write(robots)
llms = open(SRC + '/llms.txt').read()
llms = llms.replace('https://TU-DOMINIO/', base) if base else re.sub(r'.*TU-DOMINIO.*\n', '', llms)
open(OUT + '/llms.txt', 'w').write(llms)
print('built', OUT, 'domain:', domain or '(none yet)')
