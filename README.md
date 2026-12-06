# Egypt - September 2027

Trip briefing book for the Gate 1 Travel tour of Egypt (Cairo, Aswan, Nile cruise, Luxor), 13–23 September 2027.

**Live site:** https://apbrooks.net/egypt-september-2027/ (shortcut: https://apbrooks.net/egypt-2027)

## How to update the briefing

All the content is in **`briefing.md`**. Don't edit `index.html`: it's generated from `briefing.md` and gets overwritten.

1. Edit `briefing.md` on GitHub (open it, click the pencil icon) or in your own copy of the repo.
2. Commit to `main`.
3. The **Rebuild page** action (see the Actions tab) regenerates `index.html` and commits it. GitHub Pages republishes the site a minute or two later.

### Formatting cheat sheet

| You want | Write |
| --- | --- |
| Section (shows in the contents sidebar) | `## Heading` |
| Sub-section | `### Heading` |
| Bold / italic | `**bold**` / `*italic*` |
| Link | `[text](https://example.com)` |
| Checklist item (tickable on the site) | `- [ ] item` |
| Table | rows of `\| a \| b \|` with a `\| --- \| --- \|` line under the header |
| Map or picture | put the file in `images/`, then `![description](images/name.png)` on its own line |

### Build it on your own machine (optional)

```sh
pip install markdown
python3 build.py      # reads briefing.md, writes index.html
open index.html
```

The page design (colors, sidebar, print layout) is the template inside `build.py`.

## Privacy

The repo and site are public. Keep reservation numbers, confirmation codes, passport details and similar information out of `briefing.md`. The page asks search engines not to index it, but anyone with the link can read it.

## Files

| File | What it is |
| --- | --- |
| `briefing.md` | The briefing content: edit this |
| `build.py` | Turns `briefing.md` into `index.html` |
| `index.html` | The generated page that GitHub Pages serves |
| `images/` | Route and site maps |
| `.github/workflows/build.yml` | Rebuilds `index.html` when `briefing.md` or `build.py` changes |
