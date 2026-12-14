"""TruNrth v2 — pre-deploy checks. Run after every rebuild:
    python3 source/_tools/check.py <out-folder>        (the folder that holds site/ and demo/)
Checks every page in site/: one H1, title <= 60 chars, description 140-160 chars, "AI" at most once in
visible text (related-reading box exempt), no hype words, FAQ schema text identical to the visible FAQ,
valid JSON-LD, internal links resolve, no yellow placeholders left. Checks every link and image in demo/.
Exit code 0 = all clear. Python 3.8+, no packages needed."""
import re, json, html, os, glob, sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
SITE, DEMO = os.path.join(OUT, "site"), os.path.join(OUT, "demo")
LIVE_ONLY = ("/blog/", "/privacy", "/paia", "/legal", "/favicon", "/apple-touch", "/site.web", "/og-image", "/logo.png")
HYPE = ["revolutionary", "seamless", "unlock", "harness", "empower", "game-changing"]

def text(s): return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s))).strip()

problems, placeholders = 0, []
if not glob.glob(os.path.join(SITE, "**", "*.html"), recursive=True):
    sys.exit(f"No pages found in {SITE} — did the build run? (expected <out-folder>/site/*.html)")
for f in sorted(glob.glob(os.path.join(SITE, "**", "*.html"), recursive=True)):
    rel = os.path.relpath(f, SITE); s = open(f, encoding="utf-8").read(); issues = []
    body = re.sub(r"<script.*?</script>", "", s, flags=re.S); body = body[body.find("<body"):]
    vis = text(body); vis_no_rel = text(re.sub(r'<aside class="band related".*?</aside>', "", body, flags=re.S))
    t = html.unescape(re.search(r"<title>(.*?)</title>", s).group(1))
    d = html.unescape(re.search(r'name="description" content="(.*?)"', s).group(1))
    if s.count("<h1") != 1: issues.append(f"{s.count('<h1')} H1s")
    if len(t) > 60: issues.append(f"title {len(t)} chars")
    if not 140 <= len(d) <= 160: issues.append(f"description {len(d)} chars")
    ai = len(re.findall(r"\bAI\b", vis_no_rel))
    if ai > 1: issues.append(f'"AI" {ai}x')
    hype = [w for w in HYPE if w in vis.lower()]
    if hype: issues.append(f"hype words {hype}")
    try:
        graph = json.loads(re.search(r'ld\+json">(.*?)</script>', s, re.S).group(1))["@graph"]
        for g in graph:
            if g.get("@type") == "FAQPage":
                for q in g["mainEntity"]:
                    if q["name"] not in vis or q["acceptedAnswer"]["text"] not in vis:
                        issues.append(f'FAQ schema/visible mismatch: "{q["name"][:50]}"')
    except Exception as e:
        issues.append(f"JSON-LD invalid: {e}")
    for u in re.findall(r'(?:href|src|poster)="(/[^"#?]*)', s):
        if u.startswith(LIVE_ONLY): continue
        p = os.path.join(SITE, "index.html") if u == "/" else (os.path.join(SITE, u[1:], "index.html") if u.endswith("/")
            else os.path.join(SITE, u[1:]) if os.path.splitext(u)[1] else os.path.join(SITE, u[1:] + ".html"))
        if not os.path.exists(p): issues.append(f"broken link {u}")
    if 'class="ph"' in s: placeholders.append(rel)
    if issues: problems += 1
    print(("FAIL " if issues else "ok   ") + rel.ljust(44) + f"title {len(t):>2} · desc {len(d)} · AI {ai}" + ("  ← " + "; ".join(issues) if issues else ""))

missing = []
for f in glob.glob(os.path.join(DEMO, "**", "*.html"), recursive=True):
    s = open(f, encoding="utf-8").read()
    for u in re.findall(r'(?:href|src|poster)="([^"#:?]+)', s):
        if u and not u.startswith(("http", "mailto", "tel", "data:")) and not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(f), u))):
            missing.append((os.path.relpath(f, DEMO), u))
print(f"\n{problems} page(s) with problems · demo: {len(missing)} missing file(s)" + (f" {missing[:5]}" if missing else ""))
if placeholders:
    print("Yellow placeholders still in: " + ", ".join(placeholders) + "  ← must be filled before go-live")
sys.exit(1 if problems or missing else 0)
