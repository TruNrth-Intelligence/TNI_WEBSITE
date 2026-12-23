# TruNrth Intelligence — website

| Folder | What it is |
|---|---|
| `source/` | Content (`_tools/content.py`), generator (`_tools/gen.py`), home template, CSS/JS, images. **Edit here.** |
| `site/` | The built site, ready to upload to hosting (clean URLs). Includes blog, legal pages, sitemap, robots, icons. |
| `preview/` | Single-file clickable preview of the whole site (open in a browser). |
| `netlify.toml` | Netlify config: publishes `site/`, no build step, canonical redirects, cache headers. |
| `source/static/` | Files copied into `site/` as-is (Google verification). |
| `new-urls.txt` | URLs to submit in Google Search Console after deploy. |
| `HANDOVER.md` | Design decisions, structure, SEO/AEO notes, open items. |

## Build

```bash
python3 source/_tools/gen.py source out      # → out/site (deploy) and out/demo (.html links)
python3 source/_tools/check.py out/site      # link/asset/schema check
```

Then copy `out/site/*` over `site/` and `source/static/*` into `site/` (keep `site/blog`, `site/legal.html`, `site/paia.html`, `site/privacy.html`, icons and `sitemap.xml`, which are not generated).

## Adding a system

1. `source/_tools/content.py`: add to `SYSTEMS`, `SYS_ORDER`, `SYS_SEO`, `RELATED`, and the relevant industry's `systems=[…]`.
2. `source/_tools/gen.py`: add to `SYS_JOB` and the problems list on the systems index.
3. Images: `source/assets/img/systems/{slug}-1600.webp` (1600×902) + `{slug}-960.webp` (960×541); `source/assets/img/steps/{slug}-{i}.webp` (1280×800).
4. Rebuild, run check, add the URL to `new-urls.txt` and `site/sitemap.xml`.

Demo screenshots must never show real client land geometry or coordinates — use anonymised/fictional data.
