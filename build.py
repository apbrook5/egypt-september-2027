"""Build index.html from briefing.md.

Usage: python3 build.py            (reads briefing.md, writes index.html)
Needs:  pip install markdown
"""
import re, sys, datetime
import markdown

src = sys.argv[1] if len(sys.argv) > 1 else "briefing.md"
out = sys.argv[2] if len(sys.argv) > 2 else "index.html"
text = open(src, encoding="utf-8").read()

body = markdown.markdown(text, extensions=["tables", "toc", "sane_lists"],
                         extension_configs={"toc": {"permalink": False}})

# --- images: a picture alone in a paragraph becomes a figure ---
body = re.sub(r'<p>(<img [^>]*>)</p>', r'<figure>\1</figure>', body)

# --- checklists: "- [ ] item" / "- [x] item" become tickable boxes, remembered per browser ---
body = re.sub(r'<li>\s*(?:<p>)?\[ \]\s*', '<li class="check"><input type="checkbox">', body)
body = re.sub(r'<li>\s*(?:<p>)?\[[xX]\]\s*', '<li class="check"><input type="checkbox" checked>', body)

# --- tables scroll on phones ---
body = body.replace("<table>", '<div class="tw"><table>').replace("</table>", "</table></div>")

# --- external links open in new tab ---
body = body.replace('<a href="http', '<a target="_blank" rel="noopener" href="http')

# --- table of contents from h2 ---
toc = "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', body))

page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>Egypt Trip Briefing Book — September 2027</title>
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90'>𓂀</text></svg>">
<style>
:root {{ --ink:#1f2d3d; --navy:#1e3a5f; --sand:#f4ead5; --sand2:#e9dcbf; --red:#b03a2e; --gold:#a8791e; --muted:#5c6670; }}
* {{ box-sizing:border-box; }}
html {{ scroll-behavior:smooth; scroll-padding-top:1rem; }}
body {{ margin:0; font:17px/1.6 -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; color:var(--ink); background:#fbf8f1; }}
header.hero {{ background:linear-gradient(135deg, var(--navy), #2c5a8a); color:#fff; padding:2.5rem 1.25rem 2rem; }}
header.hero .wrap {{ max-width:1180px; margin:0 auto; }}
header.hero h1 {{ font-family:Georgia, "Times New Roman", serif; font-size:clamp(1.8rem, 4vw, 2.6rem); margin:0 0 .3rem; }}
header.hero p {{ margin:0; opacity:.85; }}
.layout {{ max-width:1180px; margin:0 auto; display:grid; grid-template-columns:240px 1fr; gap:2.5rem; padding:1.5rem 1.25rem 4rem; }}
nav.toc {{ position:sticky; top:1rem; align-self:start; font-size:.92rem; }}
nav.toc h2 {{ font-size:.75rem; letter-spacing:.08em; text-transform:uppercase; color:var(--muted); margin:0 0 .5rem; border:0; padding:0; }}
nav.toc ul {{ list-style:none; margin:0; padding:0; }}
nav.toc a {{ display:block; padding:.3rem .6rem; border-left:3px solid transparent; color:var(--ink); text-decoration:none; }}
nav.toc a:hover, nav.toc a.on {{ border-left-color:var(--gold); background:var(--sand); }}
main {{ min-width:0; }}
main > h1 {{ display:none; }}
h2 {{ font-family:Georgia, serif; color:var(--navy); font-size:1.7rem; margin:2.8rem 0 .8rem; padding-bottom:.35rem; border-bottom:2px solid var(--sand2); }}
main > h2:first-of-type {{ margin-top:0; }}
h3 {{ color:var(--navy); font-size:1.2rem; margin:1.8rem 0 .5rem; }}
a {{ color:#2c5a8a; }}
figure {{ margin:1.2rem 0; }}
figure img {{ max-width:100%; height:auto; display:block; border-radius:6px; box-shadow:0 1px 4px rgba(0,0,0,.12); }}
.tw {{ overflow-x:auto; margin:1rem 0; }}
table {{ border-collapse:collapse; width:100%; font-size:.93rem; background:#fff; }}
th, td {{ text-align:left; vertical-align:top; padding:.5rem .65rem; border-bottom:1px solid var(--sand2); }}
thead th {{ background:var(--sand); color:var(--navy); }}
li.check {{ list-style:none; margin-left:-1.4rem; }}
li.check input {{ margin-right:.5rem; transform:scale(1.15); accent-color:var(--gold); }}
li.check.done {{ color:var(--muted); text-decoration:line-through; }}
footer {{ text-align:center; color:var(--muted); font-size:.85rem; padding:2rem 1rem; }}
.top {{ position:fixed; right:1rem; bottom:1rem; background:var(--navy); color:#fff; border-radius:50%; width:2.6rem; height:2.6rem; display:grid; place-items:center; text-decoration:none; box-shadow:0 2px 6px rgba(0,0,0,.25); }}
@media (max-width:860px) {{
  .layout {{ grid-template-columns:1fr; gap:1rem; }}
  nav.toc {{ position:static; background:var(--sand); border-radius:8px; padding:.8rem; }}
  nav.toc ul {{ columns:2; }}
}}
@media print {{
  nav.toc, .top, header.hero {{ display:none; }} .layout {{ display:block; }} main > h1 {{ display:block; }}
  h2 {{ break-before:page; }} figure, tr {{ break-inside:avoid; }}
}}
</style>
</head>
<body>
<header class="hero"><div class="wrap">
<h1>Egypt Trip Briefing Book</h1>
<p>Cairo · Aswan · Nile cruise · Luxor — 13–23 September 2027</p>
</div></header>
<div class="layout">
<nav class="toc"><h2>Contents</h2><ul>{toc}</ul></nav>
<main>
{body}
</main>
</div>
<footer>Last updated {datetime.date.today():%-d %B %Y}. Check prices, hours and Gate 1's final documents before travel.</footer>
<a class="top" href="#" aria-label="Back to top">↑</a>
<script>
(function () {{
  // Tickable checklists, remembered in this browser only
  var boxes = document.querySelectorAll('li.check input');
  var saved = {{}};
  try {{ saved = JSON.parse(localStorage.getItem('egypt27-checks') || '{{}}'); }} catch (e) {{}}
  boxes.forEach(function (b, i) {{
    if (i in saved) b.checked = !!saved[i];
    b.parentNode.classList.toggle('done', b.checked);
    b.addEventListener('change', function () {{
      saved[i] = b.checked;
      b.parentNode.classList.toggle('done', b.checked);
      try {{ localStorage.setItem('egypt27-checks', JSON.stringify(saved)); }} catch (e) {{}}
    }});
  }});
  // Highlight the current section in the contents list
  var links = document.querySelectorAll('nav.toc a');
  var obs = new IntersectionObserver(function (es) {{
    es.forEach(function (e) {{
      if (e.isIntersecting) links.forEach(function (a) {{ a.classList.toggle('on', a.getAttribute('href') === '#' + e.target.id); }});
    }});
  }}, {{ rootMargin: '0px 0px -75% 0px' }});
  document.querySelectorAll('main h2[id]').forEach(function (h) {{ obs.observe(h); }});
}})();
</script>
</body>
</html>
"""
open(out, "w", encoding="utf-8").write(page)
print("ok", len(page))
