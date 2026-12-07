# Builds the upload-ready site in sitio/ from fuente/ (pagina.html is the page body; the rest are copied as-is).
# Usage: python3 tools/build.py [domain]   e.g. python3 tools/build.py mambasshack.com
# Then: node tools/assets.js   (share image + phone icon; needs Playwright)
import os, re, shutil, sys
from datetime import date
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = ROOT + '/fuente'
OUT = ROOT + '/sitio'
domain = (sys.argv[1] if len(sys.argv) > 1 else '').strip().lower().removeprefix('https://').removeprefix('http://').strip('/')
base = f'https://{domain}/' if domain else ''

s = open(SRC + '/pagina.html').read()
s = s.replace('<meta name="claude:viewport-fit-sides" content="cover">\n', '')
i = s.index('</style>') + len('</style>')
head, body = s[:i], s[i:]

extra = ['<link rel="icon" href="favicon.svg" type="image/svg+xml">',
         '<link rel="apple-touch-icon" href="apple-touch-icon.png">',
         f'<meta property="og:image" content="{base}og-image.jpg">',
         '<meta property="og:image:width" content="1200">', '<meta property="og:image:height" content="630">',
         '<meta name="twitter:card" content="summary_large_image">']
if base:
    extra += [f'<link rel="canonical" href="{base}">', f'<meta property="og:url" content="{base}">']
head = head.replace('<meta name="theme-color" content="#DF1921">', '<meta name="theme-color" content="#DF1921">\n' + '\n'.join(extra), 1)

doc = ('<!doctype html>\n<html lang="es-PR">\n<head>\n<meta charset="utf-8">\n'
       '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
       + head + '\n</head>\n<body>' + body.rstrip() + '\n</body>\n</html>\n')
if base:  # structured data: the page's own address
    doc = doc.replace('telephone: l.tel, sameAs:', f'telephone: l.tel, url: "{base}", sameAs:', 1)

if os.path.isdir(OUT):
    shutil.rmtree(OUT)
os.makedirs(OUT + '/img')
open(OUT + '/index.html', 'w').write(doc)
for name in sorted(set(re.findall(r'img/([\w.-]+)', doc))):
    shutil.copy(f'{SRC}/img/{name}', f'{OUT}/img/{name}')

# icons: the logo in cream on Mambas red
sym = re.search(r'<symbol id="logo" viewBox="0 0 661 398">(.*?)</symbol>', doc, re.S).group(1)
fav = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="12" fill="#DF1921"/>'
       '<svg x="5" y="10" width="54" height="44" viewBox="0 0 661 398" color="#FDF9EE" style="color:#FDF9EE">'
       + sym.replace('currentColor', '#FDF9EE') + '</svg></svg>')
open(OUT + '/favicon.svg', 'w').write(fav)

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
shutil.copy(SRC + '/LEEME.txt', OUT + '/LEEME.txt')
print('built', OUT, 'domain:', domain or '(none yet)')
