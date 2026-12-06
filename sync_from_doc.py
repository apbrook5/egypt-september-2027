"""Turn a Markdown export of the Claude Doc into briefing.md for the website.

Usage: python3 sync_from_doc.py EXPORT.md [briefing.md]

The Claude Doc "Egypt Trip Briefing Book — September 2027" is the master copy.
This script takes its Markdown export, removes private details that must not go
on the public site, puts the map images back, and writes briefing.md.
Then run build.py (or let the GitHub Action do it) to regenerate index.html.

Privacy rules (the repo and site are public):
  * the date/@mention byline under the title is dropped
  * "Gate 1 reservation <number>" is removed wherever it appears
  * cart/session IDs in Gate 1 links are stripped
  * the run stops if anything that looks like a booking reference,
    confirmation code or passport number is still present
"""
import re, sys, os

src = sys.argv[1]
out = sys.argv[2] if len(sys.argv) > 2 else "briefing.md"
md = open(src, encoding="utf-8").read()

# Byline: "Dec 2, 2026 · @Andrew" (date chip + mention chip) right under the title
md = re.sub(r"\A(# [^\n]*\n\n)[^\n]*·\s*@[^\n]*\n\n", r"\1", md)

# Gate 1 reservation numbers
md = re.sub(r"Gate 1 reservation \d+ and American Airlines confirmation",
            "Gate 1 and American Airlines booking details", md)
md = re.sub(r",? Gate 1 reservation (?:number |no\.? |#)?\d+,?", ",", md)
md = re.sub(r"(?i)\b(reservation|booking)( number| no\.?| #)?:? *\d{5,}", r"\1", md)

# Session/cart IDs in links
md = re.sub(r"\?CartID=[^)\s&]+(&(amp;)?)?", "?", md)
md = re.sub(r"\?(Brand=[^)\s]*)?\)", ")", md)

# Markdown escapes the site's converter doesn't need
md = md.replace("\\~", "~")

# Images: the export replaces each picture with "&#91;image: ALT\]".
# Put them back, in order, as images/map-01.png, map-02.png, ...
count = 0
def img(m):
    global count
    count += 1
    return f"![{m.group(1)}](images/map-{count:02d}.png)"
md = re.sub(r"&#91;image: (.*?)\\\]", img, md)
have = len([f for f in os.listdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "images"))
            if re.fullmatch(r"map-\d\d\.png", f)])
if count != have:
    sys.exit(f"STOP: the doc has {count} pictures but images/ has {have} map files. "
             "Add or remove files in images/ (map-NN.png, in document order) to match, then re-run.")

# Guard: refuse to publish anything that still looks private
checks = {
    "reservation number": r"(?i)reservation\s*(number|no\.?|#)?:?\s*\d{5,}",
    "confirmation/record locator": r"(?i)(confirmation code|record locator|PNR)\s*:?\s*[A-Z0-9]{6}\b",
    "passport number": r"(?i)passport\s*(number|no\.?|#)\s*:?\s*[A-Z0-9]{6,}",
    "ticket number": r"\b001\d{10}\b",
    "@mention": r"(?<![\w/])@[A-Za-z]\w+\b(?!\.)",
    "cart ID": r"CartID",
}
problems = [name for name, rx in checks.items() if re.search(rx, md)]
if problems:
    sys.exit("STOP: possible private details found: " + ", ".join(problems) +
             ". Remove them from the doc (or adjust this script) before publishing.")

open(out, "w", encoding="utf-8").write(md)
print(f"wrote {out}: {len(md):,} characters, {count} maps")
