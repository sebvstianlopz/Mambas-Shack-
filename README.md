# Mambas Shack

The website for **Mambas Shack**, cheeseburgers and batidas in Puerto Rico (Trujillo Alto and Hato Rey).

A single static page in Spanish: menu with prices, the weekly BATCH flavor, both locations with live open/closed badges (Puerto Rico time), hours, maps, call and delivery buttons. No server, no database, no build step needed to host it.

## Folders

| Folder | What it is |
| --- | --- |
| `sitio/` | **The finished site.** This is what gets published. |
| `fuente/` | The source: `pagina.html` (the page), the photos in `img/`, and `robots.txt`, `llms.txt`, `LEEME.txt`. |
| `tools/` | `build.py` turns `fuente/` into `sitio/`; `assets.js` makes the share image and phone icon. |

## Editing

Prices, hours, phones, flavors and delivery links are all in `fuente/pagina.html`, in the `const CONTENT = { … }` block near the top of the `<script>`. After editing:

```bash
python3 tools/build.py mambasshack.com   # the real domain; leave it out until there is one
node tools/assets.js                     # optional: refresh og-image.jpg and apple-touch-icon.png (needs Playwright)
```

Commit both `fuente/` and the rebuilt `sitio/`.

## Publishing on Cloudflare Pages

Either upload `sitio/` by hand (Workers & Pages → Create → Pages → Upload assets), or connect this repository:

- Framework preset: **None**
- Build command: *(empty)*
- Build output directory: **`sitio`**

With the repository connected, every push to `main` republishes the site.
