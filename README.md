# Egypt - September 2027

Trip briefing book for the Gate 1 Travel tour of Egypt (Cairo, Aswan, Nile cruise, Luxor), 13–23 September 2027.

**Live site:** https://apbrooks.net/egypt-september-2027/ (shortcut: https://apbrooks.net/egypt-2027)

## How to update the briefing

**The master copy is the Claude Doc "Egypt Trip Briefing Book — September 2027"** (https://claude.ai/artifact/YJ89SeVXwZSrVSTuFNy4Rs). Edit the briefing there, then publish:

1. In any Claude chat, say: **"Publish the Egypt briefing doc to apbrooks.net."** The Doc's *Website* tab has the steps Claude follows.
2. Claude exports the Doc as Markdown, runs `sync_from_doc.py` (which removes the reservation number and other private details and puts the maps back), commits `briefing.md`, and pushes.
3. The **Rebuild page** action (Actions tab) regenerates the pages. GitHub Pages republishes a minute or two later.

You can also edit `briefing.md` directly on GitHub for a quick fix, but the next publish from the Doc will overwrite it. Put lasting changes in the Doc.

New map or picture in the Doc? Add the image file to `images/` as the next `map-NN.png` **in document order** (renumber later files if it goes in the middle). `sync_from_doc.py` stops if the Doc's picture count and the files in `images/` don't match.

### Formatting cheat sheet

| You want | Write |
| --- | --- |
| Section (its own page and a top-menu item) | `## Heading` |
| Sub-section (under Daily briefings: its own page in the submenu) | `### Heading` |
| Bold / italic | `**bold**` / `*italic*` |
| Link | `[text](https://example.com)` |
| Checklist item (tickable on the site) | `- [ ] item` |
| Table | rows of `\| a \| b \|` with a `\| --- \| --- \|` line under the header |
| Map or picture | put the file in `images/`, then `![description](images/name.png)` on its own line |

### Build it on your own machine (optional)

```sh
pip install markdown
python3 build.py      # reads briefing.md, writes the .html pages
open index.html
```

The page design (colors, menu, print layout) is the template inside `build.py`.

## How the site is laid out

`build.py` splits `briefing.md` into one page per `## Section`. **Trip at a glance** is the home page (`index.html`). Under `## Daily briefings`, each `### Day` gets its own page (`day-16-sep.html`, …) and the text before the first day is the Daily briefings overview (`daily.html`). Every page has the menu across the top (Daily briefings has a submenu of days) and Previous/Next links at the top and bottom, in document order; the left and right arrow keys also move between pages. Short menu labels and file names for known sections are in `KNOWN` at the top of `build.py`; a new section gets its heading as its label. Old single-page links such as `/#money` still land on the right page.

## Privacy

The repo and site are public. `sync_from_doc.py` removes the Gate 1 reservation number and stops if it finds anything else that looks like a booking reference, confirmation code, ticket or passport number. The Doc itself can keep those details. The page asks search engines not to index it, but anyone with the link can read it.

## Files

| File | What it is |
| --- | --- |
| `briefing.md` | The briefing content, generated from the Claude Doc |
| `sync_from_doc.py` | Turns the Doc's Markdown export into `briefing.md`, removing private details |
| `build.py` | Turns `briefing.md` into the site's pages |
| `*.html` | The generated pages that GitHub Pages serves (`index.html` is Trip at a glance) |
| `images/` | Route and site maps |
| `.github/workflows/build.yml` | Rebuilds the pages when `briefing.md` or `build.py` changes |
