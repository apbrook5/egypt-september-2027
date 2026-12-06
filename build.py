"""Build the website pages from briefing.md.

Usage: python3 build.py            (reads briefing.md, writes the .html pages)
Needs:  pip install markdown

Each "## Section" in briefing.md becomes its own page. "Trip at a glance" is the
home page (index.html). Under "## Daily briefings", each "### Day" becomes its
own page, and the text before the first day becomes the Daily briefings overview.
Every page gets the top menu (with a Daily briefings submenu) and Previous/Next
links at the top and bottom, in document order.
"""
import re, sys, os, glob, html, datetime
import markdown

src = sys.argv[1] if len(sys.argv) > 1 else "briefing.md"
text = open(src, encoding="utf-8").read()
TITLE = "Egypt Trip Briefing Book"

# Short menu labels and file names for known sections; anything new falls back
# to its heading text and a slug made from it.
KNOWN = {
    "Trip at a glance": ("At a glance", "index.html"),
    "Connecting at London Heathrow": ("Heathrow", "heathrow.html"),
    "What to expect": ("What to expect", "what-to-expect.html"),
    "Weather": ("Weather", "weather.html"),
    "Money": ("Money", "money.html"),
    "Tips and gratuities": ("Tips", "tips.html"),
    "Packing list": ("Packing", "packing.html"),
    "Gotchas and cautions": ("Cautions", "cautions.html"),
    "Daily briefings": ("Daily briefings", "daily.html"),
    "Sources": ("Sources", "sources.html"),
    "Appendix: STEP enrollment details": ("STEP", "step.html"),
}
DAILY = "Daily briefings"
MONTHS = "Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec"


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


# ---------- split briefing.md into pages ----------
lines = text.split("\n")
sections, cur = [], None
for line in lines:
    if line.startswith("# "):
        continue
    m = re.match(r"## (.+)", line)
    if m:
        cur = {"title": m.group(1).strip(), "lines": []}
        sections.append(cur)
    elif cur is not None:
        cur["lines"].append(line)

pages = []   # in reading order: {title, label, file, md, parent?}
for s in sections:
    label, fname = KNOWN.get(s["title"], (s["title"], slug(s["title"]) + ".html"))
    if s["title"] != DAILY:
        pages.append({"title": s["title"], "label": label, "file": fname, "md": "\n".join(s["lines"])})
        continue
    intro, days, d = [], [], None
    for line in s["lines"]:
        m = re.match(r"### (.+)", line)
        if m:
            d = {"title": m.group(1).strip(), "lines": []}
            days.append(d)
        elif d is None:
            intro.append(line)
        else:
            d["lines"].append(line)
    pages.append({"title": DAILY, "label": label, "file": fname, "md": "\n".join(intro)})
    for d in days:
        dm = re.match(rf"\w{{3}} (\d{{1,2}}) ({MONTHS})", d["title"])
        f = f"day-{int(dm.group(1)):02d}-{dm.group(2).lower()}.html" if dm else slug(d["title"]) + ".html"
        short = d["title"].split(" — ")[0] if " — " in d["title"] else d["title"]
        pages.append({"title": d["title"], "label": short, "file": f, "md": "\n".join(d["lines"]),
                      "parent": fname, "sub": d["title"].split(" — ", 1)[-1]})

files = [p["file"] for p in pages]
assert len(files) == len(set(files)), "two pages map to the same file name"


# ---------- markdown → html, with the site's touches ----------
def render(md):
    body = markdown.markdown(md, extensions=["tables", "toc", "sane_lists"],
                             extension_configs={"toc": {"permalink": False}})
    body = re.sub(r'<p>(<img [^>]*>)</p>', r'<figure>\1</figure>', body)
    body = re.sub(r'<li>\s*(?:<p>)?\[ \]\s*', '<li class="check"><input type="checkbox">', body)
    body = re.sub(r'<li>\s*(?:<p>)?\[[xX]\]\s*', '<li class="check"><input type="checkbox" checked>', body)
    body = body.replace("<table>", '<div class="tw"><table>').replace("</table>", "</table></div>")
    body = body.replace('<a href="http', '<a target="_blank" rel="noopener" href="http')
    return body


for p in pages:
    p["html"] = render(p["md"])

# Old single-page anchors (#money, #thu-16-sep-...) → new page, so old links still work
redirects = {}
for p in pages:
    redirects[slug(p["title"])] = p["file"]
    for hid in re.findall(r'<h[23] id="([^"]+)"', p["html"]):
        redirects.setdefault(hid, p["file"] + "#" + hid)


# ---------- menu ----------
def menu(active):
    items = []
    top = [p for p in pages if "parent" not in p]
    for p in top:
        kids = [k for k in pages if k.get("parent") == p["file"]]
        on = active["file"] == p["file"] or active.get("parent") == p["file"]
        cls = ' class="on"' if on else ""
        cur = ' aria-current="page"' if active["file"] == p["file"] else ""
        if not kids:
            items.append(f'<li{cls}><a href="{p["file"]}"{cur}>{html.escape(p["label"])}</a></li>')
            continue
        CUR = ' aria-current="page"'
        sub = "".join(
            f'<li><a href="{k["file"]}"{CUR if active["file"] == k["file"] else ""}>'
            f'<b>{html.escape(k["label"])}</b> <span>{html.escape(k["sub"])}</span></a></li>' for k in kids)
        items.append(
            f'<li class="has-sub{" on" if on else ""}"><a href="{p["file"]}"{cur} aria-haspopup="true">'
            f'{html.escape(p["label"])} <span class="caret">▾</span></a>'
            f'<ul class="sub"><li><a href="{p["file"]}"{cur}><b>Overview</b> <span>Route map and restrooms</span></a></li>{sub}</ul></li>')
    return "".join(items)


def pager(i, where):
    prev = pages[i - 1] if i > 0 else None
    nxt = pages[i + 1] if i < len(pages) - 1 else None
    a = (f'<a class="prev" href="{prev["file"]}" rel="prev"><small>← Previous</small>{html.escape(prev["title"])}</a>'
         if prev else '<span></span>')
    b = (f'<a class="next" href="{nxt["file"]}" rel="next"><small>Next →</small>{html.escape(nxt["title"])}</a>'
         if nxt else '<span></span>')
    return f'<nav class="pager {where}" aria-label="Previous and next">{a}{b}</nav>'


def crumbs(p):
    if "parent" not in p:
        return ""
    par = next(x for x in pages if x["file"] == p["parent"])
    return f'<p class="crumb"><a href="{par["file"]}">{html.escape(par["title"])}</a> ›</p>'


CSS = """
:root { --ink:#1f2d3d; --navy:#1e3a5f; --navy2:#2c5a8a; --sand:#f4ead5; --sand2:#e9dcbf; --gold:#a8791e; --muted:#5c6670; }
* { box-sizing:border-box; }
html { scroll-padding-top:4.5rem; }
body { margin:0; font:17px/1.6 -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; color:var(--ink); background:#fbf8f1; }
header.hero { background:linear-gradient(135deg, var(--navy), var(--navy2)); color:#fff; padding:1.4rem 1.25rem 1.2rem; }
header.hero .wrap { max-width:1100px; margin:0 auto; }
header.hero a { color:#fff; text-decoration:none; }
header.hero .t { font-family:Georgia, "Times New Roman", serif; font-size:clamp(1.4rem, 3.4vw, 2rem); margin:0; font-weight:bold; }
header.hero p { margin:.1rem 0 0; opacity:.85; font-size:.95rem; }
nav.menu { position:sticky; top:0; z-index:20; background:var(--navy); box-shadow:0 2px 6px rgba(0,0,0,.2); }
nav.menu .wrap { max-width:1100px; margin:0 auto; padding:0 .75rem; }
nav.menu .toggle { display:none; background:none; border:0; color:#fff; font:inherit; padding:.7rem .5rem; cursor:pointer; }
nav.menu ul.top { list-style:none; margin:0; padding:0; display:flex; flex-wrap:wrap; }
nav.menu ul.top > li { position:relative; }
nav.menu ul.top > li > a { display:block; padding:.65rem .7rem; color:#e8eef6; text-decoration:none; font-size:.93rem; white-space:nowrap; border-bottom:3px solid transparent; }
nav.menu ul.top > li > a:hover, nav.menu ul.top > li:focus-within > a { background:rgba(255,255,255,.1); color:#fff; }
nav.menu ul.top > li.on > a { color:#fff; border-bottom-color:var(--gold); }
nav.menu .caret { font-size:.75em; opacity:.8; }
nav.menu ul.sub { display:none; position:absolute; left:0; top:100%; min-width:21rem; list-style:none; margin:0; padding:.35rem 0; background:#fff; border-radius:0 0 8px 8px; box-shadow:0 8px 20px rgba(0,0,0,.2); }
nav.menu li.has-sub:hover > ul.sub, nav.menu li.has-sub:focus-within > ul.sub { display:block; }
nav.menu ul.sub a { display:grid; grid-template-columns:5.8rem 1fr; gap:.4rem; padding:.4rem .9rem; color:var(--ink); text-decoration:none; font-size:.9rem; line-height:1.35; }
nav.menu ul.sub a b { color:var(--navy); }
nav.menu ul.sub a span { color:var(--muted); }
nav.menu ul.sub a:hover, nav.menu ul.sub a[aria-current] { background:var(--sand); }
main { max-width:1100px; margin:0 auto; padding:1.2rem 1.25rem 2rem; }
.content { max-width:860px; }
.crumb { margin:.6rem 0 0; font-size:.9rem; color:var(--muted); }
.crumb a { color:var(--muted); }
h1 { font-family:Georgia, serif; color:var(--navy); font-size:clamp(1.6rem, 3.4vw, 2.1rem); line-height:1.25; margin:.6rem 0 1rem; padding-bottom:.4rem; border-bottom:2px solid var(--sand2); }
h2 { font-family:Georgia, serif; color:var(--navy); font-size:1.35rem; margin:2rem 0 .5rem; }
h3 { color:var(--navy); font-size:1.15rem; margin:1.6rem 0 .4rem; }
a { color:var(--navy2); }
figure { margin:1.2rem 0; }
figure img { max-width:100%; height:auto; display:block; border-radius:6px; box-shadow:0 1px 4px rgba(0,0,0,.12); }
.tw { overflow-x:auto; margin:1rem 0; }
table { border-collapse:collapse; width:100%; font-size:.93rem; background:#fff; }
th, td { text-align:left; vertical-align:top; padding:.5rem .65rem; border-bottom:1px solid var(--sand2); }
thead th { background:var(--sand); color:var(--navy); }
li.check { list-style:none; margin-left:-1.4rem; }
li.check input { margin-right:.5rem; transform:scale(1.15); accent-color:var(--gold); }
li.check.done { color:var(--muted); text-decoration:line-through; }
nav.pager { display:flex; justify-content:space-between; gap:1rem; margin:.4rem 0; }
nav.pager.bottom { margin-top:2.5rem; padding-top:1rem; border-top:2px solid var(--sand2); }
nav.pager a { flex:0 1 48%; display:block; padding:.55rem .8rem; background:#fff; border:1px solid var(--sand2); border-radius:8px; text-decoration:none; color:var(--navy); font-size:.95rem; line-height:1.3; }
nav.pager a:hover { background:var(--sand); }
nav.pager a small { display:block; color:var(--muted); font-size:.78rem; text-transform:uppercase; letter-spacing:.06em; margin-bottom:.15rem; }
nav.pager a.next { text-align:right; margin-left:auto; }
footer { text-align:center; color:var(--muted); font-size:.85rem; padding:1.5rem 1rem 2.5rem; }
@media (max-width:820px) {
  nav.menu .toggle { display:block; }
  nav.menu ul.top { display:none; flex-direction:column; padding-bottom:.5rem; }
  nav.menu.open ul.top { display:flex; }
  nav.menu ul.top > li > a { border-bottom:0; border-left:3px solid transparent; }
  nav.menu ul.top > li.on > a { border-left-color:var(--gold); }
  nav.menu ul.sub { display:block; position:static; min-width:0; box-shadow:none; background:rgba(255,255,255,.06); border-radius:0; padding:0 0 .3rem 1rem; }
  nav.menu ul.sub a { color:#dfe7f1; }
  nav.menu ul.sub a b { color:#fff; }
  nav.menu ul.sub a span { color:#b9c6d6; }
  nav.menu ul.sub a:hover, nav.menu ul.sub a[aria-current] { background:rgba(255,255,255,.12); }
  nav.pager a { font-size:.88rem; }
}
@media print {
  nav.menu, nav.pager, header.hero { display:none; }
  figure, tr { break-inside:avoid; }
}
"""

JS = """
(function () {
  var nav = document.querySelector('nav.menu'), btn = nav.querySelector('.toggle');
  btn.addEventListener('click', function () {
    var open = nav.classList.toggle('open');
    btn.setAttribute('aria-expanded', open);
  });
  // Tickable checklists, remembered in this browser only (one store per page)
  var key = 'egypt27-checks-' + location.pathname.split('/').pop();
  var boxes = document.querySelectorAll('li.check input'), saved = {};
  try { saved = JSON.parse(localStorage.getItem(key) || '{}'); } catch (e) {}
  boxes.forEach(function (b, i) {
    if (i in saved) b.checked = !!saved[i];
    b.parentNode.classList.toggle('done', b.checked);
    b.addEventListener('change', function () {
      saved[i] = b.checked;
      b.parentNode.classList.toggle('done', b.checked);
      try { localStorage.setItem(key, JSON.stringify(saved)); } catch (e) {}
    });
  });
  // Left/right arrow keys move to the previous/next page
  document.addEventListener('keydown', function (e) {
    if (e.altKey || e.ctrlKey || e.metaKey || /input|textarea/i.test(e.target.tagName)) return;
    var a = e.key === 'ArrowLeft' ? document.querySelector('a[rel=prev]') :
            e.key === 'ArrowRight' ? document.querySelector('a[rel=next]') : null;
    if (a) location.href = a.href;
  });
})();
"""


def page_html(i, p):
    today = f"{datetime.date.today():%-d %B %Y}"
    redirect = ""
    if p["file"] == "index.html":
        redirect = ("<script>(function(){var m=" + repr(redirects).replace("'", '"') +
                    ",h=location.hash.slice(1);if(h&&m[h]&&!document.getElementById(h))location.replace(m[h]);})();</script>")
    title = p["title"] if p["file"] != "index.html" else "Trip at a glance"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow, noarchive, noimageindex">
<title>{html.escape(title)} — {TITLE}</title>
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90'>𓂀</text></svg>">
<style>{CSS}</style>
{redirect}
</head>
<body>
<header class="hero"><div class="wrap">
<a href="index.html" class="t">{TITLE}</a>
<p>Cairo · Aswan · Nile cruise · Luxor — 13–23 September 2027</p>
</div></header>
<nav class="menu" aria-label="Sections"><div class="wrap">
<button class="toggle" aria-expanded="false">☰ Menu</button>
<ul class="top">{menu(p)}</ul>
</div></nav>
<main>
{pager(i, "top")}
<div class="content">
{crumbs(p)}
<h1>{html.escape(p["title"])}</h1>
{p["html"]}
</div>
{pager(i, "bottom")}
</main>
<footer>Page {i + 1} of {len(pages)} · Last updated {today}. Check prices, hours and Gate 1's final documents before travel.</footer>
<script>{JS}</script>
</body>
</html>
"""


# Remove pages from an earlier build that no longer exist (keep nothing stale)
for old in glob.glob("*.html"):
    if old not in files:
        os.remove(old)
for i, p in enumerate(pages):
    open(p["file"], "w", encoding="utf-8").write(page_html(i, p))
print(f"ok: {len(pages)} pages —", ", ".join(files))
