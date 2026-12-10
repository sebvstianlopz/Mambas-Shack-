# Mambas Shack

The website for **Mambas Shack**, cheeseburgers and batidas in Puerto Rico (Trujillo Alto and Hato Rey).

A single static page in Spanish: menu with prices, the weekly BATCH flavor, both locations with live open/closed badges (Puerto Rico time), hours, maps, call and delivery buttons. No server, no database, no build step needed to host it.

## Folders

| Folder | What it is |
| --- | --- |
| `sitio/` | **The finished site.** This is what gets published. |
| `fuente/` | The source: `pagina.html` (the page), the photos in `img/` (each big photo also as `-480` and `-800` copies), the fonts in `fonts/`, `404.html`, and `robots.txt`, `llms.txt`, `LEEME.txt` (upload notes for the owner; not published). |
| `tools/` | `build.py` turns `fuente/` into `sitio/`; `assets.js` then writes the menu into the HTML (so it reads without JavaScript), the `_headers` security headers, the share image and the phone icon. |

## Editing

Prices, hours, phones, flavors and delivery links are all in `fuente/pagina.html`, in the `const CONTENT = { … }` block near the top of the `<script>`. After editing:

```bash
python3 tools/build.py mambasshack.com   # the real domain; leave it out until there is one
node tools/assets.js                     # required after every build (needs Playwright)
```

Always run both: `_headers` carries a hash of the page's script, so a page edited without re-running `assets.js` is blocked by its own security policy. Commit both `fuente/` and the rebuilt `sitio/`.

The domain adds the canonical link, `og:url`, the absolute share-image address, `sitemap.xml` and the page address in the structured data. Build with it before the site goes live, or link previews on WhatsApp and Facebook show no image.

## Publishing on Cloudflare Pages

Either upload `sitio/` by hand (Workers & Pages → Create → Pages → Upload assets), or connect this repository:

- Framework preset: **None**
- Build command: *(empty)*
- Build output directory: **`sitio`**

With the repository connected, every push to `main` republishes the site.
